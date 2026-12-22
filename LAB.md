# Set up the lab

For the "In the lab" exercises. Taken from the Rattle compiler README and guide, December 2026.

> **Use a throwaway machine.** Rattle is a research preview that is not security audited, and its test suite runs unverified programs. A spare box, a VM or a container is the right place for it. Nothing here is for production.

## What you need

- x86-64 Linux with AVX2. There is no other supported platform.
- 16 GiB of memory and about 10 GB of disk for the basic setup.
- Network access, gcc, and Bazelisk installed as `bazel`.
- No such machine? Every "On paper" exercise works without an install, and a rented cloud VM of that shape is enough for the lab.

## First run

1. Get the repository.

   ```
   git clone https://github.com/anthropics/rattle.git
   cd rattle/rattle
   ```

2. Prove a program and run it. This one copies its input to its output. The first build also checks the logic and standard library, about 5 minutes on 12 cores.

   ```
   echo hello | bazel run //tests/programs/cat
   ```

3. Run a crate's test functions.

   ```
   bazel test //tests/runner/stack:stack_test
   ```

## A crate of your own

- Make a folder with a `BUILD.bazel` and a `src/` folder whose root is `src/main.rt` (or `src/lib.rt`). Add `specs/`, `proofs/` and `lemmas/` when you need them.
- The guide's rule for a binary:

  ```
  load("@rattle//bazel:rules.bzl", "rattle_binary")

  rattle_binary(
      name = "program",
      deps = ["@rattle//library/std"],
  )
  ```

- The guide shows no starter source file. Copy a small program from the repository, such as `tests/programs/cat` or `tests/first_programs/bank`, and change it.
- While you edit, `bazel run //PACKAGE:NAME.dev` rechecks only what changed; add `-- --only PREFIX` to narrow it to some functions. A normal build is still what verifies the whole program.
- When a proof is missing, the build prints each open goal with what is known at that point. Write `?` for an unfinished part of a proof and the build prints what it needs there.

## Worth knowing

- `rattle build --unproved` skips every proof and is the quickest way to iterate on code. Those builds carry no guarantees; the README warns that even safe code can corrupt memory in them.
- Larger examples live in `examples/`: `exprc` (a compiler), `zlib` and `ray_tracer`, each with its own README.
- The full test suite wants 32 GiB of memory and 100 GB of disk, and runs for about 90 and 45 minutes on 12 cores. Run it in a sandbox.
- Building the compiler from source is optional: it needs rustup and 32 GiB, and takes 4 to 6 hours.

## Sources

- [Compiler README](https://github.com/anthropics/rattle/blob/main/rattle/README.md)
- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
