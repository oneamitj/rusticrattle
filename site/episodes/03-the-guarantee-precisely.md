# Episode 3: The guarantee, precisely

Stage B, Trust. 1 min 10 s. [Watch the video](https://www.youtube.com/watch?v=rsSzMTjmQxk).

> If the trusted base is sound: no undefined behaviour on any input or thread schedule, and `main`'s contract is met.

## Key points

- No undefined behaviour, for every input and every thread schedule.
- `main`'s contract is met. If `main` is total, the program terminates, provided no thread is starved and Linux answers its calls.
- Out of scope: running time, memory use and side channels.
- It may still abort when stack, heap or threads run out, and a program that overflows its stack satisfies any contract.

## Go deeper

- Panics abort. There is no unwinding: a panic kills the process with `SIGILL` and runs no destructors. A stack overflow gives `SIGTRAP`, and contracts do not rule it out.
- Termination is promised only when `main` is total, no thread is starved and Linux answers its calls.
- Nothing is promised about running time, memory use or side channels.
- The guarantee belongs to verified builds only. `proved = False` and `rattle build --unproved` skip the proofs, and a verified crate cannot depend on a `proved = False` crate.

## Try it

**On paper (no install)**

- [ ] Take one service you run and its last five production incidents. Sort them: would this guarantee have prevented it (undefined behaviour, a broken contract) or not (slow, out of memory, wrong requirement, a dependency)?
- [ ] Write, in one sentence, the contract you would want on that service's `main`.

**In your browser (the [playground](https://amitj.me/rusticrattle/play/) checks AnTT, the language of Rattle's contracts)**

- [ ] Open [a branch that cannot be reached](https://amitj.me/rusticrattle/play/#unreachable). This is the shape of a proof that code does not panic: the facts on the way to the branch clash. Weaken one as the example suggests, and read the answer.

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] In `tests/programs/cat`, find what `main` promises. Is it marked total? Write down why you think so; episode 5 has the answer.

## Transcript

Last time I asked: if the front end gets your source wrong, what did the proof prove? The answer: the code the front end produced, not the code you wrote.

So what does a verified Rattle program promise you? Three things, on every single run.

One. No undefined behaviour, whatever the input, and whatever order the threads run in.

Two. The contract on main is met. If main says it never panics, it never panics.

Three. If main is marked total, the program finishes, as long as no thread is starved and Linux answers its calls.

Now the honest part. It promises nothing about time, memory use, or side channels.

And it can still stop early if it runs out of stack, heap, or threads.

Here's a surprise: a program that overflows its stack satisfies any contract. So you still run it, and watch it make progress.

And all of this assumes the trusted base is right. So what's in that base?

## Checkpoint

**What is in the trusted base?**

<details><summary>A model answer</summary>

AnTT (its kernel, elaborator and caches), the front end, the definitions (MIR semantics, theorem statements, standard-library contracts), the machine model, the driver and the `rattle` executable, and the build system.

The borrow checker and the proof generator are not on the list: their output is checked.

</details>

## Sources

- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
