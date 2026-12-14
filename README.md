# MEESA

## Da Gungan Programming Language

> "Mesa jarjar jarjar meesa!" - da programming language where **every single
> syntax token** is a Jar Jar Binks quote or an in-voice pseudo-quote.

MEESA is a small, actually-runnable imperative language built entirely out of
Jar Jar Binks dialogue. Variables, conditionals, loops, arithmetic, functions,
lists, booleans, input and output - all spoken in Gungan.

**MEESA 2.0** adds da big tings: functions with recursion, lists, boolean
operators, a REPL, a test suite, and file utterances.  **MEESA 2.1** adds
string slicing, type queries, a REPL dat echoes bare expressions,
`--format`, and real exit codes.  **MEESA 2.2** rounds out da QoL
audit: program args, for-each loops, protect blocks, list powers,
namespaced includes, `Mesa know`, REPL history, `--lint`, `--phonetic`,
and editor syntax highlighting.  **MEESA 2.3** brings da text-generation
ingredients: string escapes (`\n`, `\t`, `\r`), whole-file reads
(`Mesa hear X from "file"`), and string splitting (`Mesa break apart`) -
which is how da todo-checklist apps in `examples/` got built.
**MEESA 2.4** brings stash-tings (key-value dictionaries), dynamic file
paths, a runtime phoneticizer (`--gungan`), da first `lib/` standard
library, and a browser playground dat runs MEESA wiv zero installs.

```
Da podrace, where da podrace... comments look like dis
Mesa say "Hello World!"
```

Output:

```
Hello World!
```

---

## Da Purity Contract

MEESA enforces **100% token purity**:

- **Every keyword, operator, and structural word** is a Jar Jar Binks quote
  (real, meme, or in-voice filler).
- **No symbols. Ever.** No `()`, no `{}`, no `;`, no `+`. If it isn't in da
  corpus, mesa no understand it.
- **Data passes through**: string literals (`"..."`) and numbas (`123`) are
  *data*, not syntax - dat is da part of da program dat Jar Jar is translating
  for you.
- **Variable names** must be Gungan names (see below). No foreign words.

## Quick Start

Requires only Python 3 (no dependencies).

```
python meesa.py examples/hello_world.mesa   run a program
python meesa.py                             da Gungan REPL
python meesa.py --check FILE                parse-check only (lint)
python meesa.py --trace FILE                run wiv full error dump
python meesa.py --lint FILE                 warn about smelly tings [2.2]
python meesa.py --phonetic FILE             Gungan phoneticizer [2.2]
python meesa.py --gungan FILE               runtime Gungan phoneticizer [2.4]
python meesa.py --version                   show da version
python run_tests.py                         run da test suite
```

Program args ride along after da file [2.2]: `python meesa.py prog.mesa 30
sa-woom` - den `Mesa hear da tings in tings` gets you both, as strings.
Da Gungan way of reading argv.

Da REPL keeps da energy going - blocks keep going until you say `Mesa finish`:

```
Mesa jarjar jarjar meesa!  Da Gungan REPL.
Mesa tink: Mesa keep 5 in wesa
Mesa tink: Mesa say Mesa mek lots wesa wesa
25
```

---

## Da Sacred Utterances

Tier legend:

- **[Q]** - quote from Star Wars / Jar Jar memes (lightly paraphrased; da
  canonical subtitle spellings vary)
- **[U]** - word/phrase he uses throughout da films
- **[P]** - in-voice pseudo-quote (invented filler dat sounds like him)

### Statements

