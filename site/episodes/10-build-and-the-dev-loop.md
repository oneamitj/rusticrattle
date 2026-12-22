# Episode 10: Build and the dev loop

Stage D, Decide. 58 s. [Watch the video](https://www.youtube.com/watch?v=nSG-JuO9cv0).

> Bazel drives everything: a normal build verifies the whole crate, and the faster loops trade away guarantees.

## Key points

- Getting started needs x86-64 Linux with AVX2, 16 GiB of memory and Bazel. A first build of the logic and standard library takes about 5 minutes on 12 cores.
- A full bootstrap from source takes 4 to 6 hours on 12 cores with 32 GiB of memory.
- A normal build verifies the whole crate and fails unless every proof checks, apart from modules the Bazel file lists as unproved.
- `bazel run //PACKAGE:NAME.dev` rechecks only what changed. `rattle build --unproved` skips proofs and carries no guarantees.
- Missing today: a package manager, procedural macros, build scripts and debug line information.

## Go deeper

- The first commands, from the `rattle/` folder, are on [the lab page](../LAB.md).
- Useful rule attributes: `proved = False` to skip a crate's proofs, and `o3 = True` for an optimised executable.
- `rattle build --unproved` works without Bazel and supports `--incremental` and `--watch`.
- After editing the compiler or the logic, `./bootstrap.sh build/rattle` rebuilds from your existing compiler in about 45 minutes. A healthy source build can be silent for an hour.
- The tests run unverified programs, so the README says to run them in a sandbox.
- Also missing, beyond the four named above: unwind tables, `static mut`, `union`, `repr(packed)`, `asm!` and `include_bytes!`.

## Try it

**On paper (no install)**

- [ ] Write your team's inner loop today, from edit to feedback, with a time for each step. Which Rattle loop would replace each step, and what does each one give up?

**In your browser (the [playground](https://amitj.me/rusticrattle/play/) checks AnTT, the language of Rattle's contracts)**

- [ ] Open [a hole](https://amitj.me/rusticrattle/play/#holes) and check it. The guide says that a build prints what it needs at a `?`. Here you can see that, then fill the hole.

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] Time three things on your machine: the first `bazel run //tests/programs/cat`, a second run with no change, and a `.dev` recheck after a one-line edit.

## Transcript

Let's talk about the day to day. What does it actually feel like to build with Rattle?

The README gives two ways in. Getting started with Bazel, a first build takes about five minutes on twelve cores. A full bootstrap from source is the patient one: four to six hours, with thirty-two gigabytes of memory.

After that, Bazel runs the show. A normal build verifies the whole crate, and it fails unless every proof checks.

For quick turns there's a dev target that rechecks only what changed. And an unproved build skips the proofs entirely, with no guarantees at all.

And be ready for gaps. No package manager, no procedural macros, no build scripts, and no debug line information yet.

So here's the practical question: could your team work inside that loop today?

## Checkpoint

**Could your team work inside that loop today?**

<details><summary>A model answer</summary>

Check three things: Linux x86-64 build machines with enough memory; a codebase that needs no macros, build scripts or external packages; and a tolerance for debugging without line information.

</details>

## Sources

- [Compiler README (building from source)](https://github.com/anthropics/rattle/blob/main/rattle/README.md)
- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
