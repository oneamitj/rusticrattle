# Episode 5: Assurance tiers

Stage C, Design with contracts. 58 s. [Watch the video](https://www.youtube.com/watch?v=s5oM4g-SN1M).

> Each function chooses how much it promises, from no contract at all up to `#[total]`.

## Key points

- No contract: no undefined behaviour, and no IO except through arguments or a static. It may panic or never return.
- `requires { P }`: every verified caller proves P, and nothing checks it at run time. `ensures { Q }`: Q holds if the function returns.
- `#[never_panics]`: it does not panic. `#[total]`: it does not panic and terminates if no thread is starved, so total code does no IO.
- `#[unconfined]` allows exit and any IO, and Rust-dialect crates generally default to it. A crate-wide `#![total]` or `#![never_panics]` sets a default, and `#[partial]` opts one function out.
- Rust-dialect code is proved safe with no contracts or handwritten proofs. It can still panic, run forever or print the wrong answer.

## Go deeper

- A crate-wide `#![total]` or `#![never_panics]` sets the default, and `#[partial]` opts a single function out of a crate-wide total.
- Total code does no IO because a system call may block, which would break the promise to terminate.
- The Rust dialect is chosen with `#![dialect(Rust)]` or a `.rs` file. There, overflow and out-of-bounds indexing panic instead of creating proof obligations, floats can be NaN, and every type you declare can be dropped.
- The two dialects can call each other, so a crate can start in the Rust dialect and tighten one module at a time.
- The guide calls the Rust dialect the easiest place to start.

## Try it

**On paper (no install)**

- [ ] Take five functions from one module. Give each a tier (no contract, requires and ensures, never panics, total, unconfined) and a one-line reason.
- [ ] For one of them, write the `requires` in plain English. Which callers would now have to prove it, and could they?

**In your browser (the [playground](https://amitj.me/rusticrattle/play/) checks AnTT, the language of Rattle's contracts)**

- [ ] Open [index bounds](https://amitj.me/rusticrattle/play/#bounds). Each claim has the shape of a contract: what stands before the last arrow is a `requires`, and what stands after it is an `ensures`. Nothing in the file runs.
- [ ] Open [code against its specification](https://amitj.me/rusticrattle/play/#spec). It proves what the code computes, which is more than proving it safe. Break `double` as the example suggests, and see what the checker says.

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] Make a crate of your own in the Rust dialect with no contracts (see [the lab page](../LAB.md)) and build it.
- [ ] Add an `ensures` to one function and build again. Read what the build now asks you to prove.

## Transcript

You don't have to prove everything at once. Rattle lets you choose how much each function promises, one step at a time.

With no contract at all, a function still has no undefined behaviour. It may panic, or never return.

Add requires, and every caller must prove your condition. Nothing checks it while the program runs.

Add ensures, and you promise what is true when the function returns.

Never panics is the next step up. And total means it never panics and it finishes, so total code does no input or output.

And here's a gentle way in. Code in the Rust dialect is proved safe with no contracts and no proofs by hand. It can still panic, or print the wrong answer.

So think about your own system: which parts deserve total, and which are fine with just safe?

## Checkpoint

**Which parts of your system deserve `#[total]`, and which are fine with just safe?**

<details><summary>A model answer</summary>

One reasonable split: pure core logic such as parsers, codecs, state machines and arithmetic is where total pays off, because total code does no IO anyway. Code that talks to the outside world has to be unconfined, so aim there for memory safety and clear `ensures` clauses.

</details>

## Sources

- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