| Utterance | Means | Tier |
|---|---|---|
| `Mesa say X` | print X | [P] |
| `Mesa keep X in Y` | assign X to Y | [P] |
| `Mesa hear Y` | read a line from input into Y | [P] |
| `Mesa tink C ... Mesa finish` | if C ... | [P] |
| `Mesa or else ... Mesa finish` | else ... | [P] |
| `Mesa else tink C ...` | else-if (2.0), inside `Mesa or else` | [P] |
| `Mesa keep mek dis happen C ... Mesa finish` | while C ... | [P] |
| `Mesa zoom zoom N from A to B ... Mesa finish` | for N = A to B (inclusive) ... | [Q]+[P] |
| `Mesa zoom zoom N from A to B by S ...` | counted loop w/ step (2.0) | [Q]+[P] |
| `Mesa zoom zoom N in LIST ... Mesa finish` | for-each over LIST (2.2) | [Q]+[P] |
| `Mesa stop` | break out of da loop (2.0) | [P] |
| `Mesa go on` | continue to next iteration (2.0) | [P] |
| `Mesa mek a fella name wiv p1 p2 ... Mesa finish` | define function (2.0) | [P] |
| `Mesa mek dis X` | return X from function (2.0) | [P] |
| `Mesa call name a b ...` | call function (2.0) | [P] |
| `Mesa sure dat C` | assert C is truthy (2.0) | [P] |
| `Mesa hear from "file.mesa" [as PREFIX]` | run another file; `as PREFIX` namespaces every name inside it (2.2) | [P] |
| `Mesa write X to "file"` | write X to a file (2.0) | [P] |
| `Mesa write X to "file" again` | append instead of overwrite (2.2) | [P] |
| `Mesa hear da tings in Y` | Y = program args, a list (2.2) | [P] |
| `Mesa hear Y from "file"` | Y = da whole file, as one string; path can be any expression (2.4) | [P] |
| `Mesa hear if ... Mesa or else ... Mesa finish` | protect block - on runtime error, run recovery (2.2) | [P] |
| `Mesa know Y` | 1 if Y is defined (variable or fella), else 0 (2.2) | [P] |
| `Mesa remember all in "file"` | dump every variable as reloadable source (2.2) | [P] |
| `Mesa finish` | end of current block | [P] |
| `Da podrace ...` | comment (whole line) | [Q] |

### Arithmetic - verb first!

In MEESA, Mesa do da verb before da tings: `Mesa add 1 2` means `1 + 2`.
There are no parentheses (no symbols!), so prefix form removes da need for
operator-precedence rules entirely - nest verb-phrases to nest operations.

| Utterance | Means | Tier |
|---|---|---|
| `Mesa add A B` | A + B | [P] |
| `Mesa take away A B` | A - B | [P] |
| `Mesa mek lots A B` | A x B | [P] |
| `Mesa split A B` | A / B (float) | [P] |
| `Mesa split clean A B` | A // B (floor div, 2.0) | [P] |
| `Mesa leftover A B` | A mod B | [P] |
| `Mesa mek big A B` | A ** B (2.0) | [P] |
| `Mesa make right X` | abs(X) (2.0) | [P] |
| `Mesa how many tings X` | len(X) - strings & lists (2.0) | [P] |
| `Mesa cut out A to B from C` | slice a string or list (2.1) | [P] |
| `Mesa what kind of X` | "numba" / "string-ting" / "list-ting" (2.1) | [P] |
| `Mesa join A B C ...` | join tings as one string (variadic!) | [P] |
| `Mesa mek numba X` | string -> numba (2.0) | [P] |
| `Mesa break apart S by SEP` | split S into a list of parts (2.3) | [P] |
| `Mesa pick numba A to B` | random int A..B (2.0) | [Q]+[P] |

### Comparisons

| Utterance | Means | Tier |
|---|---|---|
| `A de same as B` | A == B | [P]/[U] |
| `A no de same as B` | A != B | [P] |
| `A less den B` | A < B | [P]/[U] |
| `A more den B` | A > B | [P] |
| `A less den or de same as B` | A <= B | [P] |
| `A more den or de same as B` | A >= B | [P] |

Comparisons evaluate to `1` (true) or `0` (false).

### Booleans (2.0)

