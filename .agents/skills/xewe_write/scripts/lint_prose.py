#!/usr/bin/env python3
"""Flag sentence features that make prose harder for a person to read.

Every check is a heuristic built from regular expressions and the word lists in
lexicons/. It uses only the standard library. A flag is a place to look, not a
verdict: ../references/FEATURES.md says when a flagged sentence should stay.

Usage:
  lint_prose.py [options] [FILE ...]    reads stdin when no file is given
  lint_prose.py --explain               lists each check and its false-positive risk
  lint_prose.py --selftest              runs the built-in cases and the fixtures

Text is skipped inside fenced and inline code (unless --no-ignore-code), inside
double quotes (unless --keep-quotes), in table columns headed Before, Example or
Tell, in YAML front matter, on lines that carry <!-- lint-skip -->, and between
<!-- lint-off --> and <!-- lint-on -->.
"""
import argparse
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LEXDIR = os.path.join(HERE, "lexicons")
FIXDIR = os.path.join(os.path.dirname(HERE), "evals", "fixtures")

# name: (what it flags, false-positive risk)
FEATURES = {
    "DASH": ("an em dash, an en dash outside a number range, or a spaced double hyphen",
             "low; a spaced single hyphen in maths or a range like 'a - b' is also flagged"),
    "TELL": ("a phrase from lexicons/tells.txt that readers recognise as machine prose",
             "medium; words like 'honestly' and 'quietly' are normal in some sentences"),
    "ANIMATE": ("a verb that needs a person (swallow, bite, want, promise) after a thing as subject",
                "medium; 'it' and 'this' may refer to a person, and some idioms are normal"),
    "DENOMINAL": ("a noun used as a verb ('calendar it', 'feature-flag this')",
                  "low, with low recall; only listed nouns and hyphenated words are checked"),
    "NOUN_STACK": ("three or more nouns in a row, counting the parts of hyphenated words",
                   "high; a verb or adjective that is missing from the word lists looks like a noun"),
    "DROPPED_THAT": ("a clause after 'found', 'shows', 'sure' and similar, or an object relative, without 'that'",
                     "medium; short clauses often read fine without 'that'"),
    "LONG_SENTENCE": ("a sentence longer than --long words (default 25)",
                      "low as a count; a long list sentence can still read well"),
    "FAR_VERB": ("more than --far words (default 12) before the first finite verb",
                 "medium; the finite-verb guess is crude and misses verbs not in the lists"),
    "TELEGRAPHIC": ("a prose sentence with no verb, or one that opens with a bare past tense ('Fixed the bug')",
                    "medium; headings, table cells and list items without verbs are not checked for the first case"),
    "RARE_PAIR": ("two adjacent words that are both rare, when the wordfreq package is importable",
                  "high; this checks single-word frequency, not real bigram counts"),
}
ALL = list(FEATURES)

SKIP_COLUMNS = {"before", "example", "examples", "tell", "tells", "flagged", "ai text"}

# ---------------------------------------------------------------- word lists


