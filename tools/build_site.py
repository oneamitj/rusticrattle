#!/usr/bin/env python3
"""Build the course site and everything that helps people, search engines and AI agents find and read it.

Writes, in site/:
  index.html, NN-title.html (one page per episode), lab.html, 404.html   the site
  assets/site.css, assets/site.js, assets/favicon.svg                    shared by every page
  episodes/*.md                                                          each episode as Markdown
  llms.txt, llms-full.txt, course.json                                   for AI agents
  sitemap.xml, robots.txt, .nojekyll                                     for crawlers and GitHub Pages

Needs Python 3 only. Videos are optional: an episode listed in src/youtube.json (or saved as site/media/epNN.mp4) gets a player and video metadata, and the
others are short reads.
`--single PATH` also writes the whole site as one self-contained page (used for the copy kept in Claude)."""
import datetime, html, json, os, re, shutil, sys
from site_extra import EXTRA, LAB_BODY, PLAY as PLAY_TASKS

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
OUT = os.path.join(ROOT, 'site')      # everything the site serves; tools/publish.sh puts this folder online
SITE_URL = 'https://amitj.me/rusticrattle/'      # where GitHub Pages serves this repository (oneamitj.github.io redirects here)
COURSE_REPO = 'https://github.com/oneamitj/rusticrattle'
AUTHOR = {'@type': 'Person', 'name': 'oneamitj', 'url': 'https://github.com/oneamitj'}
TODAY = datetime.date.today().isoformat()
REPO = 'https://github.com/anthropics/rattle'
SRC = {
    'readme': (REPO, 'Rattle repository and README'),
    'guide': (REPO + '/blob/main/rattle/docs/GUIDE.md', 'Rattle guide'),
    'threat': (REPO + '/blob/main/rattle/docs/THREAT_MODEL.md', 'Threat model'),
    'build': (REPO + '/blob/main/rattle/README.md', 'Compiler README (building from source)'),
}
# The learning path: each stage, what you can do after it, rough times (watching, unused, the rest; reading time is counted from the words), and its episodes.
STAGES = [
    ('A', 'Orient', 'You can say what a green build proves and draw the proof chain from memory.', ('3 min', '4 min', 'study 20 min, lab 30 min'), [1, 2]),
    ('B', 'Trust', 'You can state the guarantee precisely and list what it rests on, holes included.', ('3 min', '4 min', 'study 25 min, lab 45 min'), [3, 4]),
    ('C', 'Design with contracts', 'You can choose a tier for a function, read a contract and its specs, estimate proof effort, and count the borders where proof stops.', ('5 min', '9 min', 'study 1 hour, lab half a day'), [5, 6, 7, 8, 9]),
    ('D', 'Decide', 'You can run the build loop, set a review rule for agent-written proofs, and write a one-page fit note.', ('3 min', '5 min', 'study 30 min, lab half a day'), [10, 11, 12]),
]
scripts = json.load(open(os.path.join(ROOT, 'src', 'transcripts.json'), encoding='utf-8'))

FIG1 = '''<section class="sec"><h2>The contract on screen</h2>
<figure><pre><code>#[total]
<span class="k">pub fn</span> max(x: u8, y: u8) -&gt; u8
    <span class="p">ensures</span> { result ≡ specs.larger x y }
{
    <span class="k">if</span> x &lt; y { y } <span class="k">else</span> { x }
}</code></pre>
<figcaption>From the Rattle guide. <code>ensures</code> states what holds when the function returns, and <code>#[total]</code> adds that it never panics and terminates.</figcaption></figure></section>'''
FIG6 = '''<section class="sec"><h2>Two lines from the guide</h2>
<figure><pre><code><span class="p">ensures</span> { self.new ≡ self.old ++ [ value ] }

<span class="k">ghost</span> even: { n % 2 ≡ 0 },</code></pre>
<figcaption>From the Rattle guide. The first ties the value after a call to the value before it. The second is a field that exists only in proofs.</figcaption></figure></section>'''