| Utterance | Means | Tier |
|---|---|---|
| `A Mesa and den B` | A and B (lazy) | [P] |
| `A Mesa or den B` | A or B (lazy) | [P] |
| `Mesa no X` | not X | [P] |

`0` and empty string/list are falsy; ev'ything else truthy.

### Lists (2.0)

| Utterance | Means | Tier |
|---|---|---|
| `Mesa mek a list of N a b c ...` | list of N tings | [P] |
| `Mesa grab I from L` | L[I] - lists and strings (strings since 2.2) | [P] |
| `Mesa put V in L at I` | L[I] = V | [P] |
| `Mesa push V in L` | L.append(V) | [P] |
| `Mesa how many tings L` | len(L) | [P] |
| `Mesa take last from L` | remove & return last ting (2.2) | [P] |
| `Mesa take at I from L` | remove & return L[I] (2.2) | [P] |
| `Mesa find X in L` | first index of X in L, or -1 (2.2) | [P] |
| `Mesa line up L` | sorted copy of L (2.2) | [P] |

### Stash-tings (2.4)

A stash is da key-value dictionary - {king: boss, queen: padme}:

| Utterance | Means | Tier |
|---|---|---|
| `Mesa mek a stash` | empty stash | [P] |
| `Mesa mek a stash wiv K1 V1 K2 V2 ...` | stash wiv pairs | [P] |
| `Mesa grab K from S` | S[K] - stash key lookup | [P] |
| `Mesa put V in S at K` | S[K] = V | [P] |
| `Mesa forget K from S` | remove key K | [P] |
| `Mesa know K in S` | 1 if K in stash, else 0 | [P] |
| `Mesa how many tings S` | number of keys | [P] |
| `Mesa zoom zoom K in S` | for-each over keys | [P] |
| `Mesa what kind of S` | "stash-ting" | [P] |

Empty stash is falsy (`Mesa tink S` false when empty), same as empty
list.  Stashes nest: `Mesa grab "king" from Mesa grab "meta" from S`.

### Functions (2.0)

| Utterance | Means | Tier |
|---|---|---|
| `Mesa mek a fella name wiv a b` | def name(a, b) | [P] |
| `Mesa mek dis X` | return X | [P] |
| `Mesa call name a b` | name(a, b) | [P] |

Functions live at da top level only. Call arguments are **atoms** - numbas,
strings, or names - on da same line as `Mesa call`; to pass a computed ting,
keep it in a variable first (da Gungan way). Recursion works: see
`tests/08_fib.mesa`.

### Grammar particles

`in`, `to`, `from` - ordinary words Jar Jar uses inda da films [U]. Dat is da
entire English skeleton of da language.

---

## Da Gungan Names

Variable names must come from dis list (case doesn't matter - da Gungans no do
case):

`Yousa, Wesa, Zoom, Binks, Gungan, Gunga, Otoh, Dooting, Jar, Jarjar, Fella,
Dings, Tings, Watto, Masa, Boss, King, Queen, Padme, Naboo` - plus, from
2.2: `Acklay, Ackla, Hobbie, Runa, Kitwista, Sala`.  Namespaced names
(`prefix_name`, created by `Mesa hear from ... as PREFIX`) count as Gungan
names too.

Want more? Extend `NAMEABLE` inda `meesa.py` - da Gungans are generous.

---

## Language Tour

### Comments

A line dat starts wiv `Da podrace` is a comment. Da Gungans ramble; da
interpreter no.

### Variables & assignment

```
Mesa keep "Mesa" in Yousa
Mesa keep 42 in Binks
```

### Numbas & string-tings

Numbas are integers or floats. Strings use `"..."`, wiv `\"` and `\\` escapes.
Dat is all da data dat is no syntax, so it passes through untranslated - even
Jar Jar gotta say "Hello World!" sometimes.

### Arithmetic (da Gungan way)

Verb first, den two tings:

