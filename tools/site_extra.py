"""What the course adds around the videos: the lab page's content, and for each episode 'Go deeper' notes and
'Try it' exercises. Facts come from the Rattle repository's README, guide, threat model
and compiler README (read December 2026). Anything marked 'sketch' is not from the repository."""

REPO = 'https://github.com/anthropics/rattle'

# The lab page's sections; the builder puts the page frame around them.
LAB_BODY = '''  <div class="sec"><p class="notice"><strong>Use a throwaway machine.</strong> Rattle is a research preview that is not security audited, and its test suite runs unverified programs. A spare box, a VM or a container is the right place for it. Nothing here is for production.</p></div>

  <div class="sec"><h2>What you need</h2><ul>
    <li>x86-64 Linux with AVX2. There is no other supported platform.</li>
    <li>16 GiB of memory and about 10 GB of disk for the basic setup.</li>
    <li>Network access, gcc, and Bazelisk installed as <code>bazel</code>.</li>
    <li>No such machine? Every "On paper" exercise works without an install, and a rented cloud VM of that shape is enough for the lab.</li>
  </ul></div>

  <div class="sec"><h2>First run</h2><ol>
    <li>Get the repository.<pre><code>git clone https://github.com/anthropics/rattle.git
cd rattle/rattle</code></pre></li>
    <li>Prove a program and run it. This one copies its input to its output. The first build also checks the logic and standard library, about 5 minutes on 12 cores.<pre><code>echo hello | bazel run //tests/programs/cat</code></pre></li>
    <li>Run a crate's test functions.<pre><code>bazel test //tests/runner/stack:stack_test</code></pre></li>
  </ol></div>

  <div class="sec"><h2>A crate of your own</h2><ul>
    <li>Make a folder with a <code>BUILD.bazel</code> and a <code>src/</code> folder whose root is <code>src/main.rt</code> (or <code>src/lib.rt</code>). Add <code>specs/</code>, <code>proofs/</code> and <code>lemmas/</code> when you need them.</li>
    <li>The guide's rule for a binary:<pre><code>load("@rattle//bazel:rules.bzl", "rattle_binary")

rattle_binary(
    name = "program",
    deps = ["@rattle//library/std"],
)</code></pre></li>
    <li>The guide shows no starter source file. Copy a small program from the repository, such as <code>tests/programs/cat</code> or <code>tests/first_programs/bank</code>, and change it.</li>
    <li>While you edit, <code>bazel run //PACKAGE:NAME.dev</code> rechecks only what changed; add <code>-- --only PREFIX</code> to narrow it to some functions. A normal build is still what verifies the whole program.</li>
    <li>When a proof is missing, the build prints each open goal with what is known at that point. Write <code>?</code> for an unfinished part of a proof and the build prints what it needs there.</li>
  </ul></div>

  <div class="sec"><h2>Worth knowing</h2><ul>
    <li><code>rattle build --unproved</code> skips every proof and is the quickest way to iterate on code. Those builds carry no guarantees; the README warns that even safe code can corrupt memory in them.</li>
    <li>Larger examples live in <code>examples/</code>: <code>exprc</code> (a compiler), <code>zlib</code> and <code>ray_tracer</code>, each with its own README.</li>
    <li>The full test suite wants 32 GiB of memory and 100 GB of disk, and runs for about 90 and 45 minutes on 12 cores. Run it in a sandbox.</li>
    <li>Building the compiler from source is optional: it needs rustup and 32 GiB, and takes 4 to 6 hours.</li>
  </ul></div>

  <div class="sec src"><h2>Sources</h2><ul>
    <li><a href="''' + REPO + '''/blob/main/rattle/README.md">Compiler README</a> (requirements, first commands, tests, examples)</li>
    <li><a href="''' + REPO + '''/blob/main/rattle/docs/GUIDE.md">Rattle guide</a> (setting up a crate, the dev target, open goals)</li>
  </ul></div>
'''

