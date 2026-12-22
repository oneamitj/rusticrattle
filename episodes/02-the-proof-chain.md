# Episode 2: The proof chain

Stage A, Orient. 1 min 12 s. [Watch the video](https://claude.ai/artifact/SDqWtRTVY1u36ZDvbxTast) (needs access in Claude).

> A proved middle sits between two assumed ends: the front end is trusted, and the machine model is tested.

## Key points

- The front end turns source into MIR. That step is trusted, not proved: the surface language has no formal semantics yet.
- Contracts become proof goals over MIR, and the AnTT proof checker checks each one.
- The back ends are proved to preserve the program's meaning, down to the x86 bytes of the executable.
- Those bytes are proved against a model of the processor and Linux. The model is tested against real hardware, not proved.

## Go deeper

- The surface language has no defined semantics yet. That is why the front end is trusted: there is nothing formal to prove it against, so the proof describes the MIR it produced.
- The threat model says the front end is known to miscompile some programs.
- The borrow checker and the proof generator are not trusted. Whatever they produce is checked by AnTT.
- AnTT is built on cubical type theory, and its kernel is new.
- The `rattle` executable itself is not verified: it statically links AnTT and musl and is built without checking proofs. It does check the proofs of your program, and the back end's proofs can be rechecked with AnTT alone.

## Try it

**On paper (no install)**

- [ ] Draw the chain from memory: source, MIR, x86 bytes, hardware. Label each link trusted, proved or tested, then check it against the diagram on the home page.
- [ ] Do the same for the toolchain you ship with today: compiler, linker, operating system, processor. Which links carry a proof?

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] Run `bazel test //tests/runner/stack:stack_test` and read what it reports.
- [ ] Open `tests/programs/cat` and find three things: its source, its contract, and its `BUILD.bazel`.

## Transcript

Last time, our Rattle build went green. So what did that really prove? Let's follow the code.

It starts with the front end, which turns your source into a simpler form called MIR.

Here's the catch: nobody has proved this first step. We just trust it, because Rattle's source language has no formal meaning yet.

MIR is where the proving happens. Each contract becomes proof goals, and the proof checker works through every one.

Then the back end lowers MIR to machine code. And here's the good news: that step is proved to keep your program's meaning.

So the proof really does reach the bytes of the executable.

One more thing. Those bytes are proved against a model of the processor and Linux. The model is tested against the real thing, but not proved.

Put it together, and you get a proved middle between two assumed ends.

So here's one to think about: if the front end gets your source wrong, what did the proof actually prove?

## Checkpoint

**If the front end gets your source wrong, what did the proof actually prove?**

<details><summary>A model answer</summary>

It proved a property of the MIR the front end produced, not of the source you wrote. The threat model says the front end is known to miscompile some programs, so a contract can hold for a program that is not quite yours.

</details>

## Sources

- [Rattle repository and README](https://github.com/anthropics/rattle)
- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
