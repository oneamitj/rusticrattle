#!/usr/bin/env python3
"""Build index.html (the course site) and episodes/*.md from the course data.

Reads src/template.html for the page styles, hero and the episode 1 code figure, src/transcripts.json for the
narration of each video, and tools/site_extra.py for the learning path, notes, exercises and lab page.
An episode whose video file exists at media/epNN.mp4 gets a normal video player; the others link to the
video in Claude."""
import html, json, os, re
from site_extra import EXTRA, EXTRA_CSS, PATH_HTML, LAB_HTML, CAN

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
old = open(os.path.join(ROOT, 'src', 'template.html'), encoding='utf-8').read()
scripts = json.load(open(os.path.join(ROOT, 'src', 'transcripts.json'), encoding='utf-8'))

REPO = 'https://github.com/anthropics/rattle'
SRC = {
    'readme': (REPO, 'Rattle repository and README'),
    'guide': (REPO + '/blob/main/rattle/docs/GUIDE.md', 'Rattle guide'),
    'threat': (REPO + '/blob/main/rattle/docs/THREAT_MODEL.md', 'Threat model'),
    'build': (REPO + '/blob/main/rattle/README.md', 'Compiler README (building from source)'),
}
PARTS = [('A', 'Orientation', [1, 2]), ('B', 'Trust', [3, 4]), ('C', 'Contracts as design', [5, 6, 7, 8, 9]), ('D', 'Delivery', [10, 11, 12])]

def cut(a, b, start=0):
    i = old.index(a, start); j = old.index(b, i)
    return old[i:j]

FIG1 = cut('<div class="sec"><h2>The contract on screen</h2>', '<div class="sec script">').rstrip()
FIG6 = '''<div class="sec"><h2>Two lines from the guide</h2>
    <figure><pre><code><span class="p">ensures</span> { self.new ≡ self.old ++ [ value ] }

<span class="k">ghost</span> even: { n % 2 ≡ 0 },</code></pre>
    <figcaption>From the Rattle guide. The first ties the value after a call to the value before it. The second is a field that exists only in proofs.</figcaption></figure></div>'''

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
total = sum(e['secs'] for e in EPS)
mins = round(total / 60)
WORD = {12: 'twelve', 13: 'thirteen', 14: 'fourteen'}.get(mins, str(mins))
part_of = {n: (k, name) for k, name, ns in PARTS for n in ns}

head = old[:old.index('<header class="top">')]
head = head.replace('each published episode has a captioned video, key points, a transcript', 'each episode has a narrated, captioned video, key points, a transcript')
head = head.replace('It lists twelve episodes for solution architects, and', 'It lays out a learning path of twelve episodes for solution architects, with deeper notes, on-paper and hands-on exercises and a lab setup page;')
head = head.replace('</style>\n</head>', '.film{width:100%}\n.film.live{height:min(72vh,calc((100vw - 40px)*.5625 + 110px));min-height:340px}\n.film a{display:block;padding:22px;border:1.5px dashed var(--line);border-radius:10px;font-weight:600}' + EXTRA_CSS + '</style>\n</head>')
header = ('<header class="top"><div class="wrap">\n  <a class="brand" href="#home">Rattle<span>.</span> crash course</a>\n'
          '  <p>12 episodes · about %d minutes · <span id="count">0 of 12 watched</span> · <span id="done">0 exercises done</span></p>\n</div></header>\n\n<main>\n\n' % mins)
hero = cut('<!-- ============ HOME ============ -->', '<div class="wrap list">')
hero = hero.replace('explained in sixteen minutes', 'explained in %s minutes' % WORD)
epcss = cut('<style>\n.epv', '<div class="wrap epv">')

home = [hero.rstrip() + '\n', PATH_HTML, '<div class="wrap list">\n']
for k, name, ns in PARTS:
    home.append('  <div class="part"><h2><span>PART %s</span>%s</h2>\n    <p class="can">%s</p>\n    <ol class="eps">\n' % (k, name, CAN[k]))
    for n in ns:
        e = EPS[n - 1]
        home.append('      <li><a class="ep" href="#episode-%d"><span class="n">%02d</span><div><h3>%s</h3><p>%s</p><span class="has">video · notes · %d exercises</span></div><span><span class="stamp ok" data-status="%d">Watch · %s</span></span></a></li>\n'
                    % (n, n, e['title'], e['blurb'], len(EXTRA[n]['paper']) + len(EXTRA[n]['lab']), n, mmss(e['secs'])))
    home.append('    </ol></div>\n')
home.append('</div>\n</section>\n\n')