def _lines(name):
    out = []
    with open(os.path.join(LEXDIR, name), encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                out.append(line)
    return out


def _words(name):
    return {w.lower() for line in _lines(name) for w in line.split()}


def _s(base):
    if re.search(r"(s|x|z|ch|sh|o)$", base):
        return base + "es"
    if re.search(r"[^aeiou]y$", base):
        return base[:-1] + "ies"
    return base + "s"


def _ed(base):
    out = set()
    if base.endswith("e"):
        out.add(base + "d")
    elif re.search(r"[^aeiou]y$", base):
        out.add(base[:-1] + "ied")
    else:
        out.add(base + "ed")
    if re.search(r"[^aeiou][aeiou][bdgklmnprt]$", base):
        out.add(base + base[-1] + "ed")
    return out


def _ing(base):
    out = set()
    if base.endswith("ie"):
        out.add(base[:-2] + "ying")
    elif base.endswith("e") and not base.endswith(("ee", "ye", "oe")) and base != "be":
        out.add(base[:-1] + "ing")
    else:
        out.add(base + "ing")
    if re.search(r"[^aeiou][aeiou][bdgklmnprt]$", base):
        out.add(base + base[-1] + "ing")
    return out


NOFORM = frozenset()
FORMS = {}    # form -> set of kinds: base, s, ed, ing
BASE_OF = {}  # form -> base


def _add(form, kind, base):
    FORMS.setdefault(form, set()).add(kind)
    BASE_OF.setdefault(form, base)


def _build_forms(bases, irregular):
    for b in bases:
        _add(b, "base", b)
        _add(_s(b), "s", b)
        for f in _ed(b):
            _add(f, "ed", b)
        for f in _ing(b):
            _add(f, "ing", b)
    for line in irregular:
        base, past, pp = line.split()
        for f in (past, pp):
            FORMS.get(f, set()).discard("ed")
            _add(f, "past", base)
        # remove regular forms that do not exist for irregular verbs
        for wrong in _ed(base):
            if wrong in FORMS and wrong not in (past, pp):
                FORMS[wrong].discard("ed")
                if not FORMS[wrong]:
                    del FORMS[wrong]


def load_lexicons():
    lex = {}
    verbs = _words("verbs.txt")
    animate = _words("animate_verbs.txt")
    irregular = _lines("irregular.txt")
    for line in irregular:
        verbs.add(line.split()[0])
    verbs |= animate
    comp = {}
    for line in _lines("complement.txt"):
        kind, word = line.split()
        comp[word] = kind
        if kind == "obj" or word in verbs:
            verbs.add(word)
    _build_forms(verbs, irregular)
    allow_verbs, allow_pairs = set(), set()
    for line in _lines("personification_allow.txt"):
        parts = line.lower().split()
        if len(parts) == 1:
            allow_verbs.add(parts[0])
        else:
            allow_pairs.add(tuple(parts[:2]))
    lex["animate"] = animate - allow_verbs
    lex["allow_pairs"] = allow_pairs
    lex["comp"] = comp
    lex["persons"] = _words("persons.txt")
    lex["den_suspect"] = _words("denominal_suspect.txt")
    lex["den_allow"] = _words("denominal_allow.txt")
    lex["adjectives"] = _words("adjectives.txt")
    lex["noun_exc"] = _words("noun_exceptions.txt")
    allow = [" ".join(line.lower().split()) for line in _lines("stack_allow.txt")]
    lex["stack_allow"] = {a for a in allow if " " in a}
    lex["stack_one"] = {a for a in allow if " " not in a}
    tells = []
    for line in _lines("tells.txt"):
        parts = [p.strip() for p in line.split("|")]
        tells.append((parts[0].lower(), parts[1], parts[2] if len(parts) > 2 else ""))
    tells.sort(key=lambda t: -len(t[0]))
    lex["tells"] = {t[0]: t for t in tells}
    pat = "|".join(re.escape(t[0]).replace(r"\ ", r"\s+").replace("'", "['’]") for t in tells)
    lex["tell_re"] = re.compile(r"(?<![\w-])(?:%s)(?![\w-])" % pat, re.I)
    return lex


LEX = None

DETS = set("a an the this that these those my your our their its his her each every no some any all both another".split())
REL_DETS = set("the a an this these those my your our their its his her".split())
SUBJ_PRON = set("i you he she we they it who".split())
OBJ_WORDS = set("it this that them these those the a an my your our his her their its".split())
MODALS = set("will would can could shall should may might must do does did don't doesn't didn't won't can't cannot couldn't wouldn't shouldn't".split())
BE = set("is are was were am be been being isn't aren't wasn't weren't".split())
AUX = set("is are was were am has have had does do did isn't aren't wasn't weren't hasn't haven't hadn't".split())
PREPS = set("""in on at by for with from to of as into onto over under about after before between through
during against among within without across per via upon around along behind beyond toward towards near
like unlike despite except since until""".split())
SUBORD = set("when if while because although though unless once whenever whether where after before since until".split())
ADVERBS = set("just also still often never always already even only then now simply quietly silently actually really not usually sometimes rarely later back away forward together apart ahead soon sooner earlier instead anyway again further farther rather quite almost nearly well maybe perhaps otherwise alone elsewhere everywhere somewhere anywhere below above inside outside online offline today tonight meanwhile hence thus therefore however indeed overall aside twice".split())
ING_NOUNS = set("string strings thing things spring ceiling building meeting morning evening setting settings wiring padding king ring wing nothing something anything everything during".split())
VERB_NOT_NOUN = set("come go make take give get need seem become keep let mean find say know think want include contain allow require provide cause tell ask happen".split())
CAUSATIVE = {"make", "let", "help", "have", "see", "watch", "hear"}
INTRANS = set("exist seem appear happen occur remain matter succeed fail belong depend differ vary stay wait exit crash hang finish arrive proceed persist work rely emerge".split())
INDEFINITE = set("everything anything something nothing everyone anyone someone nobody all none".split())
IMPERATIVE_LEAD = set("so then and or please just now yes first also always never simply instead finally next but".split())
OBJ_PRON = set("them these those all both some many most few none others us".split())
CLOSED = (DETS | SUBJ_PRON | MODALS | BE | AUX | PREPS | SUBORD | set("""
either neither one other such what which whom whose me him us them myself yourself itself themselves
ourselves be been being shall and or but nor yet so than then not also only just very too more most
less least much many few there here now how why up down out off again once never always often still
already even yes please thanks etc vs ie eg else ever instead let let's et al""".split()))
TIME_WORDS = set("week day year month time night morning evening today yesterday tomorrow moment now then default case practice general short fact turn end result way point".split())
DITRANS = set("tell told tells telling show showed shows shown warn warned warns remind reminded reminds convince convinced promise promised ask asked asks teach taught give gave gives".split())
BEHAVIOUR = set("fails failed exits exited returns returned ignores ignored drops dropped skips skipped continues succeeds discards falls fall fail exit return ignore drop skip continue succeed discard".split())
CONTRACTION_FINITE = re.compile(r"^(?:i|you|we|they|he|she|it|that|there|here|what|who|where|let)['’](?:s|re|ve|ll|d|m)$|n['’]t$|['’](?:re|ve|ll|d|m)$", re.I)
ADJ_SUFFIX = ("ous", "ful", "less", "able", "ible", "ive", "ic", "al", "ary")
PREFIXES = set("re pre co de un non self multi sub over under out cross double spot cherry hard soft force fast dry back up down fine well semi anti post inter".split())
ED_ADJ = set("supported related limited detailed advanced based used required expected needed recommended deprecated unsupported untested reserved preferred selected combined mixed named".split())
ED_NOT_VERB = set("need speed seed feed bed red shed embed hundred indeed bleed breed proceed exceed succeed".split())
NUM_RE = re.compile(r"^\d")


class Tok:
    __slots__ = ("text", "low", "start", "end", "gap")

    def __init__(self, text, start, end, gap):
        self.text, self.low, self.start, self.end, self.gap = text, text.lower(), start, end, gap


TOKEN_RE = re.compile(r"§|¤|[A-Za-z][A-Za-z0-9_]*(?:['’][A-Za-z]+)?(?:-[A-Za-z0-9_]+)*|\d[\d.,:%]*(?:['’]s)?[A-Za-z]*")
HARD_GAP = re.compile(r"[,;:()\[\]—–/\"“”.!?|]| - | -- ")


def tokenize(text, base=0):
    toks, last = [], 0
    for m in TOKEN_RE.finditer(text):
        toks.append(Tok(m.group(0), base + m.start(), base + m.end(), text[last:m.start()]))
        last = m.end()
    return toks


# ------------------------------------------------------------ word classes


def is_adverb(w):
    return w in ADVERBS or (w.endswith("ly") and len(w) > 4 and w not in ("only", "family", "supply", "reply", "apply", "assembly", "rely"))


def is_adj(w):
    if w in LEX["adjectives"]:
        return True
    if w in LEX["noun_exc"]:
        return False
    return len(w) > 4 and w.endswith(ADJ_SUFFIX)


def is_number(w):
    return bool(NUM_RE.match(w)) or w in ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "hundred", "thousand", "zero")


def possessive(w):
    return re.search(r"['’]s$", w) and not CONTRACTION_FINITE.match(w)