EPS = [
 dict(n=1, title='Why Rattle exists', secs=79, film='https://claude.ai/artifact/LKEcMc4UCbS62rZc7wqbYc',
  blurb='Tests sample inputs. A proof covers all of them, and here a failed proof fails the build.',
  one='Rattle puts the proof inside the build, so code that cannot be proved against its contract does not ship.',
  points=['Tests check the inputs someone thought of. A proof covers every input, and a machine checks the proof.',
          'Rattle looks like Rust. A function can carry a contract, written in a proof assistant called AnTT.',
          'The compiler turns each contract into proof obligations. A failed proof fails the build. Opting out with <code>--unproved</code> removes every guarantee.',
          'The project states three goals: correctness, fast compilation and fast binaries. Its README bets that smarter models can help write the proofs.',
          'It is a research preview, released on 17 December 2026 under Apache 2.0, for x86-64 Linux only.'],
  extra=FIG1, q='When a Rattle build goes green, what exactly has been proved?',
  a=['<strong>Proved:</strong> every obligation the compiler generated from your contracts was checked by AnTT. If the trusted base is sound, no run of the binary has undefined behaviour and <code>main</code>\'s contract is met.',
     '<strong>Not proved:</strong> that the contracts say what you meant, that the front end translated your source faithfully, or anything about time, memory use or side channels. And none of it holds for code built with proofs switched off.'],
  src=['readme', 'guide', 'threat']),
 dict(n=2, title='The proof chain', secs=72, film='https://claude.ai/artifact/SDqWtRTVY1u36ZDvbxTast',
  blurb='Which stretch carries proofs, and which two links are taken on trust.',
  one='A proved middle sits between two assumed ends: the front end is trusted, and the machine model is tested.',
  points=['The front end turns source into MIR. That step is trusted, not proved: the surface language has no formal semantics yet.',
          'Contracts become proof goals over MIR, and the AnTT proof checker checks each one.',
          'The back ends are proved to preserve the program\'s meaning, down to the x86 bytes of the executable.',
          'Those bytes are proved against a model of the processor and Linux. The model is tested against real hardware, not proved.'],
  q='If the front end gets your source wrong, what did the proof actually prove?',
  a=['It proved a property of the MIR the front end produced, not of the source you wrote. The threat model says the front end is known to miscompile some programs, so a contract can hold for a program that is not quite yours.'],
  src=['readme', 'threat']),
 dict(n=3, title='The guarantee, precisely', secs=70, film='https://claude.ai/artifact/L5FgxYXqm1gKUCLEeuzyU3',
  blurb='What every run of a verified binary gets, and three things it can still do wrong.',
  one='If the trusted base is sound: no undefined behaviour on any input or thread schedule, and <code>main</code>\'s contract is met.',
  points=['No undefined behaviour, for every input and every thread schedule.',
          '<code>main</code>\'s contract is met. If <code>main</code> is total, the program terminates, provided no thread is starved and Linux answers its calls.',
          'Out of scope: running time, memory use and side channels.',
          'It may still abort when stack, heap or threads run out, and a program that overflows its stack satisfies any contract.'],
  q='What is in the trusted base?',
  a=['AnTT (its kernel, elaborator and caches), the front end, the definitions (MIR semantics, theorem statements, standard-library contracts), the machine model, the driver and the <code>rattle</code> executable, and the build system.',
     'The borrow checker and the proof generator are not on the list: their output is checked.'],
  src=['threat', 'guide']),
 dict(n=4, title='The trusted base and its holes', secs=72, film='https://claude.ai/artifact/6iLBSb25jQBGyn2fck8Ugv',
  blurb='What you have to believe, and why build hygiene is part of the proof.',
  one='The list of things you must trust is short enough to read, and the team documents where it has leaked.',
  points=['Trusted: the proof checker, whose kernel is new and has not been read line by line; the front end; the definitions; the machine model, build tools and compiler executable.',
          'A known hole: stale cache files have accepted false statements, so clean and rebuild after changing a library.',
          'A contract can say less than it appears to. The proof only covers what is written.',
          'An audit by AI agents found no wrong output from the proved back end when no foreign code was involved, and dozens of bugs in the front end, foreign-function handling and contracts.'],
  q='Where would you look first, the proofs or the contracts?',
  a=['The contracts. A machine checks the proofs; nothing checks that a contract says what you meant. The audit points the same way: its findings were in the front end, foreign-function handling and contracts, not in the proved back end.'],
  src=['threat']),
 dict(n=5, title='Assurance tiers', secs=58, film='https://claude.ai/artifact/AEhhgbpWoF3WzV2yJhNAKk',
  blurb='From no contract to <code>#[total]</code>: choosing how much each function promises.',
  one='Each function chooses how much it promises, from no contract at all up to <code>#[total]</code>.',
  points=['No contract: no undefined behaviour, and no IO except through arguments or a static. It may panic or never return.',
          '<code>requires { P }</code>: every verified caller proves P, and nothing checks it at run time. <code>ensures { Q }</code>: Q holds if the function returns.',
          '<code>#[never_panics]</code>: it does not panic. <code>#[total]</code>: it does not panic and terminates if no thread is starved, so total code does no IO.',
          '<code>#[unconfined]</code> allows exit and any IO, and Rust-dialect crates generally default to it. A crate-wide <code>#![total]</code> or <code>#![never_panics]</code> sets a default, and <code>#[partial]</code> opts one function out.',
          'Rust-dialect code is proved safe with no contracts or handwritten proofs. It can still panic, run forever or print the wrong answer.'],
  q='Which parts of your system deserve <code>#[total]</code>, and which are fine with just safe?',
  a=['One reasonable split: pure core logic such as parsers, codecs, state machines and arithmetic is where total pays off, because total code does no IO anyway. Code that talks to the outside world has to be unconfined, so aim there for memory safety and clear <code>ensures</code> clauses.'],
  src=['guide']),
 dict(n=6, title='Specs, models and invariants', secs=66, film='https://claude.ai/artifact/B6kMuPXajxqq1nnVHUYKrL',
  blurb='Where the meaning of a contract lives, and who should own it.',
  one='Contracts are written with definitions kept in <code>specs/</code>, and those definitions are what a reviewer ends up trusting.',
  points=['Crate layout: <code>src/</code> holds code and contracts, <code>specs/</code> the definitions contracts use, <code>proofs/</code> the proofs, and <code>lemmas/</code> proofs other crates can import. Specs and proofs are written in AnTT.',
          'For <code>&amp;mut</code>, <code>.old</code> is the value before the call and <code>.new</code> the value when the borrow ends. For <code>&amp;</code>, <code>.now</code> is the value pointed to.',
          'The <code>Model</code> trait says what contracts see a type as: one mathematical value computed from its fields.',
          'A <code>ghost</code> field exists only in proofs. Code that creates or changes the value proves the invariant, and code that holds the value may assume it.'],
  extra=FIG6, q='Who on your team would read the contracts and specs?',
  a=['Someone has to: they are the part no machine validates. Plan for a reviewer who can read AnTT, and note that the README lists contract legibility, for readers unfamiliar with AnTT, as an open question.'],
  src=['guide', 'readme']),
 dict(n=7, title='Where the proof work comes from', secs=60, film='https://claude.ai/artifact/CToW73R6so6h9RbeEdEgxP',
  blurb='Ordinary arithmetic and indexing each cost a proof.',
  one='Ordinary operators create proof obligations; the compiler takes memory and borrow reasoning and leaves you the rest.',
  points=['Arithmetic must not overflow, division and remainder need a nonzero divisor, indexing and slicing must be in bounds, and <code>as</code> casts must fit.',
          'The compiler handles memory and borrow reasoning. A default tactic is opt-in, set in <code>proofs/Lib.antt</code>, and tries every goal you have not proved yourself.',
          '<code>prove! { ... }</code> adds a named goal that later goals can use. It never runs and is not part of the contract.',
          'Loops need an invariant and a decreasing measure, kept in <code>proofs/Invariants.antt</code>. Raw pointers need a handwritten separation-logic proof.'],
  q='How much of your code is arithmetic and loops, and how much is pointers?',
  a=['Treat it as a rough cost estimate. Arithmetic, indexing and loops produce many small goals that automation can often close. Raw pointers mean separation-logic proofs by hand, which is where the effort concentrates.'],
  src=['guide']),
 dict(n=8, title='Foreign code, unsafe and axioms', secs=61, film='https://claude.ai/artifact/NcNtUWYsj4UsNSnBYsikQ1',
  blurb='Where verified code meets code that is only assumed correct.',
  one='The proof stops at every border with code Rattle cannot see. What crosses it is assumed.',
  points=['Calling a foreign function takes its contract as an axiom, and one false axiom voids every guarantee.',
          'The axioms a build relies on are written out by name, so they can be reviewed.',
          '<code>unsafe</code> marks where the borrow checker is not enough and a handwritten proof is owed. An <code>asm fn</code> is different: its machine code is verified against its contract.',
          'Proofs use no logical axioms by default. Excluded middle (<code>Prim.Axiom.lem</code>) and choice (<code>Prim.Axiom.ac</code>) are listed in the Bazel rule, and every dependent crate must list the same ones.',
          'A program that foreign code calls into needs <code>proved = False</code>.'],
  q='How many borders does your system have?',
  a=['Count every foreign call, every unsafe block and every axiom. Each is a place where review has to do the work a proof does elsewhere, so fewer and narrower borders mean less to trust.'],
  src=['guide', 'threat']),
 dict(n=9, title='Threads and async', secs=52, film='https://claude.ai/artifact/VMsVw58Lj2P8egajJfgE4g',
  blurb='What "any thread schedule" covers, and how deadlock freedom is earned.',
  one='The guarantee covers every thread schedule, and deadlock freedom can be proved with leveled locks.',
  points=['A plain <code>Mutex</code> needs no proofs but may deadlock.',
          '<code>Mutex&lt;T, Leveled&gt;</code> gives each lock a numeric level. You show that locks are taken from the highest level down and that every guard is released.',
          'Rattle proves deadlock freedom only if <code>main</code> is <code>#[total]</code>.',
          'Pinning is part of the language: futures are polled through <code>&amp;pin mut</code>. <code>async fn</code> and <code>async</code> blocks can carry contract clauses; <code>async</code> closures cannot yet.',
          'A program is a single process, and the library cannot start another.'],
  q='Where would deadlock freedom matter most in your system?',
  a=['Wherever a hang is worse than a crash: long-running services, control loops, anything that holds several locks at once. Those are the places where leveled locks and a total <code>main</code> earn their cost.'],
  src=['guide', 'readme']),
 dict(n=10, title='Build and the dev loop', secs=58, film='https://claude.ai/artifact/5Stef3Wc2C87fzs9hfxnNn',
  blurb='Bazel, the bootstrap cost, quick loops and what is missing.',
  one='Bazel drives everything: a normal build verifies the whole crate, and the faster loops trade away guarantees.',
  points=['Getting started needs x86-64 Linux with AVX2, 16 GiB of memory and Bazel. A first build of the logic and standard library takes about 5 minutes on 12 cores.',
          'A full bootstrap from source takes 4 to 6 hours on 12 cores with 32 GiB of memory.',
          'A normal build verifies the whole crate and fails unless every proof checks, apart from modules the Bazel file lists as unproved.',
          '<code>bazel run //PACKAGE:NAME.dev</code> rechecks only what changed. <code>rattle build --unproved</code> skips proofs and carries no guarantees.',
          'Missing today: a package manager, procedural macros, build scripts and debug line information.'],
  q='Could your team work inside that loop today?',
  a=['Check three things: Linux x86-64 build machines with enough memory; a codebase that needs no macros, build scripts or external packages; and a tolerance for debugging without line information.'],
  src=['build', 'guide']),
 dict(n=11, title='Agents and review', secs=54, film='https://claude.ai/artifact/8ARnLnc6aWhtt88mSz8CQX',
  blurb='Who reviews what when a model writes the code and the proofs.',
  one='If models write the code and the proofs, people are left reviewing the contracts.',
  points=['The README\'s premise: LLMs will write most code, so formal verification is needed to make it correct and secure, and smarter models can help mechanise the proofs.',
          'The repository ships two skills in the Agent Skills format, to copy into a tool\'s skills folder.',
          'A proof shows that code meets its contract. If the contract says too little, the proof still passes.',
          'The README lists contract legibility, for readers unfamiliar with AnTT, as an open question.'],
  q='When an agent writes the proof, who reviews the contract?',
  a=['A person who owns the requirement. One workable rule: treat any change to a contract or spec as a design change that needs human review, and let agents iterate freely on the code and proofs underneath it.'],
  src=['readme', 'threat']),
 dict(n=12, title='Is Rattle a fit?', secs=58, film='https://claude.ai/artifact/APgfSp3Gc1smDBih8RmjCh',
  blurb='Research status, platform limits, and what is worth learning anyway.',
  one='Not for production, narrow for now, and a rich place to learn ideas that will outlast the tool.',
  points=['Research preview: not maintained, not security audited, not accepting contributions, not for production.',
          'Narrow: x86-64 Linux only, a single process, no package manager.',
          'Good for study: small, self-contained components. The team\'s own examples are a zlib implementation and a ray tracer, with benchmark figures the README calls preliminary.',
          'Ideas worth keeping: contracts as the interface, a documented trusted base, and proofs that reach the executable\'s bytes.'],
  q='What is the smallest thing you could prove this month?',
  a=['Pick one pure function you trust least: a parser, a checksum, a bounds calculation. Write its contract first, then see how far the compiler and a default tactic take you. Most of the lesson is in writing the contract.'],
  src=['readme', 'guide']),
]

