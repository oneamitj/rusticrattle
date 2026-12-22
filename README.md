# Rustic Rattle

An unofficial crash course on [Rattle](https://github.com/anthropics/rattle), Anthropic's research-preview programming language that proves code correct down to the bytes of the executable. Twelve short episodes for solution architects, with a learning path, deeper notes and exercises.

**Site:** https://amitj.me/rusticrattle/

> **Read this first.** Rattle is a research preview: not maintained, not security audited, not for production. This course was built from the public repository in December 2026. Anthropic did not produce or endorse it.

## The learning path

1. **Orient** (episodes 1 and 2): say what a green build proves and draw the proof chain.
2. **Trust** (episodes 3 and 4): state the guarantee and list what it rests on, holes included.
3. **Design with contracts** (episodes 5 to 9): pick a tier, read a contract, estimate proof effort, count the borders.
4. **Decide** (episodes 10 to 12): run the build loop, set a review rule, write a fit note.

Three ways through: read (about 13 minutes), study (about 2 hours with the notes and on-paper exercises), or build (a weekend, adding the lab exercises). To read it here on GitHub, start at [episodes/](episodes/README.md).

## What is here

| Path | What it is |
|---|---|
| `index.html` | Home page: the proof chain and the learning path |
| `01-why-rattle-exists.html` to `12-is-rattle-a-fit.html` | One page per episode: the episode in brief, key points, deeper notes, exercises, checkpoint, sources |
| `lab.html`, `LAB.md` | How to set up a machine for the hands-on exercises |
| `episodes/` | Every episode as Markdown |
| `llms.txt`, `llms-full.txt`, `course.json` | For AI agents: an index, the whole course in one Markdown file, and the outline as data |
| `sitemap.xml`, `robots.txt`, `404.html`, `.nojekyll` | For crawlers and GitHub Pages |
| `assets/` | The stylesheet, page script, icon and sharing card |
| `media/` | Optional episode videos (`ep01.mp4` to `ep12.mp4`) |
| `src/`, `tools/` | The transcripts and the script that builds everything above |

Everything except `LAB.md`, `README.md`, `media/`, `src/` and `tools/` is generated. Change the course in `tools/`, not in the generated files.

## Rebuild

```
python3 tools/build_site.py
```

It needs Python 3 and nothing else. The design, the learning path and each episode's title, key points and checkpoint are in `tools/build_site.py`. The deeper notes, exercises and lab page are in `tools/site_extra.py`. The sharing card `assets/og.png` is a 1200 by 630 screenshot of `tools/og_card.html`.

## Videos

Videos are optional. Put an episode's YouTube id in `src/youtube.json` (`{"1": "VIDEO_ID"}`), or save the file as `media/ep01.mp4` to `media/ep12.mp4`, and rebuild: that episode gets a video player, a transcript and video metadata for search engines. With all twelve in place the site words itself as a video course.

## Deployment

GitHub Pages serves the `gh-pages` branch from its root folder. To publish what is on `main`:

```
git push origin main:gh-pages
```

To publish on every push to `main` instead, set the source to `main` under Settings, Pages; the `gh-pages` branch can then be deleted.

The address `https://amitj.me/rusticrattle/` is written into every page's canonical link, sharing tags, sitemap and `llms.txt` (`oneamitj.github.io/rusticrattle/` redirects there). If the address changes, change `SITE_URL` at the top of `tools/build_site.py` and rebuild.

## Being found

Each page has its own title, description, canonical address, sharing tags and schema.org data (a `Course` on the home page, a `LearningResource` per episode). Three things are outside this repository:

- **Submit the sitemap.** Add the site to Google Search Console and Bing Webmaster Tools and submit `https://amitj.me/rusticrattle/sitemap.xml`.
- **Mind where `robots.txt` lives.** Crawlers read `robots.txt` only at the root of a host, so the file that counts is `https://amitj.me/robots.txt`, served from the `oneamitj.github.io` repository; a `Sitemap:` line there pointing to this sitemap helps. The same goes for `llms.txt` at the root of the host.
- **Link to it.** A link from your own site or profile is what gets a new site crawled soonest.

## Sources

- [Rattle repository and README](https://github.com/anthropics/rattle)
- [Rattle guide](https://github.com/anthropics/rattle/blob/main/rattle/docs/GUIDE.md)
- [Threat model](https://github.com/anthropics/rattle/blob/main/rattle/docs/THREAT_MODEL.md)
- [Compiler README](https://github.com/anthropics/rattle/blob/main/rattle/README.md)

Code marked "sketch" in the exercises is not from the Rattle repository.