def noun_part(w):
    """True when a lowercase word could be a noun in a compound."""
    if not w or w in ("§", "¤") or w in CLOSED or is_number(w) or is_adj(w) or is_adverb(w):
        return False
    if "'" in w or "’" in w:
        return bool(possessive(w))
    k = FORMS.get(w, NOFORM)
    if "past" in k or "ed" in k:
        return False
    if w.endswith("ed") and len(w) > 4 and w not in ED_NOT_VERB:
        return False
    return w.isalpha() or "_" not in w


def finite(toks, i):
    """Generous guess at whether token i is a finite verb."""
    w = toks[i].low
    if w in AUX or w in MODALS or w in ("am",):
        return True
    if "'" in w or "’" in w:
        return bool(CONTRACTION_FINITE.match(w))
    prev = toks[i - 1].low if i > 0 else None
    k = FORMS.get(w, NOFORM)
    if prev in ("that", "this", "these", "those", "which", "who") and k & {"s", "ed", "past"}:
        return True
    if prev in DETS or prev == "to":
        return False
    if prev and "-" in prev and prev.endswith(("ed", "ing")):
        return False
    k = FORMS.get(w, NOFORM)
    if i > 0 and prev is not None and (prev in PREPS or is_adj(prev) or is_number(prev)):
        if "past" not in k:
            return False
    if i == 0 and "base" in k:
        return True
    if "s" in k or "past" in k or "ed" in k:
        return i > 0
    if "base" in k:
        if i == 0:
            return True
        j = i - 1
        while j > 0 and is_adverb(toks[j].low) and toks[j].low not in IMPERATIVE_LEAD:
            j -= 1
        if j < i - 1:
            prev = toks[j].low
        if prev in SUBJ_PRON or prev in MODALS or prev in OBJ_PRON or prev in IMPERATIVE_LEAD or toks[i - 1].text == "§":
            return True
        if HARD_GAP.search(toks[i].gap) and "," in toks[i].gap:
            return True
        nxt = toks[i + 1].low if i + 1 < len(toks) else None
        if nxt and (nxt in OBJ_WORDS or is_adj(nxt)) and noun_part(prev or "") and not HARD_GAP.search(toks[i + 1].gap):
            return True
        if prev and prev.endswith("s") and not prev.endswith("ss") and noun_part(prev) and "s" not in FORMS.get(prev, NOFORM):
            return True
        return False
    if i == 0:
        return False
    nxt = toks[i + 1].low if i + 1 < len(toks) else None
    if (not k and prev and prev.endswith("s") and not prev.endswith("ss") and noun_part(prev)
            and nxt in OBJ_WORDS and w.isalpha() and not is_adj(w)):
        return True
    if w.endswith("ed") and len(w) > 4 and w not in ED_NOT_VERB:
        return True
    if (w.endswith("s") and not w.endswith(("ss", "us", "is", "ics")) and len(w) > 3
            and prev is not None and (prev not in CLOSED or prev in ("it", "this", "that", "which", "who"))
            and not (prev.endswith("s") and not prev.endswith("ss"))):
        return True
    return False


# ------------------------------------------------------------------ parser


class Unit:
    """A run of text that is linted as a whole: a paragraph, list item, cell or heading."""

    keep_quotes = False

    def __init__(self, kind, header=""):
        self.kind, self.header = kind, header
        self.parts = []  # (lineno, col, text)

    def add(self, lineno, col, text):
        self.parts.append((lineno, col, text))

    def build(self):
        chars, where = [], []
        for n, (lineno, col, text) in enumerate(self.parts):
            if n:
                chars.append(" ")
                where.append(where[-1] if where else (lineno, col))
            chars.append(text)
            where.extend((lineno, col + j) for j in range(len(text)))
        self.text = "".join(chars)
        if not self.keep_quotes:
            self.text = re.sub(r"\"[^\"]+\"|“[^”]+”", _quote, self.text)
        self.where = where
        return self


def _pad(m, ch):
    t = m.group(0)
    return ch + " " * (len(t) - 1)


def _quote(m):
    t = m.group(0)
    inner_last = t[-2] if len(t) >= 3 else ""
    end = inner_last if inner_last in ".!?" else " "
    return "¤" + " " * max(len(t) - 3, 0) + end + " " if len(t) >= 3 else " " * len(t)


def mask_line(s, ignore_code, keep_quotes):
    if ignore_code:
        s = re.sub(r"(`+)(.+?)\1", lambda m: _pad(m, "§"), s)
    s = re.sub(r"<!--.*?-->", lambda m: " " * len(m.group(0)), s)
    s = re.sub(r"https?://\S+", lambda m: _pad(m, "¤"), s)
    s = re.sub(r"\]\([^)]*\)", lambda m: " " * len(m.group(0)), s)
    s = re.sub(r"<[^>\n]+>", lambda m: " " * len(m.group(0)), s)
    s = s.replace("[", " ").replace("]", " ").replace("*", " ")
    s = re.sub(r"(?<!\w)_|_(?!\w)", " ", s)
    return s


LIST_RE = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+")
HEAD_RE = re.compile(r"^\s{0,3}#{1,6}\s+")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
SEP_RE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")