def mmss(s): return '%d:%02d' % (s // 60, s % 60)
def spoken(s): return '%d s' % s if s < 60 else ('%d min' % (s // 60) if s % 60 == 0 else '%d min %d s' % (s // 60, s % 60))
def slug(e): return '%02d-%s' % (e['n'], re.sub(r'[^a-z0-9]+', '-', e['title'].lower()).strip('-'))
# YouTube video ids by episode number, from src/youtube.json: {"1": "VIDEO_ID", ...}
YT_FILE = os.path.join(ROOT, 'src', 'youtube.json')
YT = {int(k): v for k, v in json.load(open(YT_FILE, encoding='utf-8')).items()} if os.path.exists(YT_FILE) else {}
def has_file(n): return os.path.exists(os.path.join(OUT, 'media', 'ep%02d.mp4' % n))
def has_video(n): return n in YT or has_file(n)
def soon(n):
    """Holds the player's place on an episode still waiting for its video, once other episodes have theirs."""
    if not YT: return ''
    return '<div class="player soon"><p>The video for episode %d is coming soon<small>The full narration is below, so you can read the episode now.</small></p></div>\n\n' % n

total = sum(e['secs'] for e in EPS)
mins = round(total / 60)
# Videos are optional. Without them an episode is a short read, and the site words itself that way.
ALL_VIDEO = all(has_video(e['n']) for e in EPS)
def words(e): return sum(len(re.sub(r'<[^>]+>', '', t).split()) for t in e['points']) + sum(len(t.split()) for t in scripts[e['n'] - 1])
def read_min(e): return max(1, -(-words(e) // 220))             # rounded up, at 220 words a minute
READ_TOTAL = round(sum(words(e) for e in EPS) / 220)
def length(e): return mmss(e['secs']) if has_video(e['n']) else '%d min' % read_min(e)
def stage_time(t, ns): return ('Watch ' + t[0] if ALL_VIDEO else 'Read %d min' % round(sum(words(EPS[n - 1]) for n in ns) / 220)) + ', ' + t[2]
stage_of = {n: (k, name) for k, name, _, _, ns in STAGES for n in ns}
DESC = ('An unofficial crash course on Rattle, Anthropic\'s research-preview language that proves code correct down to the '
        'executable. Twelve short episodes for solution architects, with a learning path, deeper notes and exercises.')

CSS = r'''
:root{--paper:#e6d8b8;--surface:#f5ecd6;--ink:#261b10;--soft:#6b5a43;--line:#c9b68f;--act:#9d3a10;--proved:#4a2c14;--trusted:#7d5103;--tested:#2f5279;--wash:#dac9a2;
  --display:'Bricolage Grotesque',system-ui,sans-serif;--text:'STIX Two Text',Georgia,'Times New Roman',serif;--code:'JetBrains Mono',ui-monospace,Menlo,monospace;
  --diamond:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 14 14'%3E%3Cpath d='M7 0l7 7-7 7-7-7z'/%3E%3C/svg%3E")}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){color-scheme:dark;--paper:#18120c;--surface:#231a11;--ink:#f0e5c9;--soft:#b6a383;--line:#3d3022;--act:#e8834a;--proved:#ead9ab;--trusted:#e3b458;--tested:#96b6e0;--wash:#2b2014}}
:root[data-theme=dark]{color-scheme:dark;--paper:#18120c;--surface:#231a11;--ink:#f0e5c9;--soft:#b6a383;--line:#3d3022;--act:#e8834a;--proved:#ead9ab;--trusted:#e3b458;--tested:#96b6e0;--wash:#2b2014}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:84px;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font:400 18px/1.62 var(--text)}
a{color:var(--act);text-underline-offset:.16em;text-decoration-thickness:.07em}
a:hover{text-decoration-thickness:.14em}
:focus-visible{outline:3px solid var(--tested);outline-offset:3px;border-radius:3px}
h1,h2,h3{font-family:var(--display);font-weight:800;letter-spacing:-.022em;line-height:1.08;margin:0;text-wrap:balance}
code{font:400 .86em/1.4 var(--code);overflow-wrap:anywhere}
.one code,h1 code,h2 code{white-space:nowrap}
.wrap{max-width:1120px;margin:0 auto;padding:0 24px}
.skip{position:absolute;left:-999px}.skip:focus{left:12px;top:12px;z-index:9;background:var(--surface);padding:8px 12px}
.view{display:none}.view.on{display:block}

/* top bar */
.bar{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--paper) 88%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.bar .wrap{display:flex;align-items:center;gap:8px 22px;min-height:60px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:10px;font:800 19px/1 var(--display);letter-spacing:-.02em;color:var(--ink);text-decoration:none}
.brand svg{width:28px;height:28px;flex:none}
.bar nav{display:flex;gap:18px;font:500 15.5px/1 var(--display)}
.bar nav a{color:var(--soft);text-decoration:none;padding:6px 0}
.bar nav a:hover,.bar nav a[aria-current]{color:var(--ink);box-shadow:0 2px 0 var(--act)}
.prog{margin-left:auto;display:flex;align-items:center;gap:10px;font:500 14px/1 var(--display);color:var(--soft)}
.meter{--p:0%;width:118px;height:11px;background:linear-gradient(90deg,var(--act) var(--p),var(--line) var(--p));-webkit-mask:repeating-linear-gradient(90deg,#000 0 8px,transparent 8px 10px);mask:repeating-linear-gradient(90deg,#000 0 8px,transparent 8px 10px)}
.bar button{font:500 14px/1 var(--display);color:var(--ink);background:none;border:1px solid var(--line);border-radius:999px;padding:7px 12px;cursor:pointer}
@media (max-width:820px){#done,.meter{display:none}}
@media (max-width:560px){html{scroll-padding-top:108px}.prog{display:none}.bar .wrap{padding-top:8px;padding-bottom:6px}.bar nav{order:3;width:100%}.bar button{margin-left:auto}}

/* home */
.hero{padding:clamp(40px,7vw,88px) 0 0}
.hero h1{font-size:clamp(44px,8.4vw,104px);line-height:.94;letter-spacing:-.045em;max-width:11ch}
.lede{font-size:clamp(19px,2.1vw,23px);line-height:1.5;max-width:60ch;margin:26px 0 0;color:var(--soft)}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin:30px 0 0}
.btn{display:inline-block;font:600 16.5px/1 var(--display);padding:15px 22px;border-radius:999px;text-decoration:none;background:var(--act);color:var(--surface);border:2px solid var(--act)}
.btn.ghost{background:none;color:var(--ink);border-color:var(--line)}
.btn:hover{filter:brightness(1.08)}
.chain{margin:clamp(40px,6vw,72px) 0 0}
.chain ol{list-style:none;margin:0;padding:0;display:flex;align-items:stretch}
.st{flex:0 1 190px;border:2px solid var(--ink);border-radius:6px;padding:14px 16px;background:var(--surface);display:flex;flex-direction:column;gap:4px}
.st b{font:800 21px/1.1 var(--display);letter-spacing:-.02em}
.st span,.lk span{font:italic 400 15px/1.3 var(--text);color:var(--soft)}
.lk{flex:1 1 90px;display:flex;flex-direction:column;justify-content:center;gap:8px;text-align:center;padding:0 2px}
.lk i{display:block;height:0;border-top:3px dashed var(--trusted)}
.lk.proved i{height:14px;border:0;background:var(--proved);-webkit-mask:var(--diamond) 0 50%/14px 14px repeat-x;mask:var(--diamond) 0 50%/14px 14px repeat-x}
.lk.tested i{border-top:4px dotted var(--tested)}
.lk.trusted span{color:var(--trusted)}.lk.proved span{color:var(--proved);font-weight:600}.lk.tested span{color:var(--tested)}
.chain figcaption{margin-top:14px;font-size:16.5px;color:var(--soft)}
@media (max-width:820px){.chain ol{flex-direction:column}.st{flex:none}.lk{flex:none;flex-direction:row;align-items:center;justify-content:flex-start;gap:14px;padding:0 0 0 28px;height:54px;text-align:left}
  .lk i{height:100%;border-top:0;border-left:3px dashed var(--trusted)}.lk.proved i{width:14px;height:100%;border:0;-webkit-mask-repeat:repeat-y;mask-repeat:repeat-y}.lk.tested i{border-top:0;border-left:4px dotted var(--tested)}}
.notice{margin:36px 0 0;padding:14px 18px;border-left:4px solid var(--trusted);background:var(--surface);max-width:70ch;font-size:16.5px}
.path{padding:clamp(56px,8vw,104px) 0 0}
.path h2,.sec h2,.lab-h{font-size:clamp(28px,3.6vw,40px)}
.path>p{max-width:62ch;color:var(--soft);margin:12px 0 0}
.ways{display:grid;grid-template-columns:repeat(3,1fr);gap:0 32px;margin:30px 0 0}
.ways div{border-top:2px solid var(--ink);padding:14px 0 0}
.ways b{display:block;font:800 22px/1.1 var(--display)} .ways i{font-size:16px;color:var(--soft)} .ways p{margin:8px 0 0;font-size:16.5px}
@media (max-width:720px){.ways{grid-template-columns:1fr;gap:22px}}
.rail{list-style:none;margin:44px 0 0;padding:0}
.stage{display:grid;grid-template-columns:minmax(200px,300px) 1fr;gap:0 48px;padding:0 0 8px}
.stage-h{padding:6px 0 28px}
.stage-h h3{font-size:26px}
.stage-h p{margin:8px 0 0;font-size:16.5px;color:var(--soft)} .stage-h .time{font-style:italic;font-size:15px}
.stops{list-style:none;margin:0;padding:0 0 20px;border-left:3px solid var(--line)}
.stop a{position:relative;display:grid;grid-template-columns:34px 1fr auto;gap:6px 14px;align-items:baseline;padding:14px 8px 14px 30px;color:inherit;text-decoration:none;border-bottom:1px solid var(--line)}
.stop:first-child a{border-top:1px solid var(--line)}
.stop a:hover{background:var(--surface)}
.node{position:absolute;left:-11px;top:21px;width:19px;height:19px;border-radius:2px;transform:rotate(45deg);background:var(--paper);border:3px solid var(--soft)}
.stop.done .node{background:var(--proved);border-color:var(--proved);box-shadow:inset 0 0 0 3px var(--paper)}
.no{font:800 20px/1 var(--display);color:var(--soft)}
.tt strong{display:block;font:800 21px/1.2 var(--display);letter-spacing:-.015em}
.tt span{display:block;font-size:16.5px;color:var(--soft);margin-top:2px}
.len{font:500 15px/1 var(--display);color:var(--soft);font-variant-numeric:tabular-nums}
.stop.done .len::after{content:" \2713";color:var(--proved)}
@media (max-width:820px){.stage{grid-template-columns:1fr}.stage-h{padding-bottom:16px}.stops{margin-left:11px}}

/* episode and lab pages */
.ep-head{padding:clamp(28px,4vw,52px) 0 0;max-width:860px}
.back{font:500 15.5px/1 var(--display);text-decoration:none}
.back::before{content:"\2190\00a0"}
.where{margin:22px 0 8px;font:500 15.5px/1.3 var(--display);color:var(--soft)}
.ep-head h1{font-size:clamp(38px,6.2vw,72px);line-height:.98;letter-spacing:-.04em}
.one{font-size:clamp(20px,2.3vw,25px);line-height:1.42;margin:18px 0 0;max-width:36em}
.ep-grid{display:grid;grid-template-columns:minmax(0,1fr) 220px;gap:56px;margin:32px 0 0;align-items:start}
.ep-main{min-width:0;max-width:760px}
.ep-side{position:sticky;top:84px;font:500 15.5px/1.3 var(--display)}
.ep-side p{margin:0 0 8px;color:var(--soft)} .ep-side ul{list-style:none;margin:0 0 28px;padding:0;border-left:2px solid var(--line)}
.ep-side ul a{display:block;padding:6px 0 6px 14px;color:var(--ink);text-decoration:none;margin-left:-2px;border-left:2px solid transparent}
.ep-side ul a:hover{border-left-color:var(--act)}
.dots{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(6,1fr);gap:6px}
.dots a{display:grid;place-items:center;aspect-ratio:1;border:2px solid var(--line);border-radius:50%;color:var(--soft);text-decoration:none;font-size:14px}
.dots a.done{background:var(--wash);border-color:var(--proved);color:var(--proved)}
.dots a[aria-current]{border-color:var(--ink);color:var(--ink);font-weight:800}
@media (max-width:980px){.ep-grid{grid-template-columns:1fr}.ep-side{display:none}}
.player{background:#000;border-radius:8px;overflow:hidden}
.player video,.player iframe{display:block;width:100%;height:auto;aspect-ratio:16/9;border:0}
.yt a{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;aspect-ratio:16/9;padding:20px;text-align:center;background:#18120c;color:#f0e5c9;text-decoration:none;font:700 22px/1.25 var(--display)}
.yt a::before{content:"";border:solid transparent;border-width:22px 0 22px 36px;border-left-color:#e8834a}
.soon p{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;aspect-ratio:16/9;margin:0;max-width:none;padding:20px;text-align:center;background:#18120c;color:#f0e5c9;font:700 22px/1.25 var(--display)}
.soon small{font:400 14px/1.4 var(--display);color:#b6a383}
.soon p,.yt a{border-radius:8px;box-shadow:inset 0 0 0 1px #4d3d2b}
.yt a:hover::before{border-left-color:#f0e5c9} .yt small{font:400 14px/1.4 var(--display);color:#b6a383}
.film{width:100%}.film.live{height:min(72vh,calc((100vw - 48px)*.5625 + 110px));min-height:340px}
.under{display:flex;justify-content:flex-end;margin-top:40px}
.mark{font:600 15px/1 var(--display);padding:11px 16px;border-radius:999px;border:2px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
.mark[aria-pressed=true]{border-color:var(--proved);color:var(--proved);background:var(--wash)}
.mark[aria-pressed=true]::before{content:"\2713\00a0"}
.sec{margin-top:52px}
.sec h2{margin-bottom:14px}
.sec>p.for{margin:-8px 0 14px;font-style:italic;color:var(--soft)}
.sec ul,.sec ol{margin:0;padding-left:22px;display:flex;flex-direction:column;gap:10px}
.sec li::marker{color:var(--soft)}
figure{margin:0}
pre{margin:0;padding:18px 20px;background:var(--surface);border:1px solid var(--line);border-radius:8px;overflow-x:auto;font:400 15px/1.6 var(--code)}
pre code{font-size:1em} pre .k{color:var(--tested)} pre .p{color:var(--act);font-weight:600}
figcaption{font-size:15.5px;color:var(--soft);margin-top:8px}
.try{background:var(--wash);border-radius:12px;padding:26px 28px}
.try h3{font-size:19px;margin:22px 0 6px} .try h3:first-of-type{margin-top:6px}
.try .note{font-size:16px;color:var(--soft);margin:0}
.task{display:grid;grid-template-columns:26px 1fr;gap:12px;align-items:start;padding:9px 0;cursor:pointer}
.task input{width:22px;height:22px;margin:3px 0 0;accent-color:var(--act)}
.task input:checked+span{color:var(--soft);text-decoration:line-through;text-decoration-color:var(--line)}
.sketch{margin:6px 0 6px 38px}
.script p{margin:0 0 12px}
.check{border:2px solid var(--ink);border-radius:12px;padding:26px 28px}
.check h2{font-size:clamp(24px,3vw,32px)}
.check summary{cursor:pointer;font:600 17px/1.3 var(--display);color:var(--act)}
.check details p{margin:12px 0 0}
.src li{font-size:17px}
.pager{display:flex;justify-content:space-between;gap:16px;margin:56px 0 0;padding:22px 0 0;border-top:2px solid var(--ink);font:600 17px/1.3 var(--display)}
.pager a{text-decoration:none;max-width:48%} .pager small{display:block;font-weight:500;color:var(--soft);font-size:14.5px}
.pager .nx{text-align:right;margin-left:auto}

/* playground */
.pg{margin-top:36px}
.pg-bar{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center}
.pg-bar label{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font:500 15.5px/1 var(--display);color:var(--soft)}
.pg-bar select{appearance:none;font:600 15.5px/1.2 var(--display);color:var(--ink);background:var(--surface) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 12 8'%3E%3Cpath d='M1 1l5 5 5-5' fill='none' stroke='%23b8743a' stroke-width='2'/%3E%3C/svg%3E") no-repeat right 14px center/12px 8px;border:1px solid var(--line);border-radius:8px;padding:11px 40px 11px 14px;width:300px;max-width:100%;cursor:pointer}
.pg-bar select:hover{border-color:var(--act)}
/* The open list, in browsers that let a page style it; others show their own list. */
@supports (appearance:base-select){
.pg-bar select,.pg-bar select::picker(select){appearance:base-select}
.pg-bar select{display:inline-flex;align-items:center;justify-content:space-between;gap:14px;background-image:none;padding-right:14px}
.pg-bar select:open{border-color:var(--act)}
.pg-bar select::picker-icon{content:"";flex:none;width:7px;height:7px;margin:-4px 3px 0 0;border:solid var(--act);border-width:0 2px 2px 0;transform:rotate(45deg)}
.pg-bar select:open::picker-icon{margin-top:4px;transform:rotate(225deg)}
.pg-bar select::picker(select){margin-block:6px;min-width:anchor-size(width);max-height:min(354px,50vh);position-try-order:normal;overflow:auto;padding:6px;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:8px;box-shadow:0 14px 34px rgba(24,18,12,.32);scrollbar-width:thin;scrollbar-color:var(--line) transparent}
.pg-bar option{display:flex;align-items:center;gap:12px;min-height:36px;padding:6px 14px 6px 12px;border-radius:5px;font:500 15.5px/1.3 var(--display);cursor:pointer}
.pg-bar option[hidden]{display:none}
.pg-bar option:hover,.pg-bar option:focus-visible{background:color-mix(in srgb,var(--act) 20%,var(--surface));outline:0}
.pg-bar option:checked{color:var(--act);font-weight:700}
.pg-bar option::checkmark{content:"";flex:none;visibility:visible;width:8px;height:8px;border:2px solid var(--line);transform:rotate(45deg)}
.pg-bar option:hover::checkmark,.pg-bar option:focus-visible::checkmark{border-color:var(--act)}
.pg-bar option:checked::checkmark{background:var(--act);border-color:var(--act)}
}
.pg-bar .btn{cursor:pointer;padding:12px 24px} .pg-bar .btn[disabled]{opacity:.55;cursor:default}
.pg-bar .mark{padding:11px 18px} .pg-bar kbd{font:400 13.5px/1 var(--code);color:var(--soft)}
.pg-keys{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0 8px}
.pg-keys button{font:400 17px/1 var(--code);min-width:38px;height:38px;padding:0 8px;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:6px;cursor:pointer}
.pg-keys button:hover{border-color:var(--act)}
.pg-panes{display:grid;grid-template-columns:minmax(0,11fr) minmax(0,9fr);gap:16px;align-items:stretch}
.pg-panes textarea{display:block;width:100%;min-height:440px;resize:vertical;padding:16px 18px;font:400 15px/1.6 var(--code);color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:8px;white-space:pre;overflow:auto;tab-size:2}
.pg-out{display:flex;flex-direction:column;min-width:0;background:var(--surface);border:1px solid var(--line);border-radius:8px}
.pg-out p{margin:0;padding:14px 18px;border-bottom:1px solid var(--line);font:600 16.5px/1.35 var(--display)}
.pg-out p::before{content:"";display:inline-block;width:11px;height:11px;margin-right:10px;transform:rotate(45deg);border:2px solid var(--soft)}
.pg-out p[data-state=ok]{color:var(--proved)} .pg-out p[data-state=ok]::before{background:var(--proved);border-color:var(--proved)}
.pg-out p[data-state=open]{color:var(--trusted)} .pg-out p[data-state=open]::before{border-color:var(--trusted)}
.pg-out p[data-state=bad]{color:var(--act)} .pg-out p[data-state=bad]::before{border-color:var(--act);border-radius:50%}
.pg-out p[data-state=busy]::before{border-style:dashed}
.pg-out pre{flex:1;border:0;border-radius:0 0 8px 8px;background:none;white-space:pre-wrap;overflow-wrap:anywhere;font-size:14.5px}
.pg-at{font:600 1em/1.6 var(--code);color:var(--act);background:none;border:0;padding:0;text-decoration:underline;text-underline-offset:.16em;cursor:pointer}
@media (max-width:900px){.pg-panes{grid-template-columns:1fr}.pg-panes textarea{min-height:360px}}
@media (max-width:560px){.pg-bar kbd{display:none}}
.foot{margin-top:96px;border-top:1px solid var(--line);padding:28px 0 48px;font-size:16px;color:var(--soft)}
.foot p{margin:0 0 6px;max-width:74ch}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*::before,*::after{animation:none!important;transition:none!important}}
@media print{.bar,.ep-side,.under,.pager,.cta,.film,.player{display:none}.view{display:block;break-before:page}body{background:#fff;font-size:11pt}}
'''

MARK = '<svg viewBox="0 0 32 32" aria-hidden="true"><path d="M16 1.5 30.5 16 16 30.5 1.5 16Z" fill="var(--act)"/><path d="M12.5 10v12M12.5 16h9" stroke="var(--surface)" stroke-width="3.2" stroke-linecap="round" fill="none"/></svg>'
FAVICON = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><path d="M16 1.5 30.5 16 16 30.5 1.5 16Z" fill="#9d3a10"/><path d="M12.5 10v12M12.5 16h9" stroke="#f5ecd6" stroke-width="3.2" stroke-linecap="round" fill="none"/></svg>\n'

def plain(s): return html.unescape(re.sub(r'<[^>]+>', '', s))
def attr(s): return html.escape(plain(s), quote=True)

def head(title, desc, path='', jsonld=None, single=False, extra=''):
    """The <head> of a page. path is the page's address under the site ('' for the home page)."""
    url = SITE_URL + path
    h = ['<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n',
         '<title>%s</title>\n<meta name="description" content="%s">\n' % (attr(title), attr(desc)),
         '<meta name="author" content="%s">\n<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">\n' % AUTHOR['name'],
         '<link rel="canonical" href="%s">\n' % url,
         '<meta property="og:type" content="%s">\n<meta property="og:site_name" content="Rustic Rattle">\n' % ('article' if path else 'website'),
         '<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n<meta property="og:url" content="%s">\n' % (attr(title), attr(desc), url),
         '<meta property="og:image" content="%sassets/og.png">\n<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n' % SITE_URL,
         '<meta name="twitter:card" content="summary_large_image">\n',
         '<meta name="theme-color" content="#e6d8b8" media="(prefers-color-scheme: light)">\n<meta name="theme-color" content="#18120c" media="(prefers-color-scheme: dark)">\n',
         '<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">\n',
         # machine-readable twins of the course, for agents
         '<link rel="alternate" type="text/markdown" title="The whole course as Markdown" href="%sllms-full.txt">\n' % SITE_URL,
         '<link rel="alternate" type="application/json" title="Course outline" href="%scourse.json">\n' % SITE_URL,
         extra,
         "<script>try{var t=localStorage.getItem('rr-theme');if(t)document.documentElement.dataset.theme=t}catch(e){}</script>\n",
         '<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n',
         '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800&family=JetBrains+Mono:wght@400;600&family=STIX+Two+Text:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">\n']
    if single:
        h.append('<meta name="claude:search" content="A short video course on Rattle, Anthropic\'s research-preview programming language that proves code correct down to the executable. It lays out a learning path of twelve episodes for solution architects, with deeper notes, on-paper and hands-on exercises and a lab setup page; each episode has a narrated, captioned video, key points, a transcript, a checkpoint question with a model answer, and source links. An unofficial study guide, also describable as a learning site, tutorial series or explainer course on formal verification.">\n')
        h.append('<style>%s</style>\n<noscript><style>.view{display:block}</style></noscript>\n' % CSS)
    else:
        h.append('<link rel="stylesheet" href="assets/site.css">\n')
    if jsonld:
        h.append('<script type="application/ld+json">%s</script>\n' % json.dumps({'@context': 'https://schema.org', '@graph': jsonld}, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    h.append('</head>\n')
    return ''.join(h)

# ---- home ----
home = ['''<section class="view on" id="home" data-title="Rustic Rattle: a crash course on Rattle">
<div class="wrap">
<div class="hero">
  <h1>Proofs in the build, in twelve short lessons.</h1>
  <p class="lede">Rustic Rattle is an unofficial crash course on Rattle, Anthropic's research language where a function carries a contract and the compiler will not produce a binary until the proof checks. Twelve short episodes for solution architects: what that buys you, what it assumes, and where it could fit.</p>
  <p class="cta"><a class="btn" id="go" href="#episode-1">Start with episode 1</a><a class="btn ghost" href="#path">See the learning path</a></p>
  <figure class="chain">
    <ol>
      <li class="st"><b>Source</b><span>.rt files</span></li>
      <li class="lk trusted"><i></i><span>front end, trusted</span></li>
      <li class="st"><b>MIR</b><span>contracts become goals, checked by AnTT</span></li>
      <li class="lk proved"><i></i><span>back end, proved</span></li>
      <li class="st"><b>x86 bytes</b><span>the Linux executable</span></li>
      <li class="lk tested"><i></i><span>machine model, tested</span></li>
      <li class="st"><b>Hardware</b><span>processor and kernel</span></li>
    </ol>
    <figcaption>A proved middle between two assumed ends. Every episode comes back to this chain.</figcaption>
  </figure>
  <p class="notice">Rattle is a research preview: not maintained, not security audited, not for production. This course was built from the public repository in December 2026. Anthropic did not produce or endorse it.</p>
</div>

<div class="path" id="path">
  <h2>The learning path</h2>
  <p>Twelve episodes in four stages. Every episode page has %s, deeper notes and exercises. Pick how far you go; the order stays the same, and the times are estimates.</p>
  <div class="ways">
    %s
    <div><b>Study</b><i>about 2 hours</i><p>Add the deeper notes and the on-paper exercises. No install needed: a notebook and your own codebase are enough.</p></div>
    <div><b>Build</b><i>a weekend</i><p>Add the lab exercises. You need an x86-64 Linux machine, so <a href="#lab">set up the lab</a> first.</p></div>
  </div>
  <ol class="rail">
''' % ('the video, key points' if ALL_VIDEO else 'the episode in brief, key points',
       '<div><b>Watch</b><i>about %d minutes</i><p>The twelve videos in order. Enough to hold a conversation about what Rattle proves and what it assumes.</p></div>' % mins if ALL_VIDEO else
       '<div><b>Read</b><i>about %d minutes</i><p>The twelve episodes in order, each in brief with its key points. Enough to hold a conversation about what Rattle proves and what it assumes.</p></div>' % READ_TOTAL)]
for k, name, can, time, ns in STAGES:
    home.append('    <li class="stage"><div class="stage-h"><h3>%s</h3><p>%s</p><p class="time">%s</p></div>\n      <ol class="stops">\n' % (name, can, stage_time(time, ns)))
    for n in ns:
        e = EPS[n - 1]
        home.append('        <li class="stop" data-ep="%d"><a href="#episode-%d"><span class="node" aria-hidden="true"></span><span class="no">%d</span>'
                    '<span class="tt"><strong>%s</strong><span>%s</span></span><span class="len">%s</span></a></li>\n' % (n, n, n, e['title'], e['blurb'], length(e)))
    home.append('      </ol></li>\n')
home.append('  </ol>\n</div>\n</div>\n</section>\n\n')

# ---- episodes ----
def tasks(n, kind, items):
    out = []
    for i, it in enumerate(items):
        text, fig = it if isinstance(it, tuple) else (it, '')
        out.append('  <label class="task"><input type="checkbox" data-task="e%d-%s%d"><span>%s</span></label>%s\n' % (n, kind, i + 1, text, fig))
    return ''.join(out)

DOTS = ''.join('<li><a href="#episode-%d" data-ep="%d" title="Episode %d: %s">%d</a></li>' % (e['n'], e['n'], e['n'], html.escape(e['title']), e['n']) for e in EPS)
pages = []
for e in EPS:
    n = e['n']; k, sname = stage_of[n]; x = EXTRA[n]; pid = 'e%d' % n
    p = ['<article class="view" id="episode-%d" data-title="Episode %d: %s | Rustic Rattle">\n<div class="wrap">\n' % (n, n, html.escape(e['title']))]
    p.append('<header class="ep-head"><a class="back" href="#path">All episodes</a>\n  <p class="where">Episode %d of 12, in %s. %s.</p>\n  <h1>%s</h1>\n  <p class="one">%s</p></header>\n'
             % (n, sname, spoken(e['secs']) + ', narrated with captions' if has_video(n) else 'A %d minute read' % read_min(e), e['title'], e['one']))
    p.append('<div class="ep-grid">\n<div class="ep-main">\n')
    tx = '<section class="sec script" id="%s-transcript"><h2>%s</h2>\n%s</section>\n\n' % (pid, 'Transcript' if has_video(n) else 'The episode in brief', ''.join('  <p>%s</p>\n' % html.escape(t, quote=False) for t in scripts[n - 1]))
    if has_video(n):
        p.append('<div class="player yt" data-yt="%s"><a href="https://www.youtube.com/watch?v=%s">Play episode %d: %s<small>%s. The player loads from YouTube when you press play.</small></a></div>\n\n' % (YT[n], YT[n], n, e['title'], spoken(e['secs'])) if n in YT else
                 '<div class="player"><video controls preload="metadata" playsinline src="media/ep%02d.mp4"></video></div>\n\n' % n)
    else:
        p.append('@@FILM%d@@' % n + tx)   # no video file: the narration leads the page as text
    p.append('<section class="sec" id="%s-points"><h2>Key points</h2><ul>\n%s</ul></section>\n\n' % (pid, ''.join('  <li>%s</li>\n' % t for t in e['points'])))
    if e.get('extra'): p.append(e['extra'] + '\n\n')
    p.append('<section class="sec" id="%s-deeper"><h2>Go deeper</h2><p class="for">For detail seekers: the specifics behind the episode, from the repository\'s own documents.</p><ul>\n%s</ul></section>\n\n'
             % (pid, ''.join('  <li>%s</li>\n' % d for d in x['deep'])))
    p.append('<section class="sec try" id="%s-try"><h2>Try it</h2>\n  <p class="note">Tick what you finish. The marks stay in this browser.</p>\n  <h3>On paper, no install</h3>\n%s%s  <h3>In the lab, with the toolchain</h3>\n%s'
             '  <p class="note">New to the lab? <a href="#lab">Set it up here</a>.</p>\n</section>\n\n'
             % (pid, tasks(n, 'p', x['paper']), ('  <h3>In your browser, with the playground</h3>\n' + tasks(n, 'b', PLAY_TASKS[n])
                + '  <p class="note">The <a href="play/">playground</a> checks proofs written in AnTT, the language of Rattle\'s contracts. It does not run Rattle code.</p>\n') if n in PLAY_TASKS else '',
                tasks(n, 'l', x['lab'])))
    if has_video(n): p.append(tx)
    p.append('<section class="sec check" id="%s-checkpoint"><h2>%s</h2>\n  <details><summary>Show a model answer</summary>\n%s  </details></section>\n\n' % (pid, e['q'], ''.join('    <p>%s</p>\n' % a for a in e['a'])))
    p.append('<section class="sec src" id="%s-sources"><h2>Sources</h2><ul>\n%s</ul></section>\n\n' % (pid, ''.join('  <li><a href="%s">%s</a></li>\n' % SRC[s] for s in e['src']) + '  <li><a href="%sepisodes/%s.md">This episode as Markdown</a></li>\n' % (SITE_URL, slug(e))))
    prev = '<a class="pv" href="#episode-%d"><small>Previous</small>%s</a>' % (n - 1, EPS[n - 2]['title']) if n > 1 else ''
    nxt = ('<a class="nx" href="#episode-%d"><small>Next</small>%s</a>' % (n + 1, EPS[n]['title'])) if n < 12 else '<a class="nx" href="#path"><small>That is the course</small>Back to the learning path</a>'
    p.append('<div class="under"><button class="mark" type="button" data-mark="%d" aria-pressed="false">Mark as done</button></div>\n' % n)
    p.append('<nav class="pager" aria-label="Episodes">%s%s</nav>\n</div>\n' % (prev, nxt))
    p.append('<aside class="ep-side" aria-label="On this page"><p>On this page</p><ul>'
             + ''.join('<li><a href="#%s-%s">%s</a></li>' % (pid, a, b) for a, b in ((('points', 'Key points'), ('deeper', 'Go deeper'), ('try', 'Try it'), ('transcript', 'Transcript'), ('checkpoint', 'Checkpoint'), ('sources', 'Sources')) if has_video(n) else
                                                                                    (('transcript', 'In brief'), ('points', 'Key points'), ('deeper', 'Go deeper'), ('try', 'Try it'), ('checkpoint', 'Checkpoint'), ('sources', 'Sources'))))
             + '</ul><p>Episodes</p><ol class="dots">' + DOTS + '</ol></aside>\n</div>\n</div>\n</article>\n\n')
    pages.append(''.join(p))

lab = ('<article class="view" id="lab" data-title="Set up the lab | Rustic Rattle">\n<div class="wrap">\n'
       '<header class="ep-head"><a class="back" href="#path">All episodes</a>\n  <p class="where">For the lab exercises. From the compiler README and guide, December 2026.</p>\n  <h1>Set up the lab</h1></header>\n'
       '<div class="ep-main">\n' + LAB_BODY.replace('<div class="sec">', '<section class="sec">').replace('<div class="sec src">', '<section class="sec src">').replace('</ul></div>', '</ul></section>').replace('</ol></div>', '</ol></section>').replace('</p></div>', '</p></section>')
       + '\n</div>\n</div>\n</article>\n\n')

SCRIPT = r'''const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
// Progress is a per-browser convenience; the page works without storage.
const load = k => { try { return JSON.parse(localStorage.getItem(k) || '{}') || {}; } catch (e) { return {}; } };
const save = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
const watched = load('rattle-course-watched'), done = load('rattle-course-done');
const boxes = $$('[data-task]');
function paint() {
  $$('[data-mark]').forEach(b => { const on = !!watched[b.dataset.mark]; b.setAttribute('aria-pressed', on); b.textContent = on ? 'Done' : 'Mark as done'; });
  $$('[data-ep]').forEach(el => el.classList.toggle('done', !!watched[el.dataset.ep]));
  boxes.forEach(b => { b.checked = !!done[b.dataset.task]; });
  const w = Object.values(watched).filter(Boolean).length;
  $('#count').textContent = w + ' of 12 done';
  $('#done').textContent = boxes.filter(b => b.checked).length + ' of ' + boxes.length + ' exercises';
  $('#meter').style.setProperty('--p', (w / 12 * 100) + '%');
  let next = 1; while (next <= 12 && watched[next]) next++;
  const go = $('#go');   // only the home page has it
  if (!go) return;
  if (w && next <= 12) { go.href = '#episode-' + next; go.textContent = 'Continue with episode ' + next; }
  else if (w) { go.href = '#episode-1'; go.textContent = 'Start again from episode 1'; }
}
$$('[data-mark]').forEach(b => b.addEventListener('click', () => { watched[b.dataset.mark] = !watched[b.dataset.mark]; save('rattle-course-watched', watched); paint(); }));
boxes.forEach(b => b.addEventListener('change', () => { done[b.dataset.task] = b.checked; save('rattle-course-done', done); paint(); }));
$$('video').forEach(v => v.addEventListener('ended', () => { watched[v.closest('.view').id.split('-')[1]] = true; save('rattle-course-watched', watched); paint(); }));
paint();
// YouTube loads only when the reader presses play; without scripts the link opens the video on YouTube.
$$('.yt a').forEach(a => a.addEventListener('click', ev => {
  if (ev.metaKey || ev.ctrlKey || ev.shiftKey) return;
  ev.preventDefault();
  const f = document.createElement('iframe'), box = a.parentElement;
  f.src = 'https://www.youtube-nocookie.com/embed/' + box.dataset.yt + '?autoplay=1&rel=0';
  f.title = a.firstChild.textContent; f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
  f.referrerPolicy = 'strict-origin-when-cross-origin';
  a.replaceWith(f); f.focus();
}));

// Light and dark: follows the system until the button is used.
const root = document.documentElement, themeBtn = $('#theme');
const isDark = () => root.dataset.theme ? root.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
const label = () => { themeBtn.textContent = isDark() ? 'Light' : 'Dark'; themeBtn.setAttribute('aria-label', 'Switch to ' + (isDark() ? 'light' : 'dark') + ' theme'); };
themeBtn.addEventListener('click', () => { root.dataset.theme = isDark() ? 'light' : 'dark'; try { localStorage.setItem('rr-theme', root.dataset.theme); } catch (e) {} label(); });
label();

// One page, several views. The address after # names a view, or a section inside one.
const views = $$('.view');
let current = views.find(v => v.classList.contains('on')), live = null, embed = null;
try { embed = await globalThis.claude?.use?.('embed'); } catch (e) {}
async function film(view) {
  // inside Claude an episode's film plays live in its page; only the open episode holds one
  if (live) { try { live.remove(); } catch (e) {} live = null; }
  $$('.film.live').forEach(f => f.classList.remove('live'));
  const el = $('.film', view);
  if (!el || !embed?.render) return;
  const fit = s => el.classList.toggle('live', s === 'loading' || s === 'live');
  fit('loading');
  try {
    live = await embed.render(el, { server: 'Artifacts', tool: 'render_artifact', input: { slug: el.dataset.film }, editable: false });
    fit(live?.status); live?.onStatus?.(s => fit(s?.status));
  } catch (e) { fit('fallback'); }
}
function route(first) {
  const id = location.hash.slice(1) || 'home';
  const target = document.getElementById(id), view = target?.closest('.view') || (first ? current : null);
  if (!view) return;
  const changed = view !== current;
  if (changed) {
    views.forEach(v => v.classList.toggle('on', v === view));
    current = view; document.title = view.dataset.title;
    $$('video').forEach(v => v.pause());
    $$('.dots a, .bar nav a').forEach(a => a.getAttribute('href') === '#' + view.id ? a.setAttribute('aria-current', 'page') : a.removeAttribute('aria-current'));
  }
  if (changed || first) film(view);
  if (target && target !== view && view.contains(target)) target.scrollIntoView();
  else if (changed || (first && !location.hash)) scrollTo({ top: 0, behavior: 'instant' });
}
addEventListener('hashchange', () => route(false));
route(true);
'''

def bar(here=''):
    cur = lambda k: ' aria-current="page"' if k == here else ''
    return ('<a class="skip" href="#main">Skip to content</a>\n<header class="bar"><div class="wrap">\n'
            '  <a class="brand" href="#home">' + MARK + 'Rustic Rattle</a>\n'
            '  <nav aria-label="Site"><a href="#path">Learning path</a><a href="#lab"' + cur('lab') + '>Lab</a><a href="play/"' + cur('play') + '>Playground</a><a href="' + COURSE_REPO + '">GitHub</a></nav>\n'
            '  <div class="prog"><span id="count">0 of 12 done</span><span class="meter" id="meter"></span><span id="done"></span></div>\n'
            '  <button id="theme" type="button">Dark</button>\n</div></header>\n\n')
FOOT = ('<footer class="foot"><div class="wrap">\n  <p>Rustic Rattle is an unofficial study guide. Rattle is a research preview: not maintained, not security audited, not for production. Anthropic did not produce or endorse this course.</p>\n'
        '  <p>Built from the <a href="' + REPO + '">Rattle repository</a> as it stood in December 2026. The course source is on <a href="' + COURSE_REPO + '">GitHub</a>.</p>\n'
        '  <p>For AI agents and other readers of plain text: <a href="' + SITE_URL + 'llms.txt">llms.txt</a>, the <a href="' + SITE_URL + 'llms-full.txt">whole course as Markdown</a>, and the <a href="' + SITE_URL + 'course.json">outline as JSON</a>.</p>\n</div></footer>\n\n')

def fix_links(block, home=False):
    """Views link to each other as #episode-3, #lab, #path. On the deployed site each view is a page of its own."""
    block = re.sub(r'href="#episode-(\d+)"', lambda m: 'href="%s.html"' % slug(EPS[int(m.group(1)) - 1]), block)
    block = block.replace('href="#lab"', 'href="lab.html"').replace('href="#home"', 'href="./"')
    return block if home else block.replace('href="#path"', 'href="./#path"')

def page(view, title, desc, path, jsonld, here='', extra=''):
    body = '<body>\n' + bar(here) + '<main id="main">\n\n' + view.replace('class="view"', 'class="view on"', 1) + '</main>\n\n' + FOOT + '<script defer src="assets/site.js"></script>\n</body>\n</html>\n'
    return head(title, desc, path, jsonld, extra=extra) + fix_links(body, home=not path)

def iso(secs): return 'PT%dM%dS' % (secs // 60, secs % 60)
COURSE_ID, SITE_ID = SITE_URL + '#course', SITE_URL + '#site'
HOME_TITLE = "Rustic Rattle: a crash course on Anthropic's Rattle language"
HOME_DESC = "Unofficial crash course on Rattle, Anthropic's research language that proves code correct: twelve short episodes, a learning path, notes and exercises."
def ep_url(e): return SITE_URL + slug(e) + '.html'
def ep_desc(e): return '%s Episode %d of 12 in the Rustic Rattle crash course.' % (plain(e['one']), e['n'])
def ep_title(e): return '%s (episode %d) | Rustic Rattle, a Rattle crash course' % (e['title'], e['n'])

def lesson(e, full=False):
    d = {'@type': 'LearningResource', '@id': ep_url(e) + '#lesson', 'name': e['title'], 'url': ep_url(e), 'position': e['n'],
         'learningResourceType': 'Lesson', 'timeRequired': iso(e['secs']) if has_video(e['n']) else 'PT%dM' % read_min(e), 'description': plain(e['one'])}
    if full:
        d.update({'isPartOf': {'@id': COURSE_ID}, 'inLanguage': 'en', 'isAccessibleForFree': True, 'author': AUTHOR, 'datePublished': '2026-12-22', 'dateModified': TODAY,
                  'teaches': [plain(t) for t in e['points']], 'educationalLevel': 'Intermediate',
                  'about': [{'@type': 'ComputerLanguage', 'name': 'Rattle', 'url': REPO}, 'Formal verification'],
                  'encoding': {'@type': 'MediaObject', 'encodingFormat': 'text/markdown', 'contentUrl': SITE_URL + 'episodes/' + slug(e) + '.md'}})
    return d

os.makedirs(os.path.join(OUT, 'assets'), exist_ok=True)
shutil.copyfile(os.path.join(ROOT, 'src', 'og.png'), os.path.join(OUT, 'assets', 'og.png'))
shutil.copyfile(os.path.join(ROOT, 'src', 'lab.md'), os.path.join(OUT, 'LAB.md'))
def write(path, text):
    open(os.path.join(OUT, path), 'w', encoding='utf-8').write(text)

# home
home_ld = [
    {'@type': 'WebSite', '@id': SITE_ID, 'url': SITE_URL, 'name': 'Rustic Rattle', 'description': DESC, 'inLanguage': 'en', 'author': AUTHOR},
    {'@type': 'Course', '@id': COURSE_ID, 'name': 'Rustic Rattle: a crash course on Rattle', 'description': DESC, 'url': SITE_URL, 'inLanguage': 'en',
     'isAccessibleForFree': True, 'educationalLevel': 'Intermediate', 'provider': AUTHOR, 'author': AUTHOR, 'datePublished': '2026-12-22', 'dateModified': TODAY,
     'timeRequired': iso(total) if ALL_VIDEO else 'PT%dM' % READ_TOTAL, 'numberOfLessons': 12, 'image': SITE_URL + 'assets/og.png',
     'audience': {'@type': 'Audience', 'audienceType': 'Solution architects and software engineers'},
     'about': [{'@type': 'ComputerLanguage', 'name': 'Rattle', 'url': REPO}, 'Formal verification', 'Proof-carrying code', 'Software contracts'],
     'teaches': [can for _, _, can, _, _ in STAGES],
     'hasCourseInstance': {'@type': 'CourseInstance', 'courseMode': 'Online', 'courseWorkload': 'PT2H'},
     'syllabusSections': [{'@type': 'Syllabus', 'name': name, 'description': can} for _, name, can, _, _ in STAGES],
     'hasPart': [lesson(e) for e in EPS]},
]
write('index.html', page(''.join(home), HOME_TITLE, HOME_DESC, '', home_ld))

# one page per episode
for e, view in zip(EPS, pages):
    n = e['n']
    view = view.replace('@@FILM%d@@' % n, soon(n)).replace('<li><a href="#episode-%d" data-ep="%d"' % (n, n), '<li><a aria-current="page" href="#episode-%d" data-ep="%d"' % (n, n))
    ld = [lesson(e, full=True),
          {'@type': 'BreadcrumbList', 'itemListElement': [
              {'@type': 'ListItem', 'position': 1, 'name': 'Rustic Rattle', 'item': SITE_URL},
              {'@type': 'ListItem', 'position': 2, 'name': stage_of[n][1], 'item': SITE_URL + '#path'},
              {'@type': 'ListItem', 'position': 3, 'name': e['title'], 'item': ep_url(e)}]}]
    if has_video(n):
        ld.append({'@type': 'VideoObject', 'name': 'Episode %d: %s' % (n, e['title']), 'description': plain(e['one']), 'duration': iso(e['secs']), 'uploadDate': '2026-12-22',
                   **({'embedUrl': 'https://www.youtube.com/embed/' + YT[n], 'url': 'https://www.youtube.com/watch?v=' + YT[n], 'thumbnailUrl': 'https://i.ytimg.com/vi/%s/hqdefault.jpg' % YT[n]} if n in YT else {'contentUrl': SITE_URL + 'media/ep%02d.mp4' % n, 'thumbnailUrl': SITE_URL + 'assets/og.png'}), 'transcript': ' '.join(scripts[n - 1])})
    extra = '<link rel="alternate" type="text/markdown" title="This episode as Markdown" href="%sepisodes/%s.md">\n' % (SITE_URL, slug(e))
    if n > 1: extra += '<link rel="prev" href="%s">\n' % ep_url(EPS[n - 2])
    if n < 12: extra += '<link rel="next" href="%s">\n' % ep_url(EPS[n])
    write(slug(e) + '.html', page(view, ep_title(e), ep_desc(e), slug(e) + '.html', ld, extra=extra))

LAB_DESC = 'How to set up a machine for the hands-on exercises of the Rustic Rattle course: what Rattle needs, the first commands, and how to start a crate of your own.'
lab_ld = [{'@type': 'TechArticle', '@id': SITE_URL + 'lab.html#article', 'headline': 'Set up the lab', 'description': LAB_DESC, 'url': SITE_URL + 'lab.html', 'isPartOf': {'@id': COURSE_ID},
           'inLanguage': 'en', 'author': AUTHOR, 'datePublished': '2026-12-22', 'dateModified': TODAY, 'proficiencyLevel': 'Beginner'}]
write('lab.html', page(lab, 'Set up the lab | Rustic Rattle, a Rattle crash course', LAB_DESC, 'lab.html', lab_ld, here='lab',
                       extra='<link rel="alternate" type="text/markdown" title="This page as Markdown" href="%sLAB.md">\n' % SITE_URL))

# the playground: Rattle's proof checker as WebAssembly. tools/build_play.sh makes the three large files beside this page.
PLAY = os.path.join(ROOT, 'src', 'play')
PLAY_EXAMPLES = [('1-first-proof', 'A first proof'), ('2-bounds', 'Index bounds, by arithmetic'), ('3-off-by-one', 'A contract that is off by one'),
                 ('4-holes', 'A hole: ask what is left to prove'), ('5-induction', 'Induction'), ('6-clamp', 'A contract with two parts'),
                 ('7-unreachable', 'A branch that cannot be reached'), ('8-vectors', 'A length in the type'), ('9-spec', 'Code against its specification'),
                 ('10-chain', 'A proof as a chain of equations'), ('11-lists', 'Lists')]
PLAY_KEYS = [('→', 'arrow'), ('λ', 'lambda'), ('≡', 'equals'), ('◌', 'operator place'), ('ℕ', 'natural numbers'), ('≤', 'at most'), ('≢', 'not equal'),
             ('×', 'pair'), ('↦', 'case arrow'), ('∙', 'then'), ('¬', 'not'), ('⊎', 'either')]
PLAY_DESC = "Try Rattle's proof checker in your browser: write a claim and a proof in AnTT, the language of Rattle's contracts, and see whether it holds. Nothing to install."
play = ('<article class="view" id="play">\n<div class="wrap">\n'
        '  <div class="ep-head">\n    <a class="back" href="./">All episodes</a>\n    <p class="where">Runs in your browser. Your text is not sent anywhere.</p>\n'
        '    <h1>Proof playground</h1>\n    <p class="one">Write a claim and its proof. Rattle\'s own proof checker says whether it holds.</p>\n  </div>\n'
        '  <p class="notice"><strong>This checks proofs, not Rattle programs.</strong> The language here is AnTT, in which Rattle\'s contracts and proofs are written. '
        'The Rattle compiler itself runs only on x86-64 Linux, and <a href="lab.html">the lab page</a> shows how to set that up.</p>\n\n'
        '  <div class="pg">\n    <div class="pg-bar">\n      <label>Example <select id="pg-example"><option value="" hidden>Your own text</option></select></label>\n'
        '      <button class="btn" id="pg-check" type="button">Check</button>\n      <button class="mark" id="pg-stop" type="button" hidden>Stop</button>\n'
        '      <kbd>Ctrl or ⌘ + Enter</kbd>\n    </div>\n'
        '    <div class="pg-keys" role="group" aria-label="Insert a symbol">'
        + ''.join('<button type="button" title="Insert %s (%s)" aria-label="Insert %s">%s</button>' % (k, name, name, k) for k, name in PLAY_KEYS) + '</div>\n'
        '    <div class="pg-panes">\n      <textarea id="pg-source" aria-label="AnTT source" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off"></textarea>\n'
        '      <div class="pg-out">\n        <p id="pg-status" role="status" data-state="idle">Press Check to run the proof checker.</p>\n'
        '        <pre id="pg-output" aria-label="The checker\'s messages"></pre>\n      </div>\n    </div>\n  </div>\n\n'
        '  <div class="ep-main">\n'
        '  <section class="sec"><h2>Using it</h2><ul>\n'
        '    <li>The first check downloads the checker, about 19 MB. After that the browser keeps it.</li>\n'
        '    <li>AnTT is written with symbols such as <code>→</code> and <code>≡</code>, and has no plain-text spellings for them. The row of buttons inserts them.</li>\n'
        '    <li>Write <code>?</code> where a proof is missing. The checker prints the goal at that point and what is known there.</li>\n'
        '    <li>A message starts with its line. Press it to go there.</li>\n'
        '    <li>You can import from AnTT\'s standard library, such as <code>std.Bool</code>, <code>std.Nat</code>, <code>std.List</code> and <code>std.Path</code>, and from <code>native</code> and <code>Prim.Native.Nat</code> for numbers that <code>omega</code> reads.</li>\n'
        '  </ul></section>\n\n'
        '  <section class="sec"><h2>What it is</h2>\n'
        '    <p>This is AnTT, the proof checker that verifies Rattle programs, built for WebAssembly from the Rattle repository with a small patch. '
        'It gave the same verdicts as the ordinary build on every library we tried, at a few times the run time. '
        'It is a research preview: not maintained, not security audited, and known to have holes. Anthropic did not produce or endorse this page.</p>\n'
        '    <p>It needs a current desktop browser and up to 1.5 GB of free memory. It was tested in Chrome only.</p>\n  </section>\n\n'
        '  <section class="sec src"><h2>Sources</h2><ul>\n'
        '    <li><a href="' + REPO + '/blob/main/antt/README.md">AnTT\'s README</a> and <a href="' + REPO + '/blob/main/antt/docs/primer.md">its primer</a>, which teaches the language</li>\n'
        '    <li><a href="' + COURSE_REPO + '/tree/main/research/wasm-compiler">How this build was made</a>, with the patch</li>\n'
        '    <li><a href="NOTICE.txt">Licenses</a> of what this page runs</li>\n  </ul></section>\n  </div>\n</div>\n</article>\n\n')

def deeper(text):
    """A page one folder down: its links to the rest of the site go up one."""
    return re.sub(r'(href|src)="(?!https?:|#|/|data:|mailto:)([^"]*)"', lambda m: '%s="../%s"' % (m.group(1), '' if m.group(2) == './' else m.group(2).replace('./#', '#', 1) if m.group(2).startswith('./#') else m.group(2)), text)

os.makedirs(os.path.join(OUT, 'play'), exist_ok=True)
play_ld = [{'@type': 'WebApplication', '@id': SITE_URL + 'play/#app', 'name': 'Rustic Rattle proof playground', 'description': PLAY_DESC, 'url': SITE_URL + 'play/', 'isPartOf': {'@id': COURSE_ID},
            'applicationCategory': 'DeveloperApplication', 'operatingSystem': 'Any', 'browserRequirements': 'Requires WebAssembly threads', 'isAccessibleForFree': True, 'inLanguage': 'en', 'author': AUTHOR}]
play_page = deeper(page(play, 'Proof playground | Rustic Rattle, a Rattle crash course', PLAY_DESC, 'play/', play_ld, here='play'))
play_page = play_page.replace('href="../play/"', 'href="./"').replace('href="../NOTICE.txt"', 'href="NOTICE.txt"')
# The page is cross-origin isolated, so what it takes from another site has to be asked for with CORS.
play_page = play_page.replace('<link href="https://fonts.googleapis.com/', '<link crossorigin href="https://fonts.googleapis.com/')
play_page = play_page.replace('</body>', '<script defer src="play.js"></script>\n</body>')
write('play/index.html', play_page)
for name in ('play.js', 'worker.js', 'sw.js'):
    shutil.copyfile(os.path.join(PLAY, name), os.path.join(OUT, 'play', name))
shutil.copyfile(os.path.join(PLAY, 'NOTICE.txt'), os.path.join(OUT, 'play', 'NOTICE.txt'))
write('play/examples.json', json.dumps([{'id': name.split('-', 1)[1], 'title': title, 'source': open(os.path.join(PLAY, 'examples', name + '.antt'), encoding='utf-8').read()} for name, title in PLAY_EXAMPLES], ensure_ascii=False) + '\n')
missing = [f for f in ('antt.wasm.gz', 'libs.js', 'std.json') if not os.path.exists(os.path.join(OUT, 'play', f))]
if missing: print('playground: site/play/ lacks %s; run tools/build_play.sh' % ', '.join(missing))

write('assets/site.css', CSS.lstrip())
write('assets/site.js', '(async () => {\n' + SCRIPT + '})();\n')   # a plain script, so the pages also work when opened from disk
write('assets/favicon.svg', FAVICON)
write('.nojekyll', '')
write('404.html', (head('Page not found | Rustic Rattle', 'This page does not exist. The course starts on the home page.', '404.html')
                   .replace('href="assets/', 'href="' + SITE_URL + 'assets/').replace('content="index, follow, max-snippet:-1, max-image-preview:large"', 'content="noindex"')
                   + '<body>\n<main class="wrap"><div class="hero">\n  <h1>No such page.</h1>\n  <p class="lede">The course has a home page, twelve episodes and a lab page.</p>\n'
                     '  <p class="cta"><a class="btn" href="' + SITE_URL + '">Go to the course</a></p>\n</div></main>\n</body>\n</html>\n'))
html_pages = [''] + [slug(e) + '.html' for e in EPS] + ['lab.html', 'play/']
print('site: %d pages; %d of 12 episodes have a video' % (len(html_pages), sum(has_video(e['n']) for e in EPS)))

# the whole site as one self-contained page, where views are switched by the address after #
if '--single' in sys.argv:
    dest = sys.argv[sys.argv.index('--single') + 1]
    films = ''.join(re.sub(r'@@FILM(\d+)@@', lambda m: '<div class="film" data-film="%s" title="Episode %s"></div>\n\n' % (EPS[int(m.group(1)) - 1]['film'], m.group(1)), re.sub(r'<div class="player yt" data-yt=.*?</div>\n\n', '@@FILM%d@@' % k, v)) for k, v in enumerate(pages, 1))
    one = (head(HOME_TITLE, HOME_DESC, '', home_ld, single=True) + '<body>\n' + bar().replace('href="play/"', 'href="%splay/"' % SITE_URL) + '<main id="main">\n\n' + (''.join(home) + films + lab).replace('href="play/', 'href="%splay/' % SITE_URL) + '</main>\n\n'
           + FOOT + '<script>\n(async () => {\n' + SCRIPT + '})();\n</script>\n</body>\n</html>\n')
    open(dest, 'w', encoding='utf-8').write(one)
    print('single page:', dest, len(one.encode()), 'bytes')

# ---- the same course as Markdown, one file per episode, for reading on GitHub ----
def md(s):
    s = re.sub(r'<figure.*?</figure>', '', s, flags=re.S)
    s = re.sub(r'<code>(.*?)</code>', r'`\1`', s)
    s = re.sub(r'</?strong>', '**', s)
    s = re.sub(r'<a href="#lab">(.*?)</a>', r'[\1](../LAB.md)', s)
    s = s.replace('<a href="play/', '<a href="%splay/' % SITE_URL)
    s = re.sub(r'<a href="(.*?)">(.*?)</a>', r'[\2](\1)', s)
    return html.unescape(re.sub(r'<[^>]+>', '', s))
os.makedirs(os.path.join(OUT, 'episodes'), exist_ok=True)
index = ['# Episodes\n']
for e in EPS:
    n = e['n']; k, sname = stage_of[n]; x = EXTRA[n]
    t = lambda item: md(item[0] if isinstance(item, tuple) else item)
    doc = ['# Episode %d: %s\n' % (n, e['title']), 'Stage %s, %s. %s\n' % (k, sname, '%s. [Watch the video](%s).' % (spoken(e['secs']), 'https://www.youtube.com/watch?v=' + YT[n] if n in YT else ep_url(e)) if has_video(n) else 'A %d minute read.' % read_min(e)),
           '> ' + md(e['one']) + '\n', '## Key points\n', *['- ' + md(pt) for pt in e['points']], '',
           '## Go deeper\n', *['- ' + md(d) for d in x['deep']], '',
           '## Try it\n', '**On paper (no install)**\n', *['- [ ] ' + t(i) for i in x['paper']], '',
           *(['**In your browser (the [playground](%splay/) checks AnTT, the language of Rattle\'s contracts)**\n' % SITE_URL, *['- [ ] ' + t(i) for i in PLAY_TASKS[n]], ''] if n in PLAY_TASKS else []),
           '**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**\n', *['- [ ] ' + t(i) for i in x['lab']], '',
           '## %s\n' % ('Transcript' if has_video(n) else 'The episode in brief'), *[line + '\n' for line in scripts[n - 1]],
           '## Checkpoint\n', '**' + md(e['q']) + '**\n', '<details><summary>A model answer</summary>\n', *[md(a) + '\n' for a in e['a']], '</details>\n',
           '## Sources\n', *['- [%s](%s)' % (SRC[s][1], SRC[s][0]) for s in e['src']], '']
    open(os.path.join(OUT, 'episodes', slug(e) + '.md'), 'w', encoding='utf-8').write('\n'.join(doc))
    index.append('%d. [%s](%s.md) (%s): %s' % (n, e['title'], slug(e), length(e), md(e['blurb'])))
open(os.path.join(OUT, 'episodes', 'README.md'), 'w', encoding='utf-8').write('\n'.join(index) + '\n')
print('episodes/: 12 files')

# ---- for crawlers ----
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + ''.join('  <url><loc>%s%s</loc><lastmod>%s</lastmod></url>\n' % (SITE_URL, p, TODAY) for p in html_pages) + '</urlset>\n')
write('robots.txt', '# Crawlers read robots.txt only at the root of a host. For %s that is the\n# robots.txt at the root of the host, which is served from another repository. This copy records what this site asks for.\n'
      'User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n' % (SITE_URL, SITE_URL))

# ---- for AI agents: llms.txt (an index), llms-full.txt (everything), course.json (the outline as data) ----
NOTE = ('Rattle is a research preview: not maintained, not security audited, not for production. This course is unofficial; Anthropic did not produce or endorse it. '
        'Its facts come from the public Rattle repository as it stood in December 2026, so check the repository before relying on a detail.')
llms = ['# Rustic Rattle\n', '> ' + DESC + '\n', NOTE + '\n',
        'The course has four stages: ' + '; '.join('%s (episodes %d %s %d)' % (name, ns[0], 'and' if len(ns) == 2 else 'to', ns[-1]) for _, name, _, _, ns in STAGES) + '. '
        'Every episode has a short version, key points, deeper notes, exercises on paper and in a lab, and a checkpoint question with a model answer.\n',
        '## Course\n',
        '- [Home page and learning path](%s): the four stages, what each one teaches and how long it takes' % SITE_URL,
        '- [Whole course in one file](%sllms-full.txt): every episode and the lab guide as Markdown' % SITE_URL,
        '- [Course outline as JSON](%scourse.json): stages, episodes, durations, key points and links' % SITE_URL, '',
        '## Episodes\n',
        *['- [%d. %s](%sepisodes/%s.md): %s' % (e['n'], e['title'], SITE_URL, slug(e), plain(e['one'])) for e in EPS], '',
        '## Hands-on\n',
        '- [Lab setup](%sLAB.md): requirements, first commands and how to start a crate of your own' % SITE_URL,
        '- [Proof playground](%splay/): AnTT, the proof checker of Rattle, running in the browser; it checks proofs, not Rattle programs' % SITE_URL, '',
        '## Optional\n',
        *['- [%s](%s): primary source' % (name, url) for url, name in SRC.values()],
        '- [Course source on GitHub](%s): the build script and course data' % COURSE_REPO, '']
write('llms.txt', '\n'.join(llms))
full = ['# Rustic Rattle: the whole course\n', '> ' + DESC + '\n', NOTE + '\n', 'Site: ' + SITE_URL + '\n']
for e in EPS:
    doc = open(os.path.join(OUT, 'episodes', slug(e) + '.md'), encoding='utf-8').read()
    full.append('---\n\n' + re.sub(r'^(#+) ', r'#\1 ', doc, flags=re.M).replace('](../LAB.md)', '](%sLAB.md)' % SITE_URL))
full.append('---\n\n' + re.sub(r'^(#+) ', r'#\1 ', open(os.path.join(ROOT, 'src', 'lab.md'), encoding='utf-8').read(), flags=re.M))
write('llms-full.txt', '\n'.join(full))
write('course.json', json.dumps({
    'name': 'Rustic Rattle', 'description': DESC, 'url': SITE_URL, 'language': 'en', 'updated': TODAY, 'note': NOTE, 'source': COURSE_REPO,
    'about': {'name': 'Rattle', 'url': REPO}, 'reading_minutes': READ_TOTAL,
    'stages': [{'id': k, 'name': name, 'outcome': can, 'time': stage_time(time, ns), 'episodes': ns} for k, name, can, time, ns in STAGES],
    'episodes': [{'number': e['n'], 'title': e['title'], 'stage': stage_of[e['n']][1], 'reading_minutes': read_min(e), **({'video_seconds': e['secs']} if has_video(e['n']) else {}), 'summary': plain(e['one']),
                  'url': ep_url(e), 'markdown': SITE_URL + 'episodes/' + slug(e) + '.md', 'has_video': has_video(e['n']), **({'youtube': 'https://www.youtube.com/watch?v=' + YT[e['n']]} if e['n'] in YT else {}),
                  'key_points': [md(t) for t in e['points']], 'checkpoint': {'question': md(e['q']), 'answer': ' '.join(md(a) for a in e['a'])},
                  'exercises': {'on_paper': len(EXTRA[e['n']]['paper']), 'in_the_browser': len(PLAY_TASKS.get(e['n'], [])), 'in_the_lab': len(EXTRA[e['n']]['lab'])},
                  'sources': [SRC[x][0] for x in e['src']]} for e in EPS],
    'lab': {'url': SITE_URL + 'lab.html', 'markdown': SITE_URL + 'LAB.md'}}, ensure_ascii=False, indent=1) + '\n')
print('discovery: sitemap.xml, robots.txt, llms.txt, llms-full.txt, course.json')