pages = []
for e in EPS:
    n = e['n']; k, pname = part_of[n]
    p = ['<article id="episode-%d" class="view" data-ep="%d">\n' % (n, n)]
    if n == 1: p.append(epcss)
    p.append('<div class="wrap epv">\n  <a class="back" href="#home">← All episodes</a>\n  <h1>%s</h1>\n' % e['title'])
    p.append('  <p class="meta">Episode %d of 12 · Part %s, %s · %s · narrated, with captions</p>\n' % (n, k, pname, mmss(e['secs'])))
    if os.path.exists(os.path.join(ROOT, 'media', 'ep%02d.mp4' % n)):
        p.append('  <div class="player"><video controls preload="metadata" playsinline src="media/ep%02d.mp4"></video></div>\n' % n)
        note = 'Narrated, with captions on screen.'
    else:
        p.append('  <div class="film" data-film="%s" title="Episode %d: %s"><a href="%s">Open episode %d, %s</a></div>\n' % (e['film'], n, html.escape(e['title']), e['film'], n, e['title']))
        note = 'Press Play in the video. It plays for people who have access to it in Claude; everyone else sees a link.'
    p.append('  <div class="under"><span>' + note + '</span>\n'
             '    <button class="mark" type="button" data-mark="%d" aria-pressed="false">Mark as watched</button></div>\n\n' % n)
    p.append('  <div class="sec"><p class="eyebrow">In one line</p>\n    <p class="one">%s</p></div>\n\n' % e['one'])
    p.append('  <div class="sec"><h2>Key points</h2><ul>\n%s  </ul></div>\n\n' % ''.join('    <li>%s</li>\n' % x for x in e['points']))
    if e.get('extra'): p.append('  ' + e['extra'] + '\n\n')
    x = EXTRA[n]
    p.append('  <div class="sec"><p class="eyebrow">For detail seekers</p><h2>Go deeper</h2><ul>\n%s  </ul></div>\n\n' % ''.join('    <li>%s</li>\n' % d for d in x['deep']))
    def tasks(kind, items):
        out = []
        for i, it in enumerate(items):
            text, fig = it if isinstance(it, tuple) else (it, '')
            out.append('    <label class="task"><input type="checkbox" data-task="e%d-%s%d"><span>%s</span></label>%s\n' % (n, kind, i + 1, text, fig))
        return ''.join(out)
    p.append('  <div class="try"><p class="eyebrow ok">Try it</p>\n    <h2>Put episode %d to work</h2>\n    <p class="note">Tick what you finish; the marks stay in this browser.</p>\n'
             '    <h3>On paper · no install</h3>\n%s    <h3>In the lab · needs the toolchain</h3>\n%s    <p class="note">New to the lab? <a href="#lab">Set it up here</a>.</p>\n  </div>\n\n'
             % (n, tasks('p', x['paper']), tasks('l', x['lab'])))
    p.append('  <div class="sec script"><h2>Transcript</h2>\n%s  </div>\n\n' % ''.join('    <p>%s</p>\n' % html.escape(x, quote=False) for x in scripts[n - 1]))
    p.append('  <div class="check"><p class="eyebrow">%s</p>\n    <h2>%s</h2>\n    <details><summary>Show a model answer</summary>\n%s    </details></div>\n\n'
             % ('Last checkpoint' if n == 12 else 'Checkpoint', e['q'], ''.join('      <p>%s</p>\n' % x for x in e['a'])))
    p.append('  <div class="sec src"><h2>Sources</h2><ul>\n%s  </ul></div>\n\n' % ''.join('    <li><a href="%s">%s</a></li>\n' % SRC[s] for s in e['src']))
    if n < 12:
        nx = EPS[n]
        p.append('  <p class="next">Next: <a href="#episode-%d">Episode %d, %s</a></p>\n' % (n + 1, n + 1, nx['title']))
    else:
        p.append('  <p class="next">That is the course. <a href="#home">Back to all episodes</a></p>\n')
    p.append('</div>\n</article>\n\n')
    pages.append(''.join(p))