def parse(text, ignore_code=True, keep_quotes=False):
    Unit.keep_quotes = keep_quotes
    lines = text.split("\n")
    units, cur = [], None
    in_fence = off = False
    header = None
    i = 0
    if lines and lines[0].strip() == "---":
        for j in range(1, len(lines)):
            if lines[j].strip() == "---":
                i = j + 1
                break

    def close():
        nonlocal cur
        if cur is not None and cur.parts:
            units.append(cur.build())
        cur = None

    while i < len(lines):
        raw = lines[i]
        lineno = i + 1
        i += 1
        if FENCE_RE.match(raw):
            close()
            in_fence = not in_fence
            if not ignore_code:
                pass
            continue
        if in_fence:
            if not ignore_code:
                u = Unit("para")
                u.add(lineno, 0, raw)
                units.append(u.build())
            continue
        if "<!-- lint-off -->" in raw:
            close()
            off = True
            continue
        if "<!-- lint-on -->" in raw:
            off = False
            continue
        if off or "<!-- lint-skip -->" in raw:
            close()
            continue
        if not raw.strip():
            close()
            header = None
            continue
        line = mask_line(raw, ignore_code, keep_quotes)
        if line.lstrip().startswith("|"):
            close()
            if SEP_RE.match(line):
                continue
            nxt = lines[i] if i < len(lines) else ""
            cells, pos = [], 0
            for m in re.finditer(r"[^|]+", line):
                cells.append((m.start(), m.group(0)))
            if SEP_RE.match(nxt):
                header = [c[1].strip().lower() for c in cells if c[1].strip()]
                continue
            idx = 0
            for start, cell in cells:
                if not cell.strip() and idx >= len(header or []):
                    continue
                name = header[idx] if header and idx < len(header) else ""
                idx += 1
                if name in SKIP_COLUMNS or not cell.strip():
                    continue
                u = Unit("cell", name)
                u.add(lineno, start, cell)
                units.append(u.build())
            continue
        header = None
        if HEAD_RE.match(line):
            close()
            m = HEAD_RE.match(line)
            u = Unit("heading")
            u.add(lineno, m.end(), line[m.end():])
            units.append(u.build())
            continue
        if raw.startswith(("    ", "\t")) and cur is None:
            continue
        bq = re.match(r"^\s*>\s?", line)
        if bq:
            line = " " * bq.end() + line[bq.end():]
        m = LIST_RE.match(line)
        if m:
            close()
            cur = Unit("item")
            cur.add(lineno, m.end(), line[m.end():])
            continue
        if cur is None:
            cur = Unit("para")
        stripped = len(line) - len(line.lstrip())
        cur.add(lineno, stripped, line[stripped:])
    close()
    return units


ABBREV = set("e.g i.e etc vs cf fig no approx mr dr ms st al".split())


def sentences(unit):
    text = unit.text
    out, start = [], 0
    for m in re.finditer(r"[.!?]+[\"'”’)\]]*(?=\s|$)", text):
        end = m.end()
        before = re.search(r"([A-Za-z.]+)\.$", text[start:m.start() + 1])
        if before and before.group(1).lower().rstrip(".") in ABBREV:
            continue
        rest = text[end:].lstrip()
        if rest and rest[0].islower():
            continue
        out.append((start, end))
        start = end
    if text[start:].strip():
        out.append((start, len(text)))
    return [(s, e) for s, e in out if text[s:e].strip()]


# ------------------------------------------------------------------ checks


class Hit:
    __slots__ = ("feature", "pos", "snippet", "hint")

    def __init__(self, feature, pos, snippet, hint):
        self.feature, self.pos, self.snippet, self.hint = feature, pos, snippet, hint


def check_dash(unit, hits):
    for m in re.finditer(r"—|–|(?<=\s)--(?=\s)|(?<=\w)--(?=\w)|(?<=\w) - (?=\w)", unit.text):
        t = m.group(0)
        if t == "–":
            a, b = unit.text[max(m.start() - 1, 0)], unit.text[m.end():m.end() + 1]
            if a.isdigit() and b.isdigit():
                continue
        snip = unit.text[max(m.start() - 15, 0):m.end() + 15].strip()
        hits.append(Hit("DASH", m.start(), snip, "use a comma, a colon, brackets or a full stop"))


def check_tell(unit, hits):
    text = unit.text
    for m in LEX["tell_re"].finditer(text):
        key = re.sub(r"\s+", " ", m.group(0).lower()).replace("’", "'")
        phrase, group, hint = LEX["tells"].get(key, (key, "", "cut it"))
        if key == "quietly":
            around = re.findall(r"[A-Za-z]+", text[max(m.start() - 20, 0):m.end() + 20].lower())
            if any(w in BEHAVIOUR for w in around):
                continue
        hits.append(Hit("TELL", m.start(), m.group(0), "%s (%s)" % (hint, group)))
    for pat, hint in (
        (r"(?:^|[,;]\s*)full stop\.", "cut it (verdict)"),
        (r"\b(?:it|this|that)(?:['’]s| is) not (?:just |merely |only |simply |about )?[^.;:,]{1,50}[,;] (?:it|this|that)(?:['’]s| is)\b", "state only the half that is true"),
        (r"\b(?:isn['’]t|is not|aren['’]t|are not) (?:just|merely|simply)\b", "state what it is"),
        (r"\b(?:doesn['’]t|does not|don['’]t|do not) (?:just|merely|simply) \w+[^.;]{0,60}?[,;—–] ?(?:it|they|this)\b", "state what it does"),
        (r"\bnot (?:just|merely|simply) [^.;]{1,60}?\bbut\b", "state what it is"),
    ):
        for m in re.finditer(pat, text, re.I):
            hits.append(Hit("TELL", m.start(), m.group(0)[:50], hint if "(" in hint else hint + " (contrast)"))


def check_animate(toks, hits):
    for i, t in enumerate(toks):
        w = t.low
        k = FORMS.get(w)
        if not k:
            continue
        base = BASE_OF.get(w)
        if base not in LEX["animate"]:
            continue
        if HARD_GAP.search(t.gap):
            continue
        j = i - 1
        while j >= 0 and is_adverb(toks[j].low) and not HARD_GAP.search(toks[j + 1].gap):
            j -= 1
        if j < 0:
            continue
        if k == {"base"} or ("base" in k and not (k & {"s", "ed", "past", "ing"})):
            pw = toks[j].low
            if pw in MODALS:
                j -= 1
                while j >= 0 and is_adverb(toks[j].low):
                    j -= 1
            elif not (pw.endswith("s") and not pw.endswith("ss") and noun_part(pw)):
                continue
        elif "ing" in k and not (k & {"s", "ed", "past"}):
            if toks[j].low in BE:
                j -= 1
                while j >= 0 and is_adverb(toks[j].low):
                    j -= 1
            else:
                continue
        if j < 0 or HARD_GAP.search(toks[j + 1].gap):
            continue
        s = toks[j]
        if s.low == "that" and j > 0:
            j -= 1
            s = toks[j]
        sl = s.low
        if sl in ("which",) and j > 0:
            sl = toks[j - 1].low
        if s.text == "§":
            pass
        elif sl in ("it", "this", "which"):
            pass
        elif s.text[:1].isupper() and j > 0 and s.text != s.text.upper():
            continue
        elif not noun_part(sl) or sl in CLOSED:
            continue
        sing = sl[:-1] if sl.endswith("s") and not sl.endswith("ss") else sl
        if sl in LEX["persons"] or sing in LEX["persons"]:
            continue
        if (sl, base) in LEX["allow_pairs"] or (sing, base) in LEX["allow_pairs"]:
            continue
        hits.append(Hit("ANIMATE", s.start, "%s %s" % (s.text, t.text),
                        "say what literally happens, such as 'returns False' or 'causes an error'"))