SK7 = ('<figure class="sketch"><pre><code>// sketch, not from the repository\n<span class="k">fn</span> add(a: u8, b: u8) -&gt; u8 { a + b }</code></pre>'
       '<figcaption>A sketch to start from. The addition can overflow, so the build should ask you for a proof.</figcaption></figure>')

# n -> deep (notes), paper (exercises without an install), lab (exercises with the toolchain); a tuple adds a figure after the text.
# PLAY, below, adds exercises for the playground to some episodes.
EXTRA = {
 1: dict(deep=[
    'The repository has three parts: <code>rattle/</code> (compiler, program logic and standard library), <code>antt/</code> (the AnTT proof assistant, in which contracts and proofs are written) and <code>x86-model/</code> (a formal model of x86 and Linux).',
    'Contract clauses never run. <code>requires</code> is not checked at run time; it exists only as something callers must prove.',
    'In the <code>max</code> example, <code>larger</code> is defined in <code>specs/Lib.antt</code> as a function on natural numbers, and the function has a single goal: its return value meets the <code>ensures</code>.',
    'The speed goals are aims, not measurements: debug builds ten times faster than Rust, and under 100 ms from an edit to a binary for incremental builds.',
    'Released on 17 December 2026 under Apache 2.0, as a single initial commit.'],
  paper=['Pick a function you wrote this month. In one sentence each, write what must be true before it is called and what is true when it returns. That pair is its contract.',
         'List three inputs that your tests for that function never tried.'],
  lab=['<a href="#lab">Set up the lab</a> and run <code>echo hello | bazel run //tests/programs/cat</code>. You have now proved a program and run it. Note how long the first build took.']),
 2: dict(deep=[
    'The surface language has no defined semantics yet. That is why the front end is trusted: there is nothing formal to prove it against, so the proof describes the MIR it produced.',
    'The threat model says the front end is known to miscompile some programs.',
    'The borrow checker and the proof generator are not trusted. Whatever they produce is checked by AnTT.',
    'AnTT is built on cubical type theory, and its kernel is new.',
    'The <code>rattle</code> executable itself is not verified: it statically links AnTT and musl and is built without checking proofs. It does check the proofs of your program, and the back end\'s proofs can be rechecked with AnTT alone.'],
  paper=['Draw the chain from memory: source, MIR, x86 bytes, hardware. Label each link trusted, proved or tested, then check it against the diagram on the home page.',
         'Do the same for the toolchain you ship with today: compiler, linker, operating system, processor. Which links carry a proof?'],
  lab=['Run <code>bazel test //tests/runner/stack:stack_test</code> and read what it reports.',
       'Open <code>tests/programs/cat</code> and find three things: its source, its contract, and its <code>BUILD.bazel</code>.']),
 3: dict(deep=[
    'Panics abort. There is no unwinding: a panic kills the process with <code>SIGILL</code> and runs no destructors. A stack overflow gives <code>SIGTRAP</code>, and contracts do not rule it out.',
    'Termination is promised only when <code>main</code> is total, no thread is starved and Linux answers its calls.',
    'Nothing is promised about running time, memory use or side channels.',
    'The guarantee belongs to verified builds only. <code>proved = False</code> and <code>rattle build --unproved</code> skip the proofs, and a verified crate cannot depend on a <code>proved = False</code> crate.'],
  paper=['Take one service you run and its last five production incidents. Sort them: would this guarantee have prevented it (undefined behaviour, a broken contract) or not (slow, out of memory, wrong requirement, a dependency)?',
         'Write, in one sentence, the contract you would want on that service\'s <code>main</code>.'],
  lab=['In <code>tests/programs/cat</code>, find what <code>main</code> promises. Is it marked total? Write down why you think so; episode 5 has the answer.']),
 4: dict(deep=[
    'The full list in the threat model: AnTT\'s kernel, elaborator and cache; the front end; the definitions (MIR semantics, the theorem statements, standard-library contracts); the machine model; the driver; the <code>rattle</code> executable; and Bazel, the build and its caches.',
    'Known holes it names: stale AnTT caches that accepted false statements, custom axioms, editing files while a build runs, contracts that mislead, and foreign-function contracts taken as axioms.',
    'Not trusted: the borrow checker and the proof generator.',
    'The README adds that Rattle should not be used to verify untrusted or malicious code.',
    'You can run the compiler\'s own proofs with <code>bazel test //compiler:proved //compiler:verdicts</code>. Allow 32 GiB of memory and the better part of an hour.'],
  paper=['Write the trusted base of one system you ship: compiler, libraries, CI, cloud. Mark the items anyone on your team has actually read.',
         'From the known holes, pick the two your build process is most exposed to. Write the habit that closes each, such as clean builds in CI.'],
  lab=['Read <code>rattle/docs/THREAT_MODEL.md</code> end to end; it is the primary source for this episode. Note one hole this episode did not mention.']),
 5: dict(deep=[
    'A crate-wide <code>#![total]</code> or <code>#![never_panics]</code> sets the default, and <code>#[partial]</code> opts a single function out of a crate-wide total.',
    'Total code does no IO because a system call may block, which would break the promise to terminate.',
    'The Rust dialect is chosen with <code>#![dialect(Rust)]</code> or a <code>.rs</code> file. There, overflow and out-of-bounds indexing panic instead of creating proof obligations, floats can be NaN, and every type you declare can be dropped.',
    'The two dialects can call each other, so a crate can start in the Rust dialect and tighten one module at a time.',
    'The guide calls the Rust dialect the easiest place to start.'],
  paper=['Take five functions from one module. Give each a tier (no contract, requires and ensures, never panics, total, unconfined) and a one-line reason.',
         'For one of them, write the <code>requires</code> in plain English. Which callers would now have to prove it, and could they?'],
  lab=['Make a crate of your own in the Rust dialect with no contracts (see <a href="#lab">the lab page</a>) and build it.',
       'Add an <code>ensures</code> to one function and build again. Read what the build now asks you to prove.']),
 6: dict(deep=[
    'The guide\'s example is a struct <code>Even</code> with the ghost field shown above, plus <code>impl Model for Even</code>. Its model is a natural number, which lets the constructor promise that its result is 0 without mentioning fields.',
    '<code>larger</code>, used by the <code>max</code> contract in episode 1, is an ordinary definition in <code>specs/Lib.antt</code>.',
    'Nothing proves that a definition in <code>specs/</code> means what you intended. Specs are read, not checked.',
    '<code>lemmas/</code> holds proofs that other crates can import; <code>proofs/</code> stays private to the crate.',
    'The README lists contract legibility, for readers unfamiliar with AnTT, as an open question.'],
  paper=['For a stack or queue type you know well, write two things in English: its model (what a contract should see it as) and one invariant its fields always keep.',
         'Write the contract of its push in English using "old" and "new". Compare it with the guide\'s line above.'],
  lab=['The guide points to <code>tests/programs/vec/app</code> for a worked crate. Find one definition in its <code>specs/</code> that a contract in <code>src/</code> uses, and follow it in both directions.']),
 7: dict(deep=[
    'The full list from the guide: <code>+</code>, <code>-</code>, <code>*</code> and unary minus must not overflow; <code>/</code> and <code>%</code> need a nonzero divisor and no overflowing quotient; shifts need a valid count; indexing and slices must be in bounds, and string slices must fall on character boundaries; <code>n as u8</code> must fit; float arithmetic must not produce NaN.',
    '<code>usize</code> may have 32 bits unless the crate says <code>#![targets("x86_64-linux")]</code>. When you mean wrapping arithmetic, say so with <code>wrapping_add</code>.',
    'A failed build prints every open goal with what is known at that point. Write <code>?</code> for an unfinished part of a proof and the build prints what it needs there.',
    'The goals of a function live in a compiler-generated record, one field per goal. A <code>prove!</code> goal is available to later goals as <code>known.prove</code>.',
    'Automation: a default tactic set in <code>proofs/Lib.antt</code> tries every goal you left, and <code>grind_qf</code> handles equalities and arithmetic.',
    'A worked loop lives at <code>tests/programs/vec/app/proofs/Invariants.antt</code>, and the guide sends raw-pointer proofs to a separate document, <code>BY_HAND.md</code>.'],
  paper=['Take a 20-line function with arithmetic and indexing. Circle every operator that would create a proof obligation, and count them.',
         'For one loop in it, state the invariant and the measure in plain English.'],
  lab=[('In your crate, write a function that adds two <code>u8</code> values, build, and read the open goal.', SK7),
       'Close that goal three ways: a <code>requires</code>, <code>wrapping_add</code>, or a wider return type. Which contract would your callers prefer?']),
 8: dict(deep=[
    'A verified crate cannot depend on a <code>proved = False</code> crate, so an unproved part cannot hide underneath a proved one.',
    'A crate cannot declare axioms of its own. It can use axioms from an AnTT library, and verifying a program prints each axiom\'s name and type.',
    'The threat model describes a file per build that lists the axioms it relied on.',
    'In the audit by AI agents, foreign-function handling was one of the three places bugs were found.',
    'Some unsafe-adjacent features are missing altogether: <code>asm!</code>, <code>union</code>, <code>static mut</code> and <code>repr(packed)</code>.'],
  paper=['List every foreign dependency of one service: C libraries, system-call wrappers, crypto. For each, write the one-sentence contract you are assuming today without proof.',
         'Which of those would you least like to see in a list of axioms with your name on the review?'],
  lab=['Build a program from the repository and look at the axioms the build reports. Is the list empty for <code>tests/programs/cat</code>?']),
 9: dict(deep=[
    '<code>lock()</code> and <code>join()</code> need no <code>unwrap()</code>. Dropping a <code>JoinHandle</code> detaches its thread.',
    '<code>Relaxed</code> atomics behave like acquires or releases.',
    '<code>Pin&lt;&amp;mut T&gt;</code> is an alias for <code>&amp;pin mut T</code>, and a struct field marked <code>pin</code> is pinned too.',
    '<code>async</code> closures cannot yet carry clauses or lend out what they capture.',
    'A crate that uses <code>thread_local!</code>, or a static that calls into the library, needs <code>const_eval = True</code> in its Bazel rule.'],
  paper=['Draw the locks of one service you know. Give each a level so that every code path takes them from the highest down. Wherever you cannot, you have found a possible deadlock.',
         'Would that service\'s <code>main</code> be total? If not, what does that cost you here?'],
  lab=['Find a threaded program under <code>tests/</code> and check which kind of mutex it uses, plain or leveled.']),
 10: dict(deep=[
    'The first commands, from the <code>rattle/</code> folder, are on <a href="#lab">the lab page</a>.',
    'Useful rule attributes: <code>proved = False</code> to skip a crate\'s proofs, and <code>o3 = True</code> for an optimised executable.',
    '<code>rattle build --unproved</code> works without Bazel and supports <code>--incremental</code> and <code>--watch</code>.',
    'After editing the compiler or the logic, <code>./bootstrap.sh build/rattle</code> rebuilds from your existing compiler in about 45 minutes. A healthy source build can be silent for an hour.',
    'The tests run unverified programs, so the README says to run them in a sandbox.',
    'Also missing, beyond the four named above: unwind tables, <code>static mut</code>, <code>union</code>, <code>repr(packed)</code>, <code>asm!</code> and <code>include_bytes!</code>.'],
  paper=['Write your team\'s inner loop today, from edit to feedback, with a time for each step. Which Rattle loop would replace each step, and what does each one give up?'],
  lab=['Time three things on your machine: the first <code>bazel run //tests/programs/cat</code>, a second run with no change, and a <code>.dev</code> recheck after a one-line edit.']),
 11: dict(deep=[
    'The skills are in the repository\'s <code>skills/</code> folder and follow the Agent Skills format, so they can be copied into the skills folder of a tool that supports it.',
    'The guide itself says nothing about agents; the premise is in the README.',
    'The threat model lists misleading contracts among its known holes, and the audit by AI agents found bugs in contracts.',
    'Contract legibility is listed in the README as an open question, which is the reviewer\'s problem in one phrase.'],
  paper=['Write a two-line review rule for your team: what an agent may change without review, and what always needs a person.',
         'Take the contract of <code>max</code> from episode 1 and weaken it in English so that a wrong implementation would still pass. That is what a reviewer has to catch.'],
  lab=['Copy the two skills from <code>skills/</code> into your coding tool and ask the model to add a contract to a small function. Review only the contract. Did it say enough?']),
 12: dict(deep=[
    'The README\'s numbers are its own and marked preliminary: the verified zlib decompresses whole files about 1.5 times as fast as libdeflate, and the ray tracer is described as competitive with industry ray tracers on millions of shapes.',
    'The examples in the repository are <code>examples/exprc</code> (a compiler), <code>examples/zlib</code> and <code>examples/ray_tracer</code>.',
    'The optimising back end is itself verified, and the README describes it as competitive with LLVM at O3.',
    'Status, once more: not maintained, not accepting contributions, not security audited, not for production.'],
  paper=['Write a one-page fit note for one component: why correctness matters there, whether the platform fits, how many borders it has, who would read its contracts, and what you would stop doing if this worked.'],
  lab=['Read <code>examples/zlib/README.md</code> and find the example\'s top-level contract. Can you explain it to a colleague in two sentences?',
       'The capstone: prove one small pure function of your own from end to end, such as a checksum or a bounds calculation. Write the contract first.']),
}

