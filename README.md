# Rustic Rattle

An unofficial crash course on [Rattle](https://github.com/anthropics/rattle), Anthropic's research-preview programming language that proves code correct down to the bytes of the executable. Twelve short narrated episodes for solution architects, with a learning path, deeper notes and exercises.

**Site:** https://oneamitj.github.io/rusticrattle/ (once GitHub Pages is switched on, see below)

> **Read this first.** Rattle is a research preview: not maintained, not security audited, not for production. This course was built from the public repository in December 2026. Anthropic did not produce or endorse it.

## The learning path

1. **Orient** (episodes 1 and 2): say what a green build proves and draw the proof chain.
2. **Trust** (episodes 3 and 4): state the guarantee and list what it rests on, holes included.
3. **Design with contracts** (episodes 5 to 9): pick a tier, read a contract, estimate proof effort, count the borders.
4. **Decide** (episodes 10 to 12): run the build loop, set a review rule, write a fit note.

Three ways through: watch (about 13 minutes), study (about 2 hours with the notes and on-paper exercises), or build (a weekend, adding the lab exercises). To read it here on GitHub, start at [episodes/](episodes/README.md).

## What is here

| Path | What it is |
|---|---|
| `index.html` | Home page: the proof chain and the learning path |
| `01-why-rattle-exists.html` to `12-is-rattle-a-fit.html` | One page per episode: video, key points, deeper notes, exercises, transcript, checkpoint, sources |
| `lab.html`, `LAB.md` | How to set up a machine for the hands-on exercises |
| `episodes/` | Every episode as Markdown |
| `llms.txt`, `llms-full.txt`, `course.json` | For AI agents: an index, the whole course in one Markdown file, and the outline as data |
| `sitemap.xml`, `robots.txt`, `404.html`, `.nojekyll` | For crawlers and GitHub Pages |
| `assets/` | The stylesheet, page script, icon and sharing card |
| `media/` | Where the episode videos go (`ep01.mp4` to `ep12.mp4`); empty for now |
| `src/`, `tools/` | The transcripts and the script that builds everything above |

Everything except `LAB.md`, `README.md`, `media/`, `src/` and `tools/` is generated. Change the course in `tools/`, not in the generated files.

## Rebuild

```
python3 tools/build_site.py
```

It needs Python 3 and nothing else. The design, the learning path and each episode's title, key points and checkpoint are in `tools/build_site.py`. The deeper notes, exercises and lab page are in `tools/site_extra.py`. The sharing card `assets/og.png` is a 1200 by 630 screenshot of `tools/og_card.html`.

## The videos

The episodes were made as narrated animations in Claude and are not in this repository yet. Until they are, each episode page says so and points to its transcript.

To add them: export each episode as an MP4, save the files as `media/ep01.mp4` to `media/ep12.mp4`, and rebuild. Episodes that have a file get a video player and video metadata for search engines.

## Publish with GitHub Pages

In the repository's settings, open Pages, choose "Deploy from a branch", and pick the `main` branch and the root folder.

The address `https://oneamitj.github.io/rusticrattle/` is written into every page's canonical link, sharing tags, sitemap and `llms.txt`. For a custom domain, change `SITE_URL` at the top of `tools/build_site.py` and rebuild.

## Being found

Each page has its own title, description, canonical address, sharing tags and schema.org data (a `Course` on the home page, a `LearningResource` per episode). Three things are outside this repository and worth doing once the site is live:

- **Submit the sitemap.** Add the site to Google Search Console and Bing Webmaster Tools and submit `https://oneamitj.github.io/rusticrattle/sitemap.xml`.
- **Mind where `robots.txt` lives.** Crawlers read `robots.txt` only at the root of a host, so the one in this repository takes effect only with a custom domain. Under `oneamitj.github.io` the file that counts is the one in the `oneamitj.github.io` repository; a `Sitemap:` line there pointing to this sitemap helps.
- **Link to it.** A link from your own site or profile is what gets a new site crawled soonest.

## Sources

- [Rattle repository and README](https://github.com/anthropics/rattle)
- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
- [Compiler README](https://github.com/anthropics/rattle/blob/main/rattle/README.md)

Code marked "sketch" in the exercises is not from the Rattle repository. No licence has been chosen for this course yet.