def check_denominal(toks, hits):
    for i, t in enumerate(toks):
        if i + 1 >= len(toks):
            break
        nxt = toks[i + 1]
        if nxt.low not in OBJ_WORDS and nxt.text != "§":
            continue
        if HARD_GAP.search(nxt.gap):
            continue
        w = t.low
        prev = toks[i - 1].low if i > 0 and not HARD_GAP.search(t.gap) else None
        if prev in DETS or (prev and (is_adj(prev) or possessive(prev))):
            continue
        verb_slot = prev is None or (prev in CLOSED and prev not in PREPS) or "'" in prev
        stem = None
        for cand in (w, w[:-1] if w.endswith("s") else None, w[:-2] if w.endswith("ed") else None,
                     w[:-1] if w.endswith("ed") else None, w[:-3] if w.endswith("ing") else None):
            if cand and cand in LEX["den_suspect"]:
                stem = cand
                break
        if stem and stem not in LEX["den_allow"]:
            if verb_slot or prev in ("to", "please"):
                hits.append(Hit("DENOMINAL", t.start, "%s %s" % (t.text, nxt.text),
                                "use the usual verb phrase, such as 'add it to the calendar'"))
            continue
        if "-" in w and nxt.low in ("it", "this", "that", "them") and w not in LEX["den_allow"]:
            first = w.split("-")[0]
            if first in PREFIXES or first in CLOSED:
                continue
            if verb_slot or prev in ("to", "please"):
                hits.append(Hit("DENOMINAL", t.start, "%s %s" % (t.text, nxt.text),
                                "say the action with an ordinary verb, such as 'put this behind a feature flag'"))


def check_stacks(toks, unit, hits):
    run = []  # list of (tok, nparts)

    def flush():
        n = sum(p for _, p in run)
        if n >= 3 and FORMS.get(run[-1][0].low, NOFORM) & {"base", "s"}:
            idx = {id(x) for x, _ in run}
            if not any(finite(toks, x) for x in range(len(toks)) if id(toks[x]) not in idx):
                n -= run[-1][1]
                run.pop()
        if n >= 3:
            words = " ".join(x.text for x, _ in run)
            if " ".join(words.lower().replace("-", " ").split()) not in LEX["stack_allow"]:
                hint = "unstack it with of, for or a clause" if n == 3 else "rewrite it as a phrase or a clause; four or more nouns are hard to bracket"
                hits.append(Hit("NOUN_STACK", run[0][0].start, words, hint))
        run.clear()

    for i, t in enumerate(toks):
        w = t.low
        if run and HARD_GAP.search(t.gap):
            flush()
        if t.text in ("§", "¤"):
            flush()
            continue
        if i > 0 and t.text[:1].isupper() and (t.text != t.text.upper() or len(t.text) < 2):
            flush()
            continue
        if w in LEX["stack_one"]:
            run.append((t, 1))
            continue
        parts = w.split("-")
        if len(parts) > 1:
            if (all(noun_part(p) and p not in PREFIXES for p in parts) and not any(p.isdigit() for p in parts)
                    and "ing" not in FORMS.get(parts[-1], NOFORM)
                    and not (parts[-1].endswith("ing") and parts[-1] not in ING_NOUNS)):
                run.append((t, len(parts)))
            else:
                flush()
            continue
        if not noun_part(w):
            flush()
            continue
        k = FORMS.get(w, NOFORM)
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        nxt_noun = nxt is not None and not HARD_GAP.search(nxt.gap) and noun_part(nxt.low) and nxt.text not in ("§", "¤")
        prev_tok = toks[i - 1].low if i > 0 and not HARD_GAP.search(t.gap) else None
        if "base" in k and (w in VERB_NOT_NOUN or
                            (not run and (prev_tok in MODALS or prev_tok in SUBJ_PRON or prev_tok in OBJ_PRON
                                          or prev_tok in ("to", "that", "which", "who") or "," in t.gap))):
            flush()
            continue
        if k & {"s", "past"} and not run and (prev_tok in SUBJ_PRON or (prev_tok and is_adverb(prev_tok))
                                              or prev_tok in ("that", "which", "who")):
            continue
        if "s" in k and run and BASE_OF.get(w) in INTRANS:
            flush()
            continue
        if "s" in k and run:
            followed = nxt is not None and not HARD_GAP.search(nxt.gap)
            if followed and nxt.low not in ("and", "or", "nor"):
                flush()
                continue
            if not followed and sum(p for _, p in run) >= 2:
                idx = {id(x) for x, _ in run}
                if not any(finite(toks, x) for x in range(len(toks)) if id(toks[x]) not in idx and x != i):
                    flush()
                    continue
        if "base" in k and run:
            pos = {id(x): n for n, x in enumerate(toks)}
            r0 = pos[id(run[0][0])]
            before = [toks[x].low for x in range(max(0, r0 - 2), r0)]
            if before and before[-1] in DETS and len(before) > 1:
                before = before[:-1]
            if before and BASE_OF.get(before[-1]) in CAUSATIVE:
                flush()
                continue
        if "base" in k and run and nxt is not None and not HARD_GAP.search(nxt.gap) and nxt.low in OBJ_WORDS:
            flush()
            continue
        if "ing" in k or (w.endswith("ing") and len(w) > 5 and w not in ING_NOUNS):
            if not run or not nxt_noun or nxt.low.endswith("s"):
                flush()
                continue
        if "base" in k and run:
            pw = run[-1][0].low
            if pw.endswith("s") and not pw.endswith("ss") and not w.endswith("s"):
                flush()
                continue
        run.append((t, 1))
    flush()


