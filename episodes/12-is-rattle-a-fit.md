# Episode 12: Is Rattle a fit?

Stage D, Decide. 58 s. [Watch the video](https://claude.ai/artifact/APgfSp3Gc1smDBih8RmjCh) (needs access in Claude).

> Not for production, narrow for now, and a rich place to learn ideas that will outlast the tool.

## Key points

- Research preview: not maintained, not security audited, not accepting contributions, not for production.
- Narrow: x86-64 Linux only, a single process, no package manager.
- Good for study: small, self-contained components. The team's own examples are a zlib implementation and a ray tracer, with benchmark figures the README calls preliminary.
- Ideas worth keeping: contracts as the interface, a documented trusted base, and proofs that reach the executable's bytes.

## Go deeper

- The README's numbers are its own and marked preliminary: the verified zlib decompresses whole files about 1.5 times as fast as libdeflate, and the ray tracer is described as competitive with industry ray tracers on millions of shapes.
- The examples in the repository are `examples/exprc` (a compiler), `examples/zlib` and `examples/ray_tracer`.
- The optimising back end is itself verified, and the README describes it as competitive with LLVM at O3.
- Status, once more: not maintained, not accepting contributions, not security audited, not for production.

## Try it

**On paper (no install)**

- [ ] Write a one-page fit note for one component: why correctness matters there, whether the platform fits, how many borders it has, who would read its contracts, and what you would stop doing if this worked.

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] Read `examples/zlib/README.md` and find the example's top-level contract. Can you explain it to a colleague in two sentences?
- [ ] The capstone: prove one small pure function of your own from end to end, such as a checksum or a bounds calculation. Write the contract first.

## Transcript

So, twelve episodes later: is Rattle a fit for you? Let's be honest about it together.

Not for production. It's a research preview: not maintained, not security audited, and not accepting contributions.

And it's narrow for now. One platform, x86-64 Linux. One process. No package manager.

But as a place to learn, it's rich. Try a small, self-contained piece, the kind the team built themselves: a decompressor, a ray tracer.

And the ideas travel, whatever happens to the tool. Contracts as the interface. A trusted base short enough to read. Proofs that go all the way down to the bytes.

So here's your last checkpoint: what is the smallest thing you could prove this month? Thank you for learning with me.

## Checkpoint

**What is the smallest thing you could prove this month?**

<details><summary>A model answer</summary>

Pick one pure function you trust least: a parser, a checksum, a bounds calculation. Write its contract first, then see how far the compiler and a default tactic take you. Most of the lesson is in writing the contract.

</details>

## Sources

- [Rattle repository and README](https://github.com/anthropics/rattle)
- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
