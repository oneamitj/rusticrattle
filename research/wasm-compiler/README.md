# Can the Rattle compiler run on the site as WebAssembly?

Research note, 22 December 2026. Based on [anthropics/rattle](https://github.com/anthropics/rattle) at commit `3237c14` (17 December 2026) and an experiment kept in [`spike/`](spike/README.md).

## Short answer

**The whole compiler: not today. Its proof checker: yes, and I ran it.**

- The Rattle compiler cannot be compiled to WebAssembly with anything that exists. It is written in Rattle, and Rattle's only target is x86-64 Linux.
- AnTT, the proof checker that does the verifying, is written in Rust and does port. A patched build checked real proofs in Chromium, with the same verdicts as the native build, at 2 to 4 times the native run time.
- Running the real x86-64 compiler inside an emulator in the page is the only way to get all of Rattle client-side. It is unmeasured and looks poor: the compiler needs an AVX2 processor and is documented as needing 16 GiB of memory.

So an in-browser **proof playground** is practical, and an in-browser **Rattle compiler** is not. The last section says what I would do for the course.

## How the toolchain is put together

"The Rattle compiler" is three programs, and they port very differently.

| Part | Written in | Size | Can it become WebAssembly? |
|---|---|---|---|
| AnTT, the proof checker | Rust | 669,000 lines | Yes. Shown below. |
| The compiler (front end, prover, back ends, linker) | Rattle | 1,049,000 lines, with 2,191,000 lines of proofs | No. Only a Rattle compiler can compile it, and that emits only x86-64. |
| What it produces | x86-64 Linux executables | | No. A browser cannot run them without an emulator. |

The finished `rattle` executable is the compiler's own x86-64 code linked with AnTT as a static library.

## Finding 1: the proof checker runs in a browser

I built AnTT for `wasm32-wasip1-threads` and ran it on Node 22 and in headless Chromium 159.

**What had to change.** AnTT has no inline assembly and no JIT. Its Linux-specific parts are memory reservations with `mmap`, resource limits, signal handling, 1 GiB thread stacks and a few positioned file reads. The patch touches 27 files. A 25-line shim crate and a 5-line stub module carry the substance, and the rest is mechanical.

**What I ran.** Each row is one `antt check -j 1 --no-cache`, on a 4-core cloud container. Both builds are release builds without link-time optimization. Every run gave the same counts of admitted declarations as the native build.

| Workload | Native | WebAssembly, Node 22 | WebAssembly, Chromium 159 |
|---|---|---|---|
| A primer file, 28 declarations | 0.4 s, 66 MiB | 1.8 s | 5.6 s ¹ |
| AnTT's standard library, 85 modules, 2,178 declarations | 2.2 s, 95 MiB | 6.4 s, 1,168 MiB | 7.0 s ¹ |
| Rattle's definition of MIR, 45 modules plus 59 they import, 807 declarations | 4.5 s, 114 MiB | 9.5 s, 1,423 MiB | 11.9 s |

¹ Another job was running on the machine at the same time, so these two are upper bounds.

Three more checks passed, on Node:

- **A wrong proof is rejected.** `bad : true ≡ false`, `bad = refl` gives the same `TypeMismatch` message as the native build, and exit status 1.
- **Holes work.** A file with `?` holes prints each goal with its context, which is the interaction a playground needs.
- **Panics unwind.** AnTT relies on unwinding to report limits, and that works with WebAssembly exceptions.

**A second pass, from the committed files alone.** I applied `spike/antt-wasm.patch` to a fresh copy of `antt/`, rebuilt, and ran larger parts of Rattle's own logic. The native runs here use `-j 2` where the WebAssembly ones do.

| Workload | Native | WebAssembly, Node 22 | WebAssembly, Chromium 159 |
|---|---|---|---|
| MIR's machine semantics, 177 declarations | 5.3 s | 8.7 s | not run |
| Rattle's separation logic, 190 modules plus 273 they import, 3,783 declarations | 8.9 s, 259 MiB | 33.0 s, 1,458 MiB | 36.8 s |

Verdicts matched the native build again, and the wrong proof and the holes behaved as before. A program's own proofs could not be tried: they import modules that the compiler generates.

**What is rough.**

- **Memory.** The module held 1.2 to 1.4 GiB where the native build held about 100 MiB. WebAssembly cannot reserve address space without committing it, and my shim commits every reservation at once. AnTT has options that size these (`--arena-nodes`, `--memory-limit`), which I did not tune. Until that is tuned, phones are doubtful.
- **Download.** The module is 74 MB, and 19 MB with gzip. I did not try link-time optimization or `wasm-opt`.
- **Threads did not help.** `-j 4` took as long as `-j 1` on the third workload (9.4 s against 9.5 s). I did not look into why.
- **Browsers.** I tested Chromium only, not Firefox or Safari.

**It is now a page on the site.** [`site/play/`](../../site/play/) is option B below, built: an editor, eleven examples and the checker in a worker. The top-level README says how it is put together. Two things came up while building it:

- **Do not strip the module.** Linked with `--strip-all`, it crashed Node 22 with a segmentation fault on 12 of 16 runs of one small file. The unstripped module passed 16 of 16. Chromium ran the stripped one without trouble, but the site ships the unstripped one, which is 19 MB compressed against 17.
- **Lowering the memory the checker is told it has saved little.** At half the figure, the module still held about 830 MiB. The reservations would have to be made lazy in the shim to do better.

## Finding 2: the compiler itself has no route to WebAssembly

- **It is written in Rattle.** `rustc` cannot compile it. Rattle's syntax is close to Rust's, but the compiler's crates carry contracts and proofs in AnTT.
- **Rattle has one target.** The compiler's list of targets has a single entry (`BuildTarget::X64Linux`, in `compiler/resolve/src/collect/options.rt`), and 258 source files are pinned to it with `#![targets("x86_64-linux")]`. The README lists other targets as an open question.
- **The path that needs no Rattle binary is far too heavy.** The bootstrap can compile Rattle source using AnTT alone, which would run in the browser. Its own README says that `core` alone takes a few minutes natively and that resolving `std`'s names takes 17 GB.

A WebAssembly back end is conceivable. MIR's control flow is already structured as blocks, loops and exits by depth, which is WebAssembly's shape, and the semantics takes the target as a parameter. But it would mean forking a research preview that is "not maintained and not accepting contributions", writing a back end in Rattle, porting the standard library off Linux system calls, and then compiling a million-line compiler with it. The result would carry no theorem, since Rattle's guarantee is about x86-64 bytes. I would not plan on this.

## Finding 3: emulating x86-64 in the page is a long shot

The other way to get the real compiler client-side is to run the `rattle` executable under an x86-64 emulator that is itself WebAssembly. What the repository says about that:

| Constraint | Source | Consequence |
|---|---|---|
| Every Rattle executable, the compiler included, assumes an x86-64-v3 processor (AVX2) | Threat model; README | The emulator must implement AVX2. That rules out v86, which is 32-bit. |
| "16 GiB of memory" to use Rattle; 32 GiB to build it | `rattle/README.md` | A 32-bit WebAssembly memory stops at 4 GiB. |
| Proving a 3,000-line crate takes 1.1 GB (typing), 1.9 GB (contracts), 4.4 GB (theorem) and 5.0 GB (verdict) | `rattle/bazel/proofs.bzl` | Two of the four steps pass 4 GiB before any emulator overhead. |
| The first build checks the logic and standard library in about 5 minutes on 12 cores | `rattle/README.md` | About an hour of processor time natively. The results would have to be prebuilt and downloaded. |
| No prebuilt compiler is published; building one takes 4 to 6 hours on 12 cores with 32 GiB | `rattle/README.md` | Someone has to build and host it first. |

Whole-system emulators that run in a page are reported as tens of times slower than native. 64-bit WebAssembly memories would lift the 4 GiB limit, but Safari did not have them in the data I found.

The one mode that might fit is `rattle build --unproved`, which skips every proof. For a course about what proofs guarantee, that is the least interesting thing to show.

**The number that would settle this** is the peak memory and time of `rattle build`, proved and unproved, on a 50-line program with a prebuilt standard library. I could not measure it: the session's machine has 4 cores and 15 GiB, below what the bootstrap needs.

## What hosting on this site would take

These apply to anything that uses WebAssembly threads, including the proof playground.

- **Cross-origin isolation.** Threads need `SharedArrayBuffer`, which needs two response headers. GitHub Pages cannot set headers. The usual workaround is a service worker that adds them (`coi-serviceworker`), which reloads the page once on first visit.
- **Keep it away from the videos.** Isolation blocks cross-origin frames that do not opt in, which would break the YouTube players on episode pages. The playground should live on its own page, and the service worker's scope should cover only that page.
- **Load on click.** A 19 MB download should start when the reader asks for it, as the videos do now.
- **License.** Rattle and AnTT are under Apache 2.0, so hosting a modified build is allowed with the notices kept. Upstream takes no contributions, so the patch would be ours to maintain.

## Options

| Option | What the reader gets | Effort | Verdict |
|---|---|---|---|
| **A. Recorded runs** | Real compiler output for the course's exercises: open goals, a failed proof, a green build. Not editable. | Days, plus one rented 32 GiB machine for a day | Best value for this course |
| **B. AnTT playground** | Edit and check contracts and proofs in the page, with goals for holes. No Rattle code. | Built: see `site/play/` | Works in Chromium; untested elsewhere |
| **C. Compile service** | The real compiler behind an API | A server with 16 GiB or more, sandboxing and upkeep | Works, but it is a running cost, and upstream warns against untrusted input |
| **D. x86-64 emulator in the page** | The real compiler, client-side | Unknown | Measure first; expect unproved builds at best |
| **E. WebAssembly back end for Rattle** | A native in-browser compiler | Months, on a fork | Not worth planning |

On option C: the Rattle README says it "should not be used for deployment or verification of untrusted or malicious code", and that a check does not defend against hostile build files. A public compile service takes exactly that input, so it would need a throwaway sandbox for every request.

## Recommendation

1. **Do not plan a WebAssembly Rattle compiler.** Nothing upstream points that way, and the part that can be ported is not the part that compiles Rattle.
2. **For the course, record real runs (A).** The audience is solution architects deciding whether Rattle fits. Seeing what the compiler prints for each lab exercise answers that without anyone installing anything. It also produces the measurement that option D needs.
3. **Ship the AnTT playground (B) as an extra.** It is the only genuinely interactive piece that works today, and it is built. Test it in Firefox and Safari before promoting it.

## What I did not verify

- **The Rattle compiler was never built or run here.** Every figure about it comes from the repository's documentation and build rules.
- **The emulator route was not tried.** What I say about emulators' speed and features comes from a web search, not a test.
- **Browser support for 64-bit memories** is from caniuse and a WebKit bug report as the search returned them. Check it again before relying on it.
- **The spike is a crude build**: unoptimized, untuned for memory, and tested in one browser.

## Sources

- [Rattle repository and README](https://github.com/anthropics/rattle)
- [Compiler README](https://github.com/anthropics/rattle/blob/main/rattle/README.md): requirements, bootstrap, unproved builds
- [Bootstrap README](https://github.com/anthropics/rattle/blob/main/rattle/bootstrap/README.md) and [compiling with AnTT alone](https://github.com/anthropics/rattle/blob/main/rattle/reference/stage0/README.md)
- [Back end README](https://github.com/anthropics/rattle/blob/main/rattle/compiler/backend/README.md) and [MIR's semantics](https://github.com/anthropics/rattle/blob/main/rattle/logic/semantics/README.md)
- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
- [AnTT README](https://github.com/anthropics/rattle/blob/main/antt/README.md)
- [Memory64 on caniuse](https://caniuse.com/wf-wasm-memory64), [WebKit bug 300538](https://bugs.webkit.org/show_bug.cgi?id=300538) and [SpiderMonkey on Memory64](https://spidermonkey.dev/blog/2025/01/15/is-memory64-actually-worth-using.html)
- [coi-serviceworker](https://www.github.com/gzuidhof/coi-serviceworker) and [the GitHub Pages header discussion](https://github.com/orgs/community/discussions/13309)
- [Binary translation of Linux programs for the browser, FOSDEM 2026](https://fosdem.org/2026/schedule/event/NABRSD-high-speed_linux_application_execution_in_the_browser_with_binary_translation/), [elfconv](https://github.com/yomaytk/elfconv) and [WebVM](https://github.com/leaningtech/webvm)