def _np(toks, j, need_det):
    """Return the index after a short noun phrase starting at j, or None."""
    n = len(toks)
    if j >= n or HARD_GAP.search(toks[j].gap):
        return None
    k = j
    if toks[k].low in REL_DETS or toks[k].low in ("every", "each", "no", "all", "some", "any"):
        k += 1
    elif need_det:
        return None
    words = 0
    while k < n and words < 3 and not HARD_GAP.search(toks[k].gap):
        w = toks[k].low
        if toks[k].text == "§" or noun_part(w) or is_adj(w) or (toks[k].text[:1].isupper() and w not in CLOSED):
            if FORMS.get(w, NOFORM) & {"s", "past"} and words > 0:
                break
            words += 1
            k += 1
        else:
            break
    if words == 0:
        return None
    last = toks[k - 1]
    if last.text != "§" and is_adj(last.low):
        return None
    return k


def _strict_finite(toks, k):
    if k >= len(toks) or HARD_GAP.search(toks[k].gap):
        return False
    w = toks[k].low
    while is_adverb(w) and k + 1 < len(toks):
        k += 1
        w = toks[k].low
    if w in AUX or w in MODALS or CONTRACTION_FINITE.match(w):
        return True
    kinds = FORMS.get(w, NOFORM)
    return bool(kinds & {"s", "past", "ed"})


def check_that(toks, hits):
    n = len(toks)
    for i, t in enumerate(toks):
        w = t.low
        base = BASE_OF.get(w, w)
        kind = LEX["comp"].get(base) or LEX["comp"].get(w)
        if kind and i + 1 < n:
            prev = toks[i - 1].low if i > 0 else None
            if prev in DETS or (prev and is_adj(prev) and base not in LEX["adjectives"]):
                kind = None
            if base == "sure" and prev == "make":
                kind = None
        if kind and i + 1 < n:
            nxt = toks[i + 1]
            if nxt.low in SUBJ_PRON or nxt.low in ("that", "if", "whether", "how", "what", "why", "when", "where", "which", "to", "there", "this", "these", "those", "everything", "nothing", "something", "so", "not", "about", "of", "for", "in", "on", "at", "with", "by", "from", "as"):
                continue
            end = _np(toks, i + 1, need_det=False)
            if end is not None and end < n and FORMS.get(toks[end].low, NOFORM) & {"ed", "past"}:
                # a participle, as in "Report the path created" or "finds dashes used as ..."
                after = toks[end + 1].low if end + 1 < n else None
                if i == 0 or toks[i + 1].low not in REL_DETS or after in PREPS:
                    end = None
            if end is not None and _strict_finite(toks, end):
                if kind == "soft":
                    length = 0
                    for x in toks[i + 1:]:
                        if HARD_GAP.search(x.gap) and length:
                            break
                        length += 1
                    if length < 8:
                        continue
                hits.append(Hit("DROPPED_THAT", t.start, " ".join(x.text for x in toks[i:min(end + 1, n)]),
                                "add 'that' after '%s' so the reader knows a clause starts" % t.text))
                continue
        # reduced object relative: NOUN the NOUN VERBED
        if i + 2 < n and toks[i + 1].low in REL_DETS and not HARD_GAP.search(toks[i + 1].gap):
            if (not noun_part(w) or w in TIME_WORDS or w in INDEFINITE or w in LEX["comp"]
                    or "ing" in FORMS.get(w, NOFORM) or w.endswith("ing")):
                continue
            after_det = i > 0 and (toks[i - 1].low in DETS or is_adj(toks[i - 1].low))
            if FORMS.get(w, NOFORM) & {"s", "past", "ed"} and not after_det:
                continue
            if t.text[:1].isupper() and i > 0:
                continue
            if i > 0 and "base" in FORMS.get(w, NOFORM) and (toks[i - 1].low in MODALS or toks[i - 1].low in ("to", "not")
                                                           or toks[i - 1].low in SUBJ_PRON):
                continue
            if i > 0 and toks[i - 1].low in ("of",) and toks[i + 1].low in ("a", "an"):
                continue
            if toks[0].low in PREPS | SUBORD and not any(finite(toks, x) for x in range(1, i)):
                continue
            end = _np(toks, i + 1, need_det=True)
            if end is None or not _strict_finite(toks, end):
                continue
            if any(toks[x].low in DITRANS for x in range(max(0, i - 3), i)):
                # "told the team the build was broken" is a complement clause; only a
                # relative verb followed directly by the main verb counts here
                if toks[end].low in BE or toks[end].low in AUX or not _strict_finite(toks, end + 1):
                    continue
            if toks[i + 1].low in ("a", "an") and toks[end].low in BE:
                continue
            hits.append(Hit("DROPPED_THAT", t.start, " ".join(x.text for x in toks[i:min(end + 1, n)]),
                            "add 'that' or 'which', or split it: 'X does Y. That Z ...'"))


