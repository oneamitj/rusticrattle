# Episode 8: Foreign code, unsafe and axioms

Stage C, Design with contracts. 1 min 1 s. [Watch the video](https://claude.ai/artifact/NcNtUWYsj4UsNSnBYsikQ1) (needs access in Claude).

> The proof stops at every border with code Rattle cannot see. What crosses it is assumed.

## Key points

- Calling a foreign function takes its contract as an axiom, and one false axiom voids every guarantee.
- The axioms a build relies on are written out by name, so they can be reviewed.
- `unsafe` marks where the borrow checker is not enough and a handwritten proof is owed. An `asm fn` is different: its machine code is verified against its contract.
- Proofs use no logical axioms by default. Excluded middle (`Prim.Axiom.lem`) and choice (`Prim.Axiom.ac`) are listed in the Bazel rule, and every dependent crate must list the same ones.
- A program that foreign code calls into needs `proved = False`.

## Go deeper

- A verified crate cannot depend on a `proved = False` crate, so an unproved part cannot hide underneath a proved one.
- A crate cannot declare axioms of its own. It can use axioms from an AnTT library, and verifying a program prints each axiom's name and type.
- The threat model describes a file per build that lists the axioms it relied on.
- In the audit by AI agents, foreign-function handling was one of the three places bugs were found.
- Some unsafe-adjacent features are missing altogether: `asm!`, `union`, `static mut` and `repr(packed)`.

## Try it

**On paper (no install)**

- [ ] List every foreign dependency of one service: C libraries, system-call wrappers, crypto. For each, write the one-sentence contract you are assuming today without proof.
- [ ] Which of those would you least like to see in a list of axioms with your name on the review?

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] Build a program from the repository and look at the axioms the build reports. Is the list empty for `tests/programs/cat`?

## Transcript

Sooner or later, your proved program has to call code that Rattle can't see. So what happens to the proof at that border?

A foreign function's contract is taken as an axiom. It's assumed, never proved. And one false axiom is enough to undo every guarantee.

So Rattle keeps the list honest. Every axiom a build relies on is written out, by name, for you to review.

Unsafe marks the places where the borrow checker isn't enough, and you owe a proof by hand. Assembly functions are different: their machine code is verified against the contract.

Even in logic, axioms are opt-in. Want excluded middle, or choice? You list them in the build rule, and every crate that depends on yours must list them too.

So the proof stops at the border, and your trust begins. How many borders does your system have?

## Checkpoint

**How many borders does your system have?**

<details><summary>A model answer</summary>

Count every foreign call, every unsafe block and every axiom. Each is a place where review has to do the work a proof does elsewhere, so fewer and narrower borders mean less to trust.

</details>

## Sources

- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