```
Mesa say Mesa add 1 2          -> 3
Mesa say Mesa take away 10 3   -> 7
Mesa say Mesa mek lots 6 7     -> 42
Mesa say Mesa leftover 10 3    -> 1
```

Want a different order? Nest verb-phrases, or use a temporary variable - one
ting at a time, dat is da Gungan way:

```
Mesa say Mesa add 1 Mesa mek lots 2 3   -> 7    (1 + (2*3))
Mesa say Mesa mek lots Mesa add 2 3 4   -> 20   ((2+3)*4)
```

### Conditionals

```
Mesa tink Mesa leftover Zoom 3 de same as 0
    Mesa say "Fizz"
Mesa or else
    Mesa say "Buzz"
Mesa finish
```

### Loops

Counted loop (`Mesa zoom zoom` - after da podrace):

```
Mesa zoom zoom Zoom from 1 to 5
    Mesa say Zoom
Mesa finish
```

While loop:

```
Mesa keep 5 in Fella
Mesa keep mek dis happen Fella more den 0
    Mesa say Fella
    Mesa keep Mesa take away Fella 1 in Fella
Mesa finish
```

### Input & Output Files (2.0)

```
Mesa hear Yousa
```

Reads one line from stdin into `Yousa`. (If input is done, mesa get an empty
string - Gungans no ask twice.)

```
Mesa write "Sa-woom!" to "otoh_greeting.txt"
Mesa hear from "other_program.mesa"
```

`Mesa hear from` runs another .mesa file right there (its `Mesa mek a fella`
definitions join da program too). Paths are relative to where you run meesa
from.  Includes are **textual**: da file runs in da same shared namespace,
so its variables and fella-definitions join yours directly.  If both da lib
and your program set da same name, **last write wins** - whoever runs later
speaks loudest.  `tests/12_includes.mesa` pins dis down.

**Namespaced includes (2.2):** say `Mesa hear from "lib.mesa" as otoh` and
every variable and fella inside lib.mesa gets an `otoh_` prefix - two
libraries never fight over names.  Plain `Mesa hear from` stays textual and
shared.  And `Mesa write X to "file" again` appends instead of overwriting.

### Functions (2.0)

```
Mesa mek a fella jarjar wiv fella
    Mesa tink fella less den 2
        Mesa mek dis fella
    Mesa finish
    Mesa mek dis Mesa add fella 1
Mesa finish

Mesa keep 5 in dings
Mesa say Mesa call jarjar dings
```

Function names are single Gungan names. Arguments are atoms on da same line -
for computed arguments, keep dem in a variable first. Recursion works:
`tests/08_fib.mesa` is da classic.

### Scoping rules (2.1 - pinned by tests)

- Function parameters are **local** to da fella: a fella **cannot see**
  da globals.  Want data in?  Pass it as an argument.  Want data out?
  `Mesa mek dis` it.
- Variables created inside a fella never leak out.
- Fella-s live in one shared namespace: dem can call each other, and
  themselves (recursion works).
- `tests/11_scoping.mesa` pins every rule above.

### Lists (2.0)

```
Mesa keep Mesa mek a list of 3 "one" "two" "tree" in tings
Mesa say Mesa how many tings tings      -> 3
Mesa say Mesa grab 1 from tings         -> two
Mesa push "four" in tings
Mesa put "FOUR" in tings at 1
```

### Booleans & loop control (2.0)

```
Mesa tink wesa more den 5 Mesa and den binks more den 0
    Mesa say "booleans good"
Mesa finish

Mesa zoom zoom fella from 0 to 20 by 2
    Mesa tink Mesa leftover fella 3
        Mesa go on          <- skip dis round
    Mesa finish
    Mesa tink fella more den 10
        Mesa stop           <- leave da loop
    Mesa finish
```

### Strings & types (2.1)