def check_sentence_shape(toks, sent_text, unit, opts, hits):
    words = len(toks)
    if not words:
        return
    if words > opts.long and unit.kind != "heading":
        hits.append(Hit("LONG_SENTENCE", toks[0].start, " ".join(x.text for x in toks[:8]) + " ...",
                        "%d words; split it at a natural break" % words))
    if unit.kind == "heading":
        return
    fin = [finite(toks, i) for i in range(words)]
    # words before the first finite verb, skipping asides
    aside, count, found = False, 0, None
    for i, t in enumerate(toks):
        g = t.gap
        if aside and re.search(r"[,)—–]", g):
            aside = False
        if (re.search(r"[(—–]", g)) or ("," in g and t.low in ("which", "who", "whom", "whose", "where")):
            aside = True
        if not aside and fin[i]:
            found = i
            break
        if not aside:
            count += 1
    if found is not None and count > opts.far:
        hits.append(Hit("FAR_VERB", toks[0].start, " ".join(x.text for x in toks[:6]) + " ... " + toks[found].text,
                        "%d words before the verb; put the subject next to its verb" % count))
    first = toks[0]
    fk = FORMS.get(first.low, NOFORM)
    past_open = (("ed" in fk or "past" in fk) and "base" not in fk) or (
        first.low.endswith("ed") and len(first.low) > 4 and first.low not in ED_NOT_VERB and not fk)
    if past_open and first.low not in ED_ADJ and words >= 2 and unit.kind in ("para", "item"):
        has_subject = any(x.low in SUBJ_PRON for x in toks)
        other_finite = any(fin[i] and not (FORMS.get(toks[i].low, NOFORM) & {"ed", "past"}) and
                           not (toks[i].low.endswith("ed")) for i in range(1, words))
        if not has_subject and not other_finite:
            hits.append(Hit("TELEGRAPHIC", first.start, " ".join(x.text for x in toks[:5]),
                            "say who did it: 'I fixed ...' or 'This change fixes ...'"))
            return
    if unit.kind == "para" and words >= 3 and not any(fin) and not sent_text.rstrip().endswith((":", "?")):
        hits.append(Hit("TELEGRAPHIC", first.start, " ".join(x.text for x in toks[:6]),
                        "write a full sentence with a subject and a verb"))


def check_rare(toks, hits, zipf):
    for a, b in zip(toks, toks[1:]):
        if HARD_GAP.search(b.gap) or not a.low.isalpha() or not b.low.isalpha():
            continue
        if a.low in CLOSED or b.low in CLOSED:
            continue
        if zipf(a.low, "en") < 3.0 and zipf(b.low, "en") < 3.0:
            hits.append(Hit("RARE_PAIR", a.start, "%s %s" % (a.text, b.text), "use the common phrase"))


def lint_text(text, opts):
    feats = set(opts.features)
    zipf = None
    if "RARE_PAIR" in feats:
        try:
            from wordfreq import zipf_frequency as zipf  # optional
        except Exception:
            zipf = None
    units = parse(text, ignore_code=opts.ignore_code, keep_quotes=opts.keep_quotes)
    out = []
    for unit in units:
        hits = []
        if "DASH" in feats:
            check_dash(unit, hits)
        if "TELL" in feats:
            check_tell(unit, hits)
        for s, e in sentences(unit):
            sent = unit.text[s:e]
            toks = tokenize(sent, s)
            if not toks:
                continue
            if "ANIMATE" in feats:
                check_animate(toks, hits)
            if "DENOMINAL" in feats:
                check_denominal(toks, hits)
            if "NOUN_STACK" in feats and unit.kind != "heading" and not (unit.kind == "cell" and len(toks) < 6):
                check_stacks(toks, unit, hits)
            if "DROPPED_THAT" in feats and unit.kind != "heading":
                check_that(toks, hits)
            if feats & {"LONG_SENTENCE", "FAR_VERB", "TELEGRAPHIC"}:
                shape = []
                check_sentence_shape(toks, sent, unit, opts, shape)
                hits.extend(h for h in shape if h.feature in feats)
            if zipf:
                check_rare(toks, hits, zipf)
        for h in hits:
            lineno, col = unit.where[min(h.pos, len(unit.where) - 1)]
            out.append((lineno, col + 1, h))
    out.sort(key=lambda x: (x[0], x[1]))
    return out


# -------------------------------------------------------------------- main


def make_opts(**kw):
    ns = argparse.Namespace(features=ALL, ignore_code=True, keep_quotes=False, long=25, far=12)
    for k, v in kw.items():
        setattr(ns, k, v)
    return ns


def counts(hits):
    c = {}
    for _, _, h in hits:
        c[h.feature] = c.get(h.feature, 0) + 1
    return c