# n -> exercises in the playground (site/play/), which checks AnTT, the language of contracts and proofs, in the browser.
# A link's address is play/# and then an example's file name in src/play/examples/, without its number.
PLAY = {
 1: ['Open <a href="play/#first-proof">a first proof</a> and press Check. Then change <code>false</code> to <code>true</code> in <code>flip_true</code> and check again. A refusal like that one is what fails a Rattle build.',
     'Open <a href="play/#off-by-one">a contract that is off by one</a> and check it. Nobody wrote a test, and the checker still names an input at which the claim fails.'],
 3: ['Open <a href="play/#unreachable">a branch that cannot be reached</a>. This is the shape of a proof that code does not panic: the facts on the way to the branch clash. Weaken one as the example suggests, and read the answer.'],
 5: ['Open <a href="play/#bounds">index bounds</a>. Each claim has the shape of a contract: what stands before the last arrow is a <code>requires</code>, and what stands after it is an <code>ensures</code>. Nothing in the file runs.',
     'Open <a href="play/#spec">code against its specification</a>. It proves what the code computes, which is more than proving it safe. Break <code>double</code> as the example suggests, and see what the checker says.'],
 6: ['Open <a href="play/#clamp">a contract with two parts</a>. <code>InRange</code> is a definition of the kind that a crate keeps in <code>specs/</code>, and the two proofs are of the kind that it keeps in <code>proofs/</code>.',
     'Open <a href="play/#vectors">a length in the type</a>. Find why <code>first</code> needs no check, then add the two lines that the example suggests.'],
 7: ['Open <a href="play/#bounds">index bounds</a>. One tactic, <code>omega</code>, settles each goal. Then open <a href="play/#induction">induction</a>, where someone had to write the proof. Which of your own functions would be of which kind?',
     'Open <a href="play/#chain">a proof as a chain of equations</a> and replace one reason with <code>?</code>. The goal that the checker prints is the proof work that is left.'],
 10: ['Open <a href="play/#holes">a hole</a> and check it. The guide says that a build prints what it needs at a <code>?</code>. Here you can see that, then fill the hole.'],
}
