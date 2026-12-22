# Episode 9: Threads and async

Stage C, Design with contracts. 52 s. [Watch the video](https://claude.ai/artifact/VMsVw58Lj2P8egajJfgE4g) (needs access in Claude).

> The guarantee covers every thread schedule, and deadlock freedom can be proved with leveled locks.

## Key points

- A plain `Mutex` needs no proofs but may deadlock.
- `Mutex` gives each lock a numeric level. You show that locks are taken from the highest level down and that every guard is released.
- Rattle proves deadlock freedom only if `main` is `#[total]`.
- Pinning is part of the language: futures are polled through `&pin mut`. `async fn` and `async` blocks can carry contract clauses; `async` closures cannot yet.
- A program is a single process, and the library cannot start another.

## Go deeper

- `lock()` and `join()` need no `unwrap()`. Dropping a `JoinHandle` detaches its thread.
- `Relaxed` atomics behave like acquires or releases.
- `Pin` is an alias for `&pin mut T`, and a struct field marked `pin` is pinned too.
- `async` closures cannot yet carry clauses or lend out what they capture.
- A crate that uses `thread_local!`, or a static that calls into the library, needs `const_eval = True` in its Bazel rule.

## Try it

**On paper (no install)**

- [ ] Draw the locks of one service you know. Give each a level so that every code path takes them from the highest down. Wherever you cannot, you have found a possible deadlock.
- [ ] Would that service's `main` be total? If not, what does that cost you here?

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] Find a threaded program under `tests/` and check which kind of mutex it uses, plain or leveled.

## Transcript

Threads are where careful code goes wrong. In Rattle, the guarantee holds for every order the threads could run in.

A plain mutex needs no proof at all. But be careful: it can still deadlock.

A leveled mutex gives every lock a number. You show that locks are taken from the highest level down, and that every guard is released.

Then Rattle proves there is no deadlock. One condition: main has to be total.

Async is built in, too. Pinning is part of the language, and async functions carry contracts just like any other.

And one limit to keep in mind: a Rattle program is a single process. So where would deadlock freedom matter most in your system?

## Checkpoint

**Where would deadlock freedom matter most in your system?**

<details><summary>A model answer</summary>

Wherever a hang is worse than a crash: long-running services, control loops, anything that holds several locks at once. Those are the places where leveled locks and a total `main` earn their cost.

</details>

## Sources

- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
- [Rattle repository and README](https://github.com/anthropics/rattle)