def selftest():
    opts = make_opts()
    cases = [
        ("So yes — calendar it.", {"DASH", "DENOMINAL"}, set()),
        ("`is_file()` swallows that and returns False.", {"ANIMATE"}, set()),
        ("These are puzzle patterns where this asymmetry bites.", {"ANIMATE"}, set()),
        ("The sentence you are reading is quietly eating its own reader-patience budget.", {"ANIMATE", "NOUN_STACK", "TELL"}, set()),
        ("The process waits for input, and the method throws an exception.", set(), {"ANIMATE"}),
        ("The server accepts the request and returns a token.", set(), {"ANIMATE"}),
        ("The compiler complains about the missing import.", set(), {"ANIMATE"}),
        ("The docstring promises that hidden folders are skipped.", {"ANIMATE"}, set()),
        ("We added a baseline system state transition latency validation step.", {"NOUN_STACK"}, set()),
        ("We now check how long state transitions take in the baseline system.", set(), {"NOUN_STACK"}),
        ("Every long line is in long error-message string literals.", {"NOUN_STACK"}, set()),
        ("The loader reads the config file first.", set(), {"NOUN_STACK"}),
        ("The config the loader reads first wins.", {"DROPPED_THAT"}, set()),
        ("The loader reads config.toml first, and that file wins.", set(), {"DROPPED_THAT"}),
        ("The report showed the cache the team built failed.", {"DROPPED_THAT"}, set()),
        ("She knew the answer was wrong.", {"DROPPED_THAT"}, set()),
        ("She knew that the answer was wrong.", set(), {"DROPPED_THAT"}),
        ("I think it works.", set(), {"DROPPED_THAT"}),
        ("Make sure the tests pass before you push.", set(), {"DROPPED_THAT"}),
        ("Swept the codebase and fixed two bugs.", {"TELEGRAPHIC"}, set()),
        ("Fixed bug in loader.", {"TELEGRAPHIC"}, set()),
        ("Root cause: missing null check in loader.", {"TELEGRAPHIC"}, set()),
        ("I swept the codebase and fixed two bugs.", set(), {"TELEGRAPHIC"}),
        ("Run the tests before you push.", set(), {"TELEGRAPHIC"}),
        ("The cache invalidates entries after an hour.", set(), {"TELEGRAPHIC"}),
        ("When the build fails on a fresh machine we usually look at the cache first and then at the lockfile, because those two files change most often between releases.", {"LONG_SENTENCE"}, set()),
        ("Class time under the new policy for the spring term in every grade at the school remains protected.", {"FAR_VERB"}, set()),
        ("This point earns its keep.", {"TELL"}, set()),
        ("The honest answer is that it depends.", {"TELL"}, set()),
        ("It's not a cache, it's a data layer.", {"TELL"}, set()),
        ("The process exits quietly when the queue is empty.", set(), {"TELL"}),
        ("Add it to your calendar.", set(), {"DENOMINAL"}),
        ("Email me the file.", set(), {"DENOMINAL"}),
        ("Please feature-flag this before release.", {"DENOMINAL"}, set()),
        ("Please double-check this before release.", set(), {"DENOMINAL"}),
        ("Use 3–5 retries.", set(), {"DASH"}),
        ("Run `lint --max 3 -- file` now.", set(), {"DASH"}),
        ('Avoid "calendar it" in reports.', set(), {"DENOMINAL"}),
        ("| Before | After |\n|---|---|\n| So yes — calendar it. | Add it to your calendar. |", set(), {"DASH", "DENOMINAL"}),
        ("```\nSo yes — calendar it.\n```", set(), {"DASH", "DENOMINAL"}),
    ]
    failed = 0
    for text, want, forbid in cases:
        got = set(counts(lint_text(text, opts)))
        missing, extra = want - got, forbid & got
        ok = not missing and not extra
        if not ok:
            failed += 1
        print("%s  %-60s %s" % ("PASS" if ok else "FAIL", text.replace("\n", " ")[:60],
                                "" if ok else "missing=%s unexpected=%s" % (sorted(missing), sorted(extra))))
    exp_path = os.path.join(FIXDIR, "expected.json")
    if os.path.exists(exp_path):
        with open(exp_path, encoding="utf-8") as f:
            expected = json.load(f)
        for name, rule in sorted(expected.items()):
            with open(os.path.join(FIXDIR, name), encoding="utf-8") as f:
                c = counts(lint_text(f.read(), opts))
            problems = []
            for feat, n in rule.get("min", {}).items():
                if c.get(feat, 0) < n:
                    problems.append("%s %d<%d" % (feat, c.get(feat, 0), n))
            total = sum(c.values())
            if "max_total" in rule and total > rule["max_total"]:
                problems.append("total %d>%d" % (total, rule["max_total"]))
            if problems:
                failed += 1
            print("%s  fixture %-52s %s" % ("PASS" if not problems else "FAIL", name,
                                            ", ".join(problems) if problems else
                                            " ".join("%s=%d" % kv for kv in sorted(c.items())) or "no hits"))
    else:
        print("FAIL  fixtures: %s not found" % exp_path)
        failed += 1
    print("selftest: %s (%d failed)" % ("ok" if not failed else "FAILED", failed))
    return 1 if failed else 0


def main(argv=None):
    global LEX
    p = argparse.ArgumentParser(description="Flag sentence features that make prose hard to read.")
    p.add_argument("files", nargs="*", help="Markdown or text files; stdin when none")
    p.add_argument("--json", action="store_true", help="print hits and counts as JSON")
    p.add_argument("--quiet", action="store_true", help="print only the per-feature counts")
    p.add_argument("--max", type=int, default=None, metavar="N", help="exit 1 when there are more than N hits")
    p.add_argument("--features", default=",".join(ALL), help="comma-separated checks to run (default: all)")
    p.add_argument("--ignore-code", dest="ignore_code", action="store_true", default=True,
                   help="skip fenced and inline code (default)")
    p.add_argument("--no-ignore-code", dest="ignore_code", action="store_false", help="lint code too")
    p.add_argument("--keep-quotes", action="store_true", help="also lint text inside double quotes")
    p.add_argument("--long", type=int, default=25, metavar="N", help="sentence length limit in words")
    p.add_argument("--far", type=int, default=12, metavar="N", help="words allowed before the first verb")
    p.add_argument("--timing", action="store_true", help="print words and run time to stderr")
    p.add_argument("--explain", action="store_true", help="describe each check and its false-positive risk")
    p.add_argument("--selftest", action="store_true", help="run the built-in cases and the fixtures")
    a = p.parse_args(argv)
    t0 = time.perf_counter()
    LEX = load_lexicons()
    if a.explain:
        for name, (what, risk) in FEATURES.items():
            print("%-14s %s\n%14s false positives: %s" % (name, what, "", risk))
        return 0
    if a.selftest:
        return selftest()
    a.features = [f.strip().upper() for f in a.features.split(",") if f.strip()]
    bad = [f for f in a.features if f not in FEATURES]
    if bad:
        p.error("unknown feature(s): %s; choose from %s" % (", ".join(bad), ", ".join(ALL)))
    sources = a.files or ["-"]
    all_hits, words = [], 0
    for path in sources:
        if path == "-":
            text, label = sys.stdin.read(), "<stdin>"
        else:
            with open(path, encoding="utf-8") as f:
                text, label = f.read(), path
        words += len(text.split())
        for lineno, col, h in lint_text(text, a):
            all_hits.append((label, lineno, col, h))
    c = {}
    for *_, h in all_hits:
        c[h.feature] = c.get(h.feature, 0) + 1
    if a.json:
        print(json.dumps({
            "hits": [{"path": l, "line": n, "col": col, "feature": h.feature, "snippet": h.snippet, "hint": h.hint}
                     for l, n, col, h in all_hits],
            "counts": c, "total": len(all_hits)}, indent=2))
    else:
        if not a.quiet:
            for l, n, col, h in all_hits:
                print("%s:%d:%d  %s  %s -> %s" % (l, n, col, h.feature, " ".join(h.snippet.split()), h.hint))
        summary = "  ".join("%s=%d" % (f, c[f]) for f in ALL if f in c)
        print("total %d hits%s" % (len(all_hits), ("  " + summary) if summary else ""))
        if "RARE_PAIR" in a.features:
            try:
                import wordfreq  # noqa: F401
            except Exception:
                print("note: RARE_PAIR skipped because wordfreq is not installed")
    if a.timing:
        print("timing: %d words in %.3f s" % (words, time.perf_counter() - t0), file=sys.stderr)
    if a.max is not None and len(all_hits) > a.max:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