```
Mesa keep "naboo" in gunga
Mesa say Mesa join "sa-woom " gunga          -> sa-woom naboo
Mesa say Mesa how many tings gunga           -> 5
Mesa say Mesa cut out 1 to 4 from gunga      -> abo
Mesa say Mesa what kind of gunga             -> string-ting
Mesa say Mesa what kind of 5                 -> numba
```

`Mesa cut out` slices like Python: `A` inclusive, `B` exclusive, negative
indices count from da end, out-of-bounds clamps da gentle Gungan way.
It works on lists too: `Mesa cut out 1 to 3 from tings`.

### Else-if chains (2.0)

```
Mesa tink wesa de same as 1
    Mesa say "one"
Mesa or else
    Mesa else tink wesa de same as 2
        Mesa say "two"
    Mesa else tink wesa more den 5
        Mesa say "big numba"
Mesa or else
    Mesa say "default branch"
Mesa finish
```

Old-school nested `Mesa tink` / `Mesa or else` still works too - da sugar is
just faster to say.

### 2.2 tings: for-each, protect, list powers, args (2.2)

Program args arrive as a list of strings:

```
da podrace run wiv: python meesa.py prog.mesa 10 20
Mesa hear da tings in tings
Mesa say Mesa how many tings tings
Mesa say Mesa grab 0 from tings
```

For-each loops walk a list:

```
Mesa zoom zoom binks in tings
    Mesa say binks
Mesa finish
```

Protect blocks catch runtime errors - `Mesa hear if` runs da body, and if
it screeches, `Mesa or else` runs da recovery instead:

```
Mesa hear if
    Mesa keep Mesa grab 9 from tings in dooting
Mesa or else
    Mesa say "Exsceezme! Mesa handle dat!"
Mesa finish
```

List powers: `Mesa take last from L` pops da end, `Mesa take at I from L`
pops at an index, `Mesa find X in L` gives da first index of X (or -1),
`Mesa line up L` gives a sorted copy.  And `Mesa know Y` asks if Y is
defined (1) or not (0) - works for fella-definitions too.

### 2.3 tings: escapes, file reads, string splitting (2.3)

String-tings know da escape tings: `\n` (newline), `\t` (tab), `\r`
(carriage return), `\"` and `\\` - same rules as da web-tings yousa know:

```
Mesa say "line one\nline two"
```

