# Rustic Rattle

An unofficial crash course on [Rattle](https://github.com/anthropics/rattle), Anthropic's research-preview programming language that proves code correct down to the bytes of the executable. Twelve short episodes for solution architects, with a learning path, deeper notes and exercises.

**Site:** https://amitj.me/rusticrattle/  
**Videos:** https://www.youtube.com/playlist?list=PLcAAqcHmDDWA

> Rattle is a research preview: not maintained, not security audited, not for production. This course was built from the public repository in December 2026. Anthropic did not produce or endorse it.

## The learning path

1. **Orient** (episodes 1 and 2): say what a green build proves and draw the proof chain.
2. **Trust** (episodes 3 and 4): state the guarantee and list what it rests on, holes included.
3. **Design with contracts** (episodes 5 to 9): pick a tier, read a contract, estimate proof effort, count the borders.
4. **Decide** (episodes 10 to 12): run the build loop, set a review rule, write a fit note.

Three ways through: read (about 13 minutes), study (about 2 hours with the notes and on-paper exercises), or build (a weekend, adding the lab exercises). To read it here on GitHub, start at [site/episodes/](site/episodes/README.md).

## What is here

```
src/       what you edit: transcripts, lab guide, YouTube ids, sharing card, the playground's scripts and examples
tools/     the scripts that build and publish the site (course text is in here too)
site/      the finished site; generated, so don't edit it by hand
research/  notes behind the site's decisions, such as running Rattle's proof checker in a browser
```

| To change | Edit |
|---|---|
| Design, learning path, episode titles, key points, checkpoints | `tools/build_site.py` |
| Deeper notes, exercises, the lab page | `tools/site_extra.py` |
| The lab guide in Markdown | `src/lab.md` |
| Episode narration as text | `src/transcripts.json` |
| Which video belongs to which episode | `src/youtube.json` |
| Sharing card | `src/og.png`, a 1200 by 630 screenshot of `src/og_card.html` |
| The playground's text and layout | `tools/build_site.py` (look for `play`) |
| The playground's examples | `src/play/examples/`, and their titles in `tools/build_site.py` |
| Which episodes send the reader to the playground, and what they ask | `PLAY` at the end of `tools/site_extra.py` |
| How the playground runs the checker | `src/play/play.js`, `worker.js` and `sw.js` |

Besides the pages, `site/` holds each episode as Markdown (`episodes/`), and `llms.txt`, `llms-full.txt` and `course.json` for AI agents.

## Build and publish

```
python3 tools/build_site.py     # rebuilds site/, needs Python 3 only
git commit -am "What changed"
git push
tools/publish.sh                # puts site/ online
```

GitHub Pages serves the `gh-pages` branch. `tools/publish.sh` makes the committed `site/` folder the content of that branch, so keep Pages set to `gh-pages`, not `main`.

The address `https://amitj.me/rusticrattle/` is written into every page (`oneamitj.github.io/rusticrattle/` redirects there). If it changes, change `SITE_URL` at the top of `tools/build_site.py` and rebuild.

## The playground

`site/play/` runs AnTT, the proof checker of Rattle, in the reader's browser. It checks proofs and contracts written in AnTT. It does not compile Rattle programs: [the research note](research/wasm-compiler/README.md) says why that is not possible today.

- **Three files there are built, not written:** `antt.wasm.gz` (the checker, 19 MB), `libs.js` and `std.json`. `tools/build_play.sh /path/to/rattle` rebuilds them from a clone of the Rattle repository. It needs rustup and Node and takes about 15 minutes, and you only need it when Rattle or the patch changes.
- **The page isolates itself.** WebAssembly threads need two response headers that GitHub Pages cannot send, so `sw.js`, a service worker, adds them. It controls only `/play/`. The first visit reloads once.
- **Keep videos off that page.** An isolated page cannot embed a YouTube player.
- **To check it locally,** serve `site/` over HTTP on `localhost`. Opened from disk, the page cannot start the service worker.

## Videos

Add an episode's YouTube id to `src/youtube.json` and rebuild. The episode then gets a player and video metadata for search engines; until then its page says the video is coming soon and shows the narration as text. With all twelve in place the site words itself as a video course.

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
