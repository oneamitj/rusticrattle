# Rustic Rattle

An unofficial crash course on [Rattle](https://github.com/anthropics/rattle), Anthropic's research-preview programming language that proves code correct down to the bytes of the executable. Twelve short narrated episodes for solution architects, with a learning path, deeper notes and exercises.

> **Read this first.** Rattle is a research preview: not maintained, not security audited, not for production. This course was built from the public repository in December 2026. Anthropic did not produce or endorse it.

## What is here

| Path | What it is |
|---|---|
| `index.html` | The course website, one self-contained page: learning path, twelve episode pages, lab setup |
| `404.html`, `.nojekyll`, `assets/` | What a deployed site wants: a not-found page, plain static serving, the icon and the sharing card |
| `episodes/` | The same course as Markdown, one file per episode, readable on GitHub |
| `LAB.md` | How to set up a machine for the hands-on exercises |
| `media/` | Where the episode videos go (`ep01.mp4` to `ep12.mp4`); empty for now |
| `src/` | The narration transcripts the site is built from |
| `tools/` | The script that builds `index.html`, `404.html` and `episodes/`, and the sharing card's source |

## The learning path

1. **Orient** (episodes 1 and 2): say what a green build proves and draw the proof chain.
2. **Trust** (episodes 3 and 4): state the guarantee and list what it rests on, holes included.
3. **Design with contracts** (episodes 5 to 9): pick a tier, read a contract, estimate proof effort, count the borders.
4. **Decide** (episodes 10 to 12): run the build loop, set a review rule, write a fit note.

Three ways through: watch (about 13 minutes), study (about 2 hours with the notes and on-paper exercises), or build (a weekend, adding the lab exercises). Start at [episodes/](episodes/README.md).

## The videos

The episodes were made as narrated animations in Claude and are not in this repository yet. Until they are, each episode links to its video in Claude, which only opens for people who have been given access.

To add them: export each episode as an MP4, save the files as `media/ep01.mp4` to `media/ep12.mp4`, and rebuild. Episodes that have a file get a normal video player; the rest keep their link.

## Rebuild

```
python3 tools/build_site.py
```

It needs Python 3 and nothing else. The design (styles, layout, page script), the learning path and each episode's title, key points and checkpoint are in `tools/build_site.py`. The deeper notes, exercises and lab page are in `tools/site_extra.py`. Edit, then run it again.

The sharing card `assets/og.png` is a 1200 by 630 screenshot of `tools/og_card.html`.

## Publish with GitHub Pages

In the repository's settings, open Pages, choose "Deploy from a branch", and pick the `main` branch and the root folder. The site is `index.html` at the root, so nothing else is needed. It will be served at https://oneamitj.github.io/rusticrattle/.

That address is written into the page's sharing tags. If you use a custom domain, change `SITE_URL` at the top of `tools/build_site.py` and rebuild.

## Sources

- [Rattle repository and README](https://github.com/anthropics/rattle)
- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
- [Compiler README](https://github.com/anthropics/rattle/blob/main/rattle/README.md)

Code marked "sketch" in the exercises is not from the Rattle repository. No licence has been chosen for this course yet.