script = '''</main>

<script type="module">
// Watched marks are a per-browser convenience; the page works without storage.
const KEY = 'rattle-course-watched';
let watched = {};
try { watched = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) {}
function paint() {
  document.querySelectorAll('[data-mark]').forEach(b => {
    const on = !!watched[b.dataset.mark];
    b.setAttribute('aria-pressed', on); b.textContent = on ? 'Watched ✓' : 'Mark as watched';
  });
  document.querySelectorAll('[data-status]').forEach(s => {
    if (!s.dataset.label) s.dataset.label = s.textContent;
    s.textContent = watched[s.dataset.status] ? 'Watched ✓' : s.dataset.label;
  });
  const total = document.querySelectorAll('[data-status]').length;
  const done = Object.keys(watched).filter(k => watched[k]).length;
  document.getElementById('count').textContent = done + ' of ' + total + ' watched';
}
function setWatched(n, v) { watched[n] = v; try { localStorage.setItem(KEY, JSON.stringify(watched)); } catch (e) {} paint(); }
document.querySelectorAll('[data-mark]').forEach(b => b.addEventListener('click', () => setWatched(b.dataset.mark, !watched[b.dataset.mark])));
paint();

// Exercise ticks, kept the same way.
const DKEY = 'rattle-course-done';
let done = {};
try { done = JSON.parse(localStorage.getItem(DKEY) || '{}') || {}; } catch (e) {}
const boxes = [...document.querySelectorAll('[data-task]')];
function paintDone() {
  boxes.forEach(b => { b.checked = !!done[b.dataset.task]; });
  document.getElementById('done').textContent = boxes.filter(b => b.checked).length + ' of ' + boxes.length + ' exercises done';
}
boxes.forEach(b => b.addEventListener('change', () => { done[b.dataset.task] = b.checked; try { localStorage.setItem(DKEY, JSON.stringify(done)); } catch (e) {} paintDone(); }));
paintDone();

// Each episode's film is shown live in its page. Only the open episode holds one, so a film never plays out of sight.
let embed = null, live = null;
try { embed = await globalThis.claude?.use?.('embed'); } catch (e) {}
async function show() {
  if (live) { try { live.remove(); } catch (e) {} live = null; }
  document.querySelectorAll('video').forEach(v => v.pause());
  document.querySelectorAll('.film.live').forEach(f => f.classList.remove('live'));
  scrollTo(0, 0);
  const el = document.querySelector('.view:target .film');
  if (!el || !embed?.render) return;
  // the element takes a player's height only while a film is loading or showing; otherwise it is just its link
  const fit = s => el.classList.toggle('live', s === 'loading' || s === 'live');
  fit('loading');
  try {
    live = await embed.render(el, { server: 'Artifacts', tool: 'render_artifact', input: { slug: el.dataset.film }, editable: false });
    fit(live?.status); live?.onStatus?.(s => fit(s?.status));
  } catch (e) { fit('fallback'); }
}
addEventListener('hashchange', show);
show();
</script>
</body>
</html>
'''
out = head + header + ''.join(home) + ''.join(pages) + LAB_HTML + script
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(out)
print('index.html:', len(out), 'bytes;', sum(os.path.exists(os.path.join(ROOT, 'media', 'ep%02d.mp4' % e['n'])) for e in EPS), 'of 12 episodes have a video file')

# The same course as Markdown, one file per episode, for reading on GitHub.
def md(s):
    s = re.sub(r'<figure.*?</figure>', '', s, flags=re.S)
    s = re.sub(r'<code>(.*?)</code>', lambda m: '`' + html.unescape(m.group(1)) + '`', s)
    s = re.sub(r'</?strong>', '**', s)
    s = re.sub(r'<a href="#lab">(.*?)</a>', r'[\1](../LAB.md)', s)
    s = re.sub(r'<a href="(.*?)">(.*?)</a>', r'[\2](\1)', s)
    return html.unescape(re.sub(r'<[^>]+>', '', s))
def slug(e): return '%02d-%s' % (e['n'], re.sub(r'[^a-z0-9]+', '-', e['title'].lower()).strip('-'))
index = ['# Episodes\n']
for e in EPS:
    n = e['n']; k, pname = part_of[n]; x = EXTRA[n]
    t = lambda item: md(item[0] if isinstance(item, tuple) else item)
    doc = ['# Episode %d: %s\n' % (n, e['title']), 'Part %s, %s · %s · [watch the video](%s)\n' % (k, pname, mmss(e['secs']), e['film']),
           '> ' + md(e['one']) + '\n', '## Key points\n', *['- ' + md(pt) for pt in e['points']], '',
           '## Go deeper\n', *['- ' + md(d) for d in x['deep']], '',
           '## Try it\n', '**On paper (no install)**\n', *['- [ ] ' + t(i) for i in x['paper']], '',
           '**In the lab (needs the toolchain, see [LAB.md](../LAB.md))**\n', *['- [ ] ' + t(i) for i in x['lab']], '',
           '## Transcript\n', *[line + '\n' for line in scripts[n - 1]],
           '## Checkpoint\n', '**' + md(e['q']) + '**\n', '<details><summary>A model answer</summary>\n', *[md(a) + '\n' for a in e['a']], '</details>\n',
           '## Sources\n', *['- [%s](%s)' % (SRC[s][1], SRC[s][0]) for s in e['src']], '']
    open(os.path.join(ROOT, 'episodes', slug(e) + '.md'), 'w', encoding='utf-8').write('\n'.join(doc))
    index.append('%d. [%s](%s.md) (%s): %s' % (n, e['title'], slug(e), mmss(e['secs']), md(e['blurb'])))
open(os.path.join(ROOT, 'episodes', 'README.md'), 'w', encoding='utf-8').write('\n'.join(index) + '\n')
print('episodes/: 12 files')
