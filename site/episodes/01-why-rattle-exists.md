# Episode 1: Why Rattle exists

Stage A, Orient. 1 min 19 s. [Watch the video](https://www.youtube.com/watch?v=QjQ4bp_ciVU).

> Rattle puts the proof inside the build, so code that cannot be proved against its contract does not ship.

## Key points

- Tests check the inputs someone thought of. A proof covers every input, and a machine checks the proof.
- Rattle looks like Rust. A function can carry a contract, written in a proof assistant called AnTT.
- The compiler turns each contract into proof obligations. A failed proof fails the build. Opting out with `--unproved` removes every guarantee.
- The project states three goals: correctness, fast compilation and fast binaries. Its README bets that smarter models can help write the proofs.
- It is a research preview, released on 17 December 2026 under Apache 2.0, for x86-64 Linux only.

## Go deeper

- The repository has three parts: `rattle/` (compiler, program logic and standard library), `antt/` (the AnTT proof assistant, in which contracts and proofs are written) and `x86-model/` (a formal model of x86 and Linux).
- Contract clauses never run. `requires` is not checked at run time; it exists only as something callers must prove.
- In the `max` example, `larger` is defined in `specs/Lib.antt` as a function on natural numbers, and the function has a single goal: its return value meets the `ensures`.
- The speed goals are aims, not measurements: debug builds ten times faster than Rust, and under 100 ms from an edit to a binary for incremental builds.
- Released on 17 December 2026 under Apache 2.0, as a single initial commit.

## Try it

**On paper (no install)**

- [ ] Pick a function you wrote this month. In one sentence each, write what must be true before it is called and what is true when it returns. That pair is its contract.
- [ ] List three inputs that your tests for that function never tried.

**In your browser (the [playground](https://amitj.me/rusticrattle/play/) checks AnTT, the language of Rattle's contracts)**

- [ ] Open [a first proof](https://amitj.me/rusticrattle/play/#first-proof) and press Check. Then change `false` to `true` in `flip_true` and check again. A refusal like that one is what fails a Rattle build.
- [ ] Open [a contract that is off by one](https://amitj.me/rusticrattle/play/#off-by-one) and check it. Nobody wrote a test, and the checker still names an input at which the claim fails.

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] [Set up the lab](../LAB.md) and run `echo hello | bazel run //tests/programs/cat`. You have now proved a program and run it. Note how long the first build took.

## Transcript

Models now write code faster than any of us can read it. So who's checking it?

We test, of course. But tests only cover the inputs somebody thought of.

A proof is different. It covers every input, and a machine can check it for you.

That's the idea behind Rattle, a research language from Anthropic. If you know Rust, it will feel familiar.

Here's the new part: a function can carry a contract, a promise about its result.

The compiler turns that promise into things it has to prove. And if even one proof fails, the build fails. You get no program at all.

Better still, the proof follows your program all the way down, to the very bytes the processor runs.

The project has 3 goals: correct programs, fast compiling, and fast programs. And its bet is that smarter models can help write the proofs.

One thing to keep in mind. Rattle is a research preview. Nobody maintains it, and it isn't ready for production.

So here's a question to take with you: when a Rattle build goes green, what exactly has been proved?

## Checkpoint

**When a Rattle build goes green, what exactly has been proved?**

<details><summary>A model answer</summary>

**Proved:** every obligation the compiler generated from your contracts was checked by AnTT. If the trusted base is sound, no run of the binary has undefined behaviour and `main`'s contract is met.

**Not proved:** that the contracts say what you meant, that the front end translated your source faithfully, or anything about time, memory use or side channels. And none of it holds for code built with proofs switched off.

</details>

## Sources

- [Rattle repository and README](https://github.com/anthropics/rattle)
- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
