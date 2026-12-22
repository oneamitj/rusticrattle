# Episode 11: Agents and review

Stage D, Decide. 54 s. [Watch the video](https://claude.ai/artifact/8ARnLnc6aWhtt88mSz8CQX) (needs access in Claude).

> If models write the code and the proofs, people are left reviewing the contracts.

## Key points

- The README's premise: LLMs will write most code, so formal verification is needed to make it correct and secure, and smarter models can help mechanise the proofs.
- The repository ships two skills in the Agent Skills format, to copy into a tool's skills folder.
- A proof shows that code meets its contract. If the contract says too little, the proof still passes.
- The README lists contract legibility, for readers unfamiliar with AnTT, as an open question.

## Go deeper

- The skills are in the repository's `skills/` folder and follow the Agent Skills format, so they can be copied into the skills folder of a tool that supports it.
- The guide itself says nothing about agents; the premise is in the README.
- The threat model lists misleading contracts among its known holes, and the audit by AI agents found bugs in contracts.
- Contract legibility is listed in the README as an open question, which is the reviewer's problem in one phrase.

## Try it

**On paper (no install)**

- [ ] Write a two-line review rule for your team: what an agent may change without review, and what always needs a person.
- [ ] Take the contract of `max` from episode 1 and weaken it in English so that a wrong implementation would still pass. That is what a reviewer has to catch.

**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**

- [ ] Copy the two skills from `skills/` into your coding tool and ask the model to add a contract to a small function. Review only the contract. Did it say enough?

## Transcript

Here's the bet behind Rattle. If models are going to write most of our code, something has to check that it's correct.

So the repo ships two skills, in the Agent Skills format. Copy them into your tool's skills folder, and your model learns to work with Rattle.

The division of labour is a nice one. The agent writes the code and the proofs. The checker decides whether they hold.

But notice what's left for you. A proof only shows that the code meets its contract. If the contract says too little, the proof still passes.

And reading contracts isn't easy yet. The README itself lists contract legibility as an open question.

So ask yourself: when an agent writes the proof, who reviews the contract?

## Checkpoint

**When an agent writes the proof, who reviews the contract?**

<details><summary>A model answer</summary>

A person who owns the requirement. One workable rule: treat any change to a contract or spec as a design change that needs human review, and let agents iterate freely on the code and proofs underneath it.

</details>

## Sources

- [Rattle repository and README](https://github.com/anthropics/rattle)
- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
