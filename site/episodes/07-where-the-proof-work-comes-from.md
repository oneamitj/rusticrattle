# Episode 7: Where the proof work comes from

Stage C, Design with contracts. 1 min. [Watch the video](https://www.youtube.com/watch?v=zmrmlL0Ih9U).

> Ordinary operators create proof obligations; the compiler takes memory and borrow reasoning and leaves you the rest.

## Key points

- Arithmetic must not overflow, division and remainder need a nonzero divisor, indexing and slicing must be in bounds, and `as` casts must fit.
- The compiler handles memory and borrow reasoning. A default tactic is opt-in, set in `proofs/Lib.antt`, and tries every goal you have not proved yourself.
- `prove! { ... }` adds a named goal that later goals can use. It never runs and is not part of the contract.
- Loops need an invariant and a decreasing measure, kept in `proofs/Invariants.antt`. Raw pointers need a handwritten separation-logic proof.

## Go deeper

- The full list from the guide: `+`, `-`, `*` and unary minus must not overflow; `/` and `%` need a nonzero divisor and no overflowing quotient; shifts need a valid count; indexing and slices must be in bounds, and string slices must fall on character boundaries; `n as u8` must fit; float arithmetic must not produce NaN.
- `usize` may have 32 bits unless the crate says `#![targets("x86_64-linux")]`. When you mean wrapping arithmetic, say so with `wrapping_add`.
- A failed build prints every open goal with what is known at that point. Write `?` for an unfinished part of a proof and the build prints what it needs there.
- The goals of a function live in a compiler-generated record, one field per goal. A `prove!` goal is available to later goals as `known.prove`.
- Automation: a default tactic set in `proofs/Lib.antt` tries every goal you left, and `grind_qf` handles equalities and arithmetic.
- A worked loop lives at `tests/programs/vec/app/proofs/Invariants.antt`, and the guide sends raw-pointer proofs to a separate document, `BY_HAND.md`.

## Try it

**On paper (no install)**

- [ ] Take a 20-line function with arithmetic and indexing. Circle every operator that would create a proof obligation, and count them.
- [ ] For one loop in it, state the invariant and the measure in plain English.

**In your browser (the [playground](https://amitj.me/rusticrattle/play/) checks AnTT, the language of Rattle's contracts)**

- [ ] Open [index bounds](https://amitj.me/rusticrattle/play/#bounds). One tactic, `omega`, settles each goal. Then open [induction](https://amitj.me/rusticrattle/play/#induction), where someone had to write the proof. Which of your own functions would be of which kind?
- [ ] Open [a proof as a chain of equations](https://amitj.me/rusticrattle/play/#chain) and replace one reason with `?`. The goal that the checker prints is the proof work that is left.

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] In your crate, write a function that adds two `u8` values, build, and read the open goal.
- [ ] Close that goal three ways: a `requires`, `wrapping_add`, or a wider return type. Which contract would your callers prefer?

## Transcript

So where does the proof work actually come from? Mostly from ordinary code, one small operator at a time.

Every plus must not overflow. Every division needs a divisor that isn't zero. Every index must be in bounds.

The good news is that you don't do it all. The compiler takes care of memory and borrowing, and hands you only the goals that remain.

You can switch on a default tactic to try those goals for you. And prove adds a stepping stone: a named fact that later goals can use.

Loops ask for two things: an invariant that holds on every pass, and a measure that always goes down.

The hard corner is raw pointers. Those need a separation logic proof, written by hand.

So before you start, ask yourself: how much of your code is arithmetic and loops, and how much is pointers?

## Checkpoint

**How much of your code is arithmetic and loops, and how much is pointers?**

<details><summary>A model answer</summary>

Treat it as a rough cost estimate. Arithmetic, indexing and loops produce many small goals that automation can often close. Raw pointers mean separation-logic proofs by hand, which is where the effort concentrates.

</details>

## Sources

- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
