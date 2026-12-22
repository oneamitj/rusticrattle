# Episode 6: Specs, models and invariants

Stage C, Design with contracts. 1 min 6 s. [Watch the video](https://www.youtube.com/watch?v=jDrE6fnNVZc).

> Contracts are written with definitions kept in `specs/`, and those definitions are what a reviewer ends up trusting.

## Key points

- Crate layout: `src/` holds code and contracts, `specs/` the definitions contracts use, `proofs/` the proofs, and `lemmas/` proofs other crates can import. Specs and proofs are written in AnTT.
- For `&mut`, `.old` is the value before the call and `.new` the value when the borrow ends. For `&`, `.now` is the value pointed to.
- The `Model` trait says what contracts see a type as: one mathematical value computed from its fields.
- A `ghost` field exists only in proofs. Code that creates or changes the value proves the invariant, and code that holds the value may assume it.

## Go deeper

- The guide's example is a struct `Even` with the ghost field shown above, plus `impl Model for Even`. Its model is a natural number, which lets the constructor promise that its result is 0 without mentioning fields.
- `larger`, used by the `max` contract in episode 1, is an ordinary definition in `specs/Lib.antt`.
- Nothing proves that a definition in `specs/` means what you intended. Specs are read, not checked.
- `lemmas/` holds proofs that other crates can import; `proofs/` stays private to the crate.
- The README lists contract legibility, for readers unfamiliar with AnTT, as an open question.

## Try it

**On paper (no install)**

- [ ] For a stack or queue type you know well, write two things in English: its model (what a contract should see it as) and one invariant its fields always keep.
- [ ] Write the contract of its push in English using "old" and "new". Compare it with the guide's line above.

**In your browser (the [playground](https://amitj.me/rusticrattle/play/) checks AnTT, the language of Rattle's contracts)**

- [ ] Open [a contract with two parts](https://amitj.me/rusticrattle/play/#clamp). `InRange` is a definition of the kind that a crate keeps in `specs/`, and the two proofs are of the kind that it keeps in `proofs/`.
- [ ] Open [a length in the type](https://amitj.me/rusticrattle/play/#vectors). Find why `first` needs no check, then add the two lines that the example suggests.

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] The guide points to `tests/programs/vec/app` for a worked crate. Find one definition in its `specs/` that a contract in `src/` uses, and follow it in both directions.

## Transcript

A contract is only as good as the words it's written in. So let's see where those words live.

A Rattle crate keeps everything in plain sight. Code and contracts live in the source folder.

The definitions those contracts use live in specs. Proofs live in proofs, and proofs that other crates can use live in lemmas.

Contracts talk about change with two small words. Old is the value before the call. New is the value when the borrow ends.

So a push can promise this: the new list is the old list, plus one value.

A model says what a type looks like to a contract: a simple mathematical value in place of its fields.

And a ghost field carries an invariant that exists only in proofs. Whoever changes the value proves it. Whoever holds the value can rely on it.

Contracts and specs are what you end up trusting. So here's my question: who on your team would read them?

## Checkpoint

**Who on your team would read the contracts and specs?**

<details><summary>A model answer</summary>

Someone has to: they are the part no machine validates. Plan for a reviewer who can read AnTT, and note that the README lists contract legibility, for readers unfamiliar with AnTT, as an open question.

</details>

## Sources

- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
- [Rattle repository and README](https://github.com/anthropics/rattle)
