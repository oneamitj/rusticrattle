# Episode 4: The trusted base and its holes

Stage B, Trust. 1 min 12 s. [Watch the video](https://claude.ai/artifact/6iLBSb25jQBGyn2fck8Ugv) (needs access in Claude).

> The list of things you must trust is short enough to read, and the team documents where it has leaked.

## Key points

- Trusted: the proof checker, whose kernel is new and has not been read line by line; the front end; the definitions; the machine model, build tools and compiler executable.
- A known hole: stale cache files have accepted false statements, so clean and rebuild after changing a library.
- A contract can say less than it appears to. The proof only covers what is written.
- An audit by AI agents found no wrong output from the proved back end when no foreign code was involved, and dozens of bugs in the front end, foreign-function handling and contracts.

## Go deeper

- The full list in the threat model: AnTT's kernel, elaborator and cache; the front end; the definitions (MIR semantics, the theorem statements, standard-library contracts); the machine model; the driver; the `rattle` executable; and Bazel, the build and its caches.
- Known holes it names: stale AnTT caches that accepted false statements, custom axioms, editing files while a build runs, contracts that mislead, and foreign-function contracts taken as axioms.
- Not trusted: the borrow checker and the proof generator.
- The README adds that Rattle should not be used to verify untrusted or malicious code.
- You can run the compiler's own proofs with `bazel test //compiler:proved //compiler:verdicts`. Allow 32 GiB of memory and the better part of an hour.

## Try it

**On paper (no install)**

- [ ] Write the trusted base of one system you ship: compiler, libraries, CI, cloud. Mark the items anyone on your team has actually read.
- [ ] From the known holes, pick the two your build process is most exposed to. Write the habit that closes each, such as clean builds in CI.

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] Read `rattle/docs/THREAT_MODEL.md` end to end; it is the primary source for this episode. Note one hole the video did not mention.

## Transcript

Every proof rests on a few things you simply have to trust. With Rattle that list is short enough to read, so let's read it.

First, the proof checker itself. Its core is new, and nobody has read it line by line yet.

Second, the front end, which turns your source into MIR and reads your contracts. It's known to get some programs wrong.

Third, the definitions: what MIR means, what the theorems claim, and the standard library's own contracts.

And fourth, the machine model, the build tools, and the compiler program itself.

The team is refreshingly open about the holes. Stale cache files have let false statements through, so after changing a library you clean everything and rebuild.

And a contract can say less than it seems to.

They also tested it hard. AI agents attacked the code and found no wrong output from the proved back end, but dozens of bugs in the front end and in contracts.

So here's a thought: where would you look first, the proofs or the contracts?

## Checkpoint

**Where would you look first, the proofs or the contracts?**

<details><summary>A model answer</summary>

The contracts. A machine checks the proofs; nothing checks that a contract says what you meant. The audit points the same way: its findings were in the front end, foreign-function handling and contracts, not in the proved back end.

</details>

## Sources

- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