`Mesa hear Y from "file"` reads a whole file into Y as one string (no
quotes needed inside - it's da file, boss!):

```
Mesa hear Dings from "todo.txt"
```

`Mesa break apart S by SEP` splits a string-ting into a list - pairs wiv
file reads for line-by-line tings:

```
Mesa keep Mesa break apart Dings by "\n" in otoh
Mesa zoom zoom dings in otoh
    Mesa say dings
Mesa finish
```

Together, dese three tings make MEESA able to compile tings - which is
exactly what da todo-checklist apps in `examples/` do (next section).

### 2.4 tings: stash-tings, dynamic paths, --gungan, lib/, playground (2.4)

Stash-tings are da dictionary ting - keys an values, grab/put/forget:

```
Mesa keep Mesa mek a stash wiv "king" "boss" "queen" "padme" in wesa
Mesa put "sala" in wesa at "king"
Mesa say Mesa grab "queen" from wesa      " padme"
Mesa say Mesa know "king" in wesa         " 1
Mesa forget "king" from wesa
Mesa zoom zoom k in wesa
    Mesa say k
Mesa finish
```

`Mesa hear X from PATH` now takes any expression - a Gungan name, a
join, a stash grab - not just a literal string-ting:

```
Mesa hear da tings in wesa                  " program args
Mesa hear Dings from Mesa grab 0 from wesa " da first arg is da path
```

`--gungan` makes every `Mesa say` come out Gungan-flavored at runtime -
not source-level like `--phonetic`, but spoken while da program runs:

```
$ python meesa.py --gungan examples/hello_world.mesa
Yousaesa mesa fella!
```

`lib/` ships da first standard library - four modules, namespaced
includes included:

| Module | Prefix idea | Tings |
|---|---|---|
| `lib/gungan_math.mesa` | abs, max, min, gcd, fact, fib, sign, even, clamp, pow, average | numba dooting |
| `lib/gungan_strings.mesa` | rev, rep, lines, first, last, count, palind | string-ting powers |
| `lib/gungan_stash.mesa` | keys, vals, merge, has | stash helpers |
| `lib/gungan_io.mesa` | show (numbered), lines (non-empty file lines) | io helpers |

And `examples/playground_web.mesa` compiles a zero-install browser
playground (`playground.html`): a MEESA-subset interpreter written in
JavaScript, wiv live editing, example programs, error reporting, and an
infinite-loop step guard.  Yousaesa - da Gungans go to da web!

### Da Gungan Way - design notes

- **One statement per line.** Indentation is cosmetic; blocks are closed by
  `Mesa finish`.
- **Case doesn't matter.** `MESA SAY` = `mesa say`.
- **No symbols.** MEESA is 100% Jar Jar.
- **Prefix arithmetic.** Verb first, no precedence rules to learn.
- **Gungan names only** for variables.

---

## Da REPL (2.2)

Run wiv no file and mesa open da interactive REPL:

```
$ python meesa.py
Mesa tink: Mesa keep 42 in wesa
Mesa tink: Mesa add 1 1
2
Mesa tink: Mesa join "zoom " wesa
zoom 42
```

Bare expressions echo back (no `Mesa say` needed), blocks span multiple
lines, and a typo never kills da session - mesa show da error an' keep
tinkin'.  Preload a file wiv `--repl FILE` to tink inside its namespace.

**History (2.2):** every line you tink gets saved to `.mesa_history` (last
200 lines) - up/down arrows walk back through it, even in a fresh session.

**Sessions (2.2):** `Mesa remember all in "session.mesa"` dumps every
variable as reloadable `Mesa keep` source; `python meesa.py --repl
session.mesa` picks da world back up where you left it.

| Flag | What it does |
|---|---|
| `--repl [FILE]` | REPL, optionally preloaded wiv FILE first; extra args go to da program (2.2) |
| `--check FILE` | parse-check only, no run |
| `--trace FILE` | full traceback + AST dump on error |
| `--format FILE` | pretty-print to stdout (trailing whitespace gone, blank-line runs collapsed, indentation sacred - never touched) |
| `--lint FILE` | warn about smelly tings: trailing whitespace, tabs in indentation, long lines (2.2) |
| `--phonetic FILE` | Gungan phoneticizer - da sound of da language, written down (2.2) |
| `--version` | da version |

---

## Editor Support (2.2)

`.mesa` files light up in any editor dat speaks TextMate grammars:

- **VS Code:** copy `editor/vscode/` into your extensions folder, or open
  that folder and press F5 (Extension Host).  Highlights utterances,
  strings, numbas, comments, and Gungan names.
- **Portable grammar:** `editor/meesa.tmLanguage.json` - drop it wherever
  your editor keeps TextMate grammars.

---

## Error Messages

Mesa speak Gungan even when ting go wrong - wiv da line number, da
offending source line, and da interpreter version, cause dat help:

```
MesaError: line 7: Mesa tink dat no numba! string-ting no good for dat!   [MEESA 2.1.0]
  da line: Mesa say Mesa add "sa-woom" 1
```

| Message | Means |
|---|---|
| `Mesa no understand dis!` | syntax error |
| `Mesa no know da name 'X'!` | X no a Gungan name, or unknown variable |
| `Mesa no can split by zero! Yousa bad!` | division by zero |
| `Mesa no find da 'Mesa finish'!` | unclosed block |
| `Mesa tink dat no numba!` | arithmetic on a string |
| `Mesa no can compare numba to string-ting!` | mixed-type ordering |
| `Inside da included file 'X': ...` | error in a `Mesa hear from` file |

Want even more? Run wiv `--trace` for da full Python traceback and da parsed
AST dump.

### Exit codes (2.1)

| Code | Means |
|---|---|
| 0 | all good - zoom zoom |
| 1 | runtime error (bad numba, grab past da end, ...) |
| 2 | usage error (bad flag, file not found, ...) |
| 3 | parse error (syntax, unknown utterance, ...) |
| 4 | `Mesa sure dat` failed |

---

## Sample Programs

| File | What it does |
|---|---|
| `examples/hello_world.mesa` | da classic |
| `examples/arithmetic.mesa` | numba ting showcase |
| `examples/countdown.mesa` | while-loop countdown |
| `examples/fizzbuzz.mesa` | da classic challenge |
| `examples/fibonacci.mesa` | da first 10 Fibonacci numbas |
| `examples/talk.mesa` | converse wiv da Gungans (uses input) |
| `examples/turing_machine.mesa` | a real Turing machine, runnin' in MEESA |
| `examples/counter_machine.mesa` | Minsky counter machine + unbounded search |
| `examples/features_tour.mesa` | da whole feature tour (2.0 → 2.3) |
| `examples/todo.mesa` | interactive todo checklist - pure MESA, saves to todo.txt |
| `examples/todo_web.mesa` | compiles da checklist into a standalone web app (todo_web.html) |
| `lib/gungan_math.mesa` | standard library: numba dooting (abs/gcd/fib/pow/...) |
| `lib/gungan_strings.mesa` | standard library: string-ting powers (rev/rep/palind/...) |
| `lib/gungan_stash.mesa` | standard library: stash helpers (keys/vals/merge/has) |
| `lib/gungan_io.mesa` | standard library: io helpers (show/lines) |
| `examples/playground_web.mesa` | compiles da browser playground (playground.html) |

Run any of dem wiv:

```
python meesa.py examples/hello_world.mesa
```

### Da Test Suite (2.0)

`tests/` hold .mesa cases wiv `.expected` outputs; `run_tests.py` runs dem
all plus a smoke check of every example:

```
python run_tests.py
PASS  01_hello.mesa
...
29/29 passed - zoom zoom!
```

---

## Da Turing-Complete Proof

Yousa ask how meesa know MEESA complete?  Mesa tink: dis language
contain a machine dat no machine can beat.

### Da Ingredients

| Turing-complete ingredient | Da MEESA utterance |
|---|---|
| Unbounded counters | numba variables (arbitrary-precision - no limit!) |
| Increment a counter | `Mesa keep Mesa add r 1 in r` |
| Decrement a counter | `Mesa keep Mesa take away r 1 in r` |
| Test for zero | `r de same as 0` |
| Branching | `Mesa tink` / `Mesa or else` |
| Unbounded iteration | `Mesa keep mek dis happen` ... `Mesa finish` |

### Da Theorem

**MEESA is Turing-complete.**

Proof (constructive, three steps):

1. **Any Turing machine compiles to a 2-counter Minsky machine.**
   Standard result (Minsky, 1961): two unbounded counters plus
   zero-testing and conditional jumps can simulate any TM - da tape
   gets encoded into da counters, da control state into da instruction
   sequence.

2. **Any Minsky machine compiles to MEESA.**  Given a machine with
   instructions I_1 ... I_m, generate this MEESA program:
   - each counter `c` becomes a MEESA numba variable (unbounded numbas
     = unbounded counters)
   - `INC c` becomes `Mesa keep Mesa add c 1 in c`
   - `DEC c` becomes `Mesa keep Mesa take away c 1 in c`
   - control flow: a program-counter variable `binks`, an outer loop
     `Mesa keep mek dis happen binks more den 0` (run until HALT), and
     inside it a dispatch chain of nested `Mesa tink binks de same as K`
     arms - one arm per instruction - where each arm performs that
     instruction's counter updates and sets `binks` to the next
     instruction number (zero-test arms branch on `c de same as 0`).

   Because da machine is finite, da dispatch chain is finite MEESA
   text.  Because da counters are unbounded, da loop may run for
   arbitrarily many steps.

3. **Therefore any TM computation can be reproduced by some finite
   MEESA program** that runs it for unbounded time on unbounded data.
   Steps 1 + 2 give the translation.  Q.E.D. - da Gungan prove am!

### Da Honest Fine Print

- Unbounded numbas are essential.  Fixed-width integers would make
  MEESA only as powerful as a finite automaton wiv a big alphabet -
  no good.  MEESA numbas grow like da Gungans' excuses: forever.
- `Mesa split` yields floats; keep numbas under 2^53 for exactness.
  (Da proof itself needs only add, take away, mek lots, and
  comparisons - all exact integers.)

### Da Empirical Evidence (no faith required)

- `examples/turing_machine.mesa` - a real Turing machine running in
  MEESA: da tape is ONE unbounded integer (each decimal digit one
  cell), da head position is a power-of-10 variable `wesa`, and da
  states are 0 (computing) / 1 (halted).  Da transition table: read
  symbol s under da head - if s = 9, write 0 and move head up; else
  write s+1 and halt.  Dat is carry-propagating addition.  Verified
  live: 199 -> 200, 999 -> 1000, 9 -> 10, 0 -> 1.
- `examples/counter_machine.mesa` - a Minsky-style counter machine in
  MEESA: factorial of 10 (= 3628800), plus an unbounded mu-search
  (smallest numba whose square exceeds 1 trillion = 1000001).

---

## Future utterances (not yet in da language)

2.0 shipped: functions (`Mesa mek a fella` / `Mesa call` / `Mesa mek dis`),
break / continue (`Mesa stop` / `Mesa go on`), lists, booleans, floor div,
REPL, test suite, file utterances.  2.1 shipped: `Mesa cut out` slicing,
`Mesa what kind`, REPL expression echo + `--repl FILE` preloading,
`--format`, real exit codes.  2.2 shipped: program args
(`Mesa hear da tings`), for-each (`Mesa zoom zoom N in LIST`), protect
blocks (`Mesa hear if` / `Mesa or else`), list powers (`Mesa take last
from` / `Mesa take at` / `Mesa find` / `Mesa line up`), string indexing,
namespaced includes (`as PREFIX`), `Mesa know`, append writes,
`Mesa remember all in`, REPL history, `--lint`, `--phonetic`, and editor
highlighting.  2.3 shipped: string escapes (`\n` `\t` `\r` `\"` `\\`),
whole-file reads (`Mesa hear Y from "file"`), and string splitting
(`Mesa break apart S by SEP`).  2.4 shipped: stash-tings (dictionaries -
`Mesa mek a stash`, grab/put/forget/know-in, foreach over keys), dynamic
file paths (`Mesa hear X from ANY-EXPRESSION`), `--gungan` runtime
phoneticizer, da first `lib/` standard library, da browser playground
(`examples/playground_web.mesa`), and a faster interpreter core (fast
numeric dispatch, sentinel env lookups).  Still on da wish list:

- Unused-variable detection beyond --lint
- More standard library tings (string case, math roots, date-tings?)
- Web playground: debugging step-through, local-storage save slots

## Honesty Corner

MEESA is a meme language, no scholarly one. Lines marked **[Q]** are widely
recognized Jar Jar dialogue (from da films or memes), sometimes lightly
paraphrased - canonical subtitle spellings vary. Lines marked **[P]** are
invented filler dat sounds like him, per da design brief ("prioritize real
quotes but allow reasonable filler"). No Jar Jar was harmed in da making of
dis language.

Meesa say: happy coding. *Zoom zoom.*
