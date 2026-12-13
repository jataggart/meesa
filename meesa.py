#!/usr/bin/env python3
"""
MEESA 2.4 - da Gungan Programming Language
===========================================

A meme programming language where every syntax token is a Jar Jar
Binks quote or an in-voice pseudo-quote.  2.0 adds functions, lists,
booleans, and a basket of developer QoL.  2.1 adds string slicing,
type queries, a smarter REPL, --format, and real exit codes.  2.2
adds program args, for-each loops, protect blocks, list powers,
namespaced includes, and REPL history.  2.3 adds da text-generation
ingredients: string escapes, file reads, and string splitting.  2.4
adds da stash (key-value dictionary-ting), da lib/ standard library,
and --gungan (da runtime phoneticizer).  Da full spec lives in
README.md.

Usage:
    python meesa.py da_program.mesa     run a program
    python meesa.py                     da Gungan REPL
    python meesa.py --repl [FILE]       REPL, preloaded wiv FILE first
    python meesa.py --check FILE        parse-check only (lint)
    python meesa.py --trace FILE        run wiv full error dump
    python meesa.py --format FILE       pretty-print a program (stdout)
    python meesa.py --lint FILE         warn about smelly tings
    python meesa.py --phonetic FILE     Gungan phoneticizer (joke)
    python meesa.py --gungan FILE       run, but speak Gungan-flavored
    python meesa.py --version

Syntax is 100% Jar Jar: no symbols, only sacred utterances.
"""

import re
import sys
import random
import traceback
from collections import defaultdict

__version__ = "2.4.0"

# ---------------------------------------------------------------------------
# DA SACRED UTTERANCES - da keyword corpus
#
# Tier legend (see README):
#   [Q] quote from da films / memes
#   [U] word he uses throughout da films
#   [P] in-voice pseudo-quote (meme filler)
# ---------------------------------------------------------------------------

KEYWORDS = {
    # --- statements -------------------------------------------------------
    "mesa say":                 "SAY",      # print
    "mesa keep":                "KEEP",     # assign
    "mesa hear":                "HEAR",     # input
    "mesa mek a fella":         "FUNCDEF",  # define function   [2.0]
    "mesa mek dis":             "RETURN",   # return from func  [2.0]
    "mesa stop":                "BREAK",    # break loop        [2.0]
    "mesa go on":               "CONTINUE", # continue loop     [2.0]
    "mesa sure dat":            "ASSERT",   # assert truthy     [2.0]
    "mesa hear from":           "INCLUDE",  # run another file  [2.0]
    "mesa hear da tings":       "ARGV",     # program args list [2.2]
    "mesa hear if":             "TRY",      # protect block     [2.2]
    "mesa write":               "WRITE",    # write to file     [2.0]
    "mesa put":                 "PUT",      # list[index] = v   [2.0]
    "mesa push":                "PUSH",     # list.append(v)    [2.0]
    "mesa else tink":           "ELSEIF",   # else-if sugar     [2.0]
    "mesa tink":                "IF",       # if
    "mesa or else":             "ELSE",     # else
    "mesa keep mek dis happen": "WHILE",    # while
    "mesa zoom zoom":           "FOR",      # counted loop
    "mesa finish":              "FINISH",   # end block
    "da podrace":               "COMMENT",  # comment (whole line)
    # --- arithmetic (prefix: verb first, den two tings) -------------------
    "mesa add":                 "ADD",      # +
    "mesa take away":           "SUB",      # -
    "mesa mek lots":            "MUL",      # *
    "mesa split":               "DIV",      # / (float)
    "mesa split clean":         "FLOORDIV", # // (floor)  [2.0]
    "mesa leftover":            "MOD",      # %
    "mesa join":                "JOIN",     # string join (variadic)
    "mesa mek big":             "POW",      # ** (exponent)  [2.0]
    "mesa make right":          "ABS",      # abs()  [2.0]
    "mesa how many tings":      "LEN",      # len()  [2.0]
    "mesa cut out":             "CUTOUT",   # substring/slice  [2.1]
    "mesa what kind":           "WHATKIND", # type query       [2.1]
    "mesa pick numba":          "PICK",     # randint  [2.0]
    "mesa grab":                "GRAB",     # list[index] read  [2.0]
    "mesa mek a list of":       "LISTLIT",  # list literal  [2.0]
    "mesa mek numba":           "NUMBA",    # str->numba  [2.0]
    "mesa call":                "CALL",     # function call  [2.0]
    "mesa take last from":      "POP",      # pop end of list [2.2]
    "mesa take at":             "POPAT",    # pop at index   [2.2]
    "mesa find":                "FIND",     # index of X in list [2.2]
    "mesa line up":             "SORT",     # sorted copy    [2.2]
    "mesa know":                "EXISTS",   # is X defined?  [2.2]
    "mesa remember all in":     "REMEMBER", # dump env to file [2.2]
    "mesa break apart":         "SPLITSTR", # string -> list    [2.3]
    "mesa mek a stash":         "STASHLIT", # key-value stash   [2.4]
    "mesa forget":              "FORGET",   # drop key from stash [2.4]
    # --- comparisons (infix) ----------------------------------------------
    "de same as":               "EQ",       # ==
    "no de same as":            "NEQ",      # !=
    "less den":                 "LT",       # <
    "more den":                 "GT",       # >
    "less den or de same as":   "LE",       # <=
    "more den or de same as":   "GE",       # >=
    # --- booleans  [2.0] ---------------------------------------------------
    "mesa and den":             "AND",      # and (lazy)
    "mesa or den":              "OR",       # or (lazy)
    "mesa no":                  "NOT",      # not
}

CMP_KINDS = {"EQ", "NEQ", "LT", "GT", "LE", "GE"}
BINARY_KINDS = {"ADD", "SUB", "MUL", "DIV", "FLOORDIV", "MOD", "POW"}
UNARY_KINDS = {"ABS", "LEN"}
TERM_KINDS = (BINARY_KINDS | UNARY_KINDS |
              {"JOIN", "PICK", "GRAB", "CALL", "LISTLIT", "NUMBA",
               "CUTOUT", "WHATKIND", "POP", "POPAT", "FIND", "SORT",
               "EXISTS", "SPLITSTR", "STASHLIT"})

# ---------------------------------------------------------------------------
# DA GUNGAN NAMES - da only words yousa may use as names
# ---------------------------------------------------------------------------

NAMEABLE = {
    "yousa", "wesa", "zoom", "binks", "gungan", "gunga", "otoh",
    "dooting", "jar", "jarjar", "fella", "dings", "tings", "watto",
    "masa", "boss", "king", "queen", "padme", "naboo",
    # [2.2] more Gungan names - acklay/ackla/hobbie from da films, da
    # rest reasonable in-voice filler per da design brief
    "acklay", "ackla", "hobbie", "runa", "kitwista", "sala",
}

WORD_CHARS = set("abcdefghijklmnopqrstuvwxyz"
                 "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")

# ---------------------------------------------------------------------------
# Errors - mesa speak Gungan, even den
# ---------------------------------------------------------------------------

class MesaError(Exception):
    def __init__(self, msg, line=None):
        super().__init__(msg)
        self.msg = msg
        self.line = line


class MesaReturn(Exception):
    def __init__(self, value):
        super().__init__(value)
        self.value = value


class MesaBreak(Exception):
    pass


class MesaContinue(Exception):
    pass


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

def tokenize(source):
    """Da first pass: strings, numbas, and words."""
    raw = []
    line = 1
    i = 0
    n = len(source)
    while i < n:
        c = source[i]
        if c == "\n":
            line += 1
            i += 1
            continue
        if c in " \t\r":
            i += 1
            continue
        if c == '"':
            j = i + 1
            buf = []
            while j < n and source[j] != '"':
                if source[j] == "\\" and j + 1 < n and source[j + 1] in 'ntr"\\':
                    esc = source[j + 1]
                    buf.append({"n": "\n", "t": "\t", "r": "\r"}.get(esc, esc))
                    j += 2
                else:
                    buf.append(source[j])
                    j += 1
            if j >= n:
                raise MesaError(
                    "Mesa no find da end of dat string! Exsceezme!", line)
            raw.append(("STR", "".join(buf), line))
            i = j + 1
        elif c.isdigit() or (c == "-" and i + 1 < n and source[i + 1].isdigit()):
            j = i
            if source[j] == "-":
                j += 1
            while j < n and source[j].isdigit():
                j += 1
            if (j < n and source[j] == "."
                    and j + 1 < n and source[j + 1].isdigit()):
                j += 1
                while j < n and source[j].isdigit():
                    j += 1
            text = source[i:j]
            raw.append(("NUM", float(text) if "." in text else int(text), line))
            i = j
        else:
            j = i
            while j < n and source[j] not in " \t\r\n":
                j += 1
            raw.append(("WORD", source[i:j], line))
            i = j
    return raw


def merge_phrases(raw):
    """Da second pass: join words into sacred multi-word utterances
    (greedy longest-match - da Gungans like da long way round)."""
    by_first = defaultdict(list)
    for phrase, kind in KEYWORDS.items():
        ws = phrase.split()
        by_first[ws[0]].append((len(ws), phrase, ws, kind))
    for lst in by_first.values():
        lst.sort(key=lambda x: -x[0])

    out = []
    i = 0
    while i < len(raw):
        t = raw[i]
        if t[0] != "WORD":
            out.append(t)
            i += 1
            continue
        w = t[1].lower()
        matched = None
        for ln, phrase, ws, kind in by_first.get(w, []):
            if (i + ln <= len(raw)
                    and all(raw[i + k][0] == "WORD"
                            and raw[i + k][1].lower() == ws[k]
                            for k in range(ln))):
                matched = (kind, phrase, ln)
                break
        if matched:
            kind, phrase, ln = matched
            out.append(("PHRASE", kind, phrase, t[2]))
            i += ln
        else:
            out.append(t)
            i += 1
    return out


def validate_words(tokens):
    """MEESA syntax is 100% Jar Jar: no symbols allowed, ever."""
    for t in tokens:
        if t[0] == "WORD":
            if any(ch not in WORD_CHARS for ch in t[1]):
                raise MesaError(
                    "Mesa no understand da symbol inside '" + t[1]
                    + "'! MEESA is 100% Jar Jar - no symbols, only sacred utterances!",
                    t[2])




# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

class Parser:
    def __init__(self, tokens):
        self.toks = tokens
        self.i = 0

    # -- helpers -----------------------------------------------------------

    def peek(self, k=0):
        j = self.i + k
        return self.toks[j] if j < len(self.toks) else None

    def adv(self):
        t = self.peek()
        if t is None:
            raise MesaError("Mesa expect more utterances but da sentence done!")
        self.i += 1
        return t

    def error(self, msg, tok=None):
        line = None
        if tok is not None:
            line = tok[3] if tok[0] == "PHRASE" else tok[2]
        raise MesaError(msg, line)

    def expect_word(self, w):
        t = self.peek()
        if t is None or t[0] != "WORD" or t[1].lower() != w:
            got = ("'" + str(t[1]) + "'") if t else "nothing"
            self.error("Mesa expect '" + w + "' but mesa get " + got
                       + "! Exsceezme!", t)
        return self.adv()

    def expect_nameable(self):
        t = self.peek()
        if t is None or t[0] != "WORD":
            self.error("Mesa expect a Gungan name here!", t)
        low = t[1].lower()
        head = low.split("_", 1)[0]
        if (low not in NAMEABLE
                and ("_" not in low or head not in NAMEABLE)):
            self.error(
                "Mesa no know da name '" + t[1]
                + "'! In MEESA, names must be Gungan names - see da Gungan names list!",
                t)
        return self.adv()[1].lower()

    def expect_str(self):
        t = self.peek()
        if t is None or t[0] != "STR":
            self.error("Mesa expect a string-ting here! Yousa bring quotes!", t)
        return self.adv()[1]

    def parse_branch_block(self):
        stmts = []
        while True:
            t = self.peek()
            if t is None:
                self.error("Mesa no find da 'Mesa finish'! Da block never end!")
            if t[0] == "PHRASE" and t[1] in ("FINISH", "ELSE"):
                tok = self.adv()
                return stmts, tok[1].lower(), tok
            stmts.append(self.parse_statement())

    # -- program -----------------------------------------------------------

    def collect_elseif_body(self):
        """Body statements for a 'Mesa else tink' segment. Stops WITHOUT
        consuming when da next token is FINISH / ELSE / ELSEIF."""
        stmts = []
        while True:
            t = self.peek()
            if t is None:
                self.error("Mesa no find da 'Mesa finish'! Da block never end!")
            if t[0] == "PHRASE" and t[1] in ("FINISH", "ELSE", "ELSEIF"):
                return stmts
            stmts.append(self.parse_statement())

    def parse_program(self):
        stmts = []
        while self.peek() is not None:
            t = self.peek()
            if t[0] == "PHRASE" and t[1] == "FUNCDEF":
                stmts.append(self.parse_funcdef())
            else:
                stmts.append(self.parse_statement())
        return stmts

    def parse_funcdef(self):
        t = self.peek()
        line = t[3]
        self.adv()
        name = self.expect_nameable()
        params = []
        t2 = self.peek()
        if t2 is not None and t2[0] == "WORD" and t2[1].lower() == "wiv":
            self.adv()
            while True:
                t3 = self.peek()
                if t3 is not None and t3[0] == "WORD":
                    params.append(self.expect_nameable())
                else:
                    break
        body, ended, tok = self.parse_branch_block()
        if ended == "else":
            self.error("'Mesa or else' no good inside 'Mesa mek a fella'!", tok)
        return ("funcdef", name, params, body, line)

    # -- statements --------------------------------------------------------

    def parse_statement(self):
        t = self.peek()
        if t is None:
            self.error("Mesa no get no utterance!")
        if t[0] != "PHRASE":
            if t[0] == "WORD":
                self.error(
                    "Mesa no understand: every utterance must start with a "
                    "sacred phrase (Mesa say, Mesa keep, Mesa tink, ...)", t)
            self.error("Mesa no understand dis floating ting! Exsceezme!", t)

        kw = t[1]
        line = t[3]
        self.adv()

        if kw == "SAY":
            e = self.parse_expr()
            return ("say", e, line)

        if kw == "KEEP":
            e = self.parse_expr()
            self.expect_word("in")
            name = self.expect_nameable()
            return ("keep", e, name, line)

        if kw == "HEAR":
            name = self.expect_nameable()
            t2 = self.peek()
            if (t2 is not None and t2[0] == "WORD"
                    and t2[1].lower() == "from"):
                self.adv()
                # [2.4] da path can be any expression now - a string,
                # a Gungan name, a join...  da old literal form still rides
                path = self.parse_term()
                return ("readfile", name, path, line)
            return ("hear", name, line)

        if kw == "ARGV":
            self.expect_word("in")
            name = self.expect_nameable()
            return ("argv", name, line)

        if kw == "REMEMBER":
            path = self.expect_str()
            return ("remember", path, line)

        if kw == "INCLUDE":
            path = self.expect_str()
            prefix = None
            t2 = self.peek()
            if (t2 is not None and t2[0] == "WORD"
                    and t2[1].lower() == "as"):
                self.adv()
                prefix = self.expect_nameable()
            return ("include", path, prefix, line)

        if kw == "RETURN":
            e = self.parse_expr()
            return ("return", e, line)

        if kw == "BREAK":
            return ("break", line)

        if kw == "CONTINUE":
            return ("cont", line)

        if kw == "ASSERT":
            e = self.parse_expr()
            return ("assert", e, line)

        if kw == "TRY":
            body, ended, tok = self.parse_branch_block()
            ore = None
            if ended == "else":
                ore = self.collect_elseif_body()
                t2 = self.peek()
                if (t2 is None or t2[0] != "PHRASE"
                        or t2[1] != "FINISH"):
                    self.error("Mesa no find da 'Mesa finish'! "
                               "Da block never end!")
                self.adv()
            return ("try", body, ore, line)

        if kw == "WRITE":
            e = self.parse_expr()
            self.expect_word("to")
            path = self.expect_str()
            again = False
            t2 = self.peek()
            if (t2 is not None and t2[0] == "WORD"
                    and t2[1].lower() == "again"):
                self.adv()
                again = True
            return ("write", e, path, again, line)

        if kw == "PUT":
            v = self.parse_term()
            self.expect_word("in")
            lst = self.parse_term()
            self.expect_word("at")
            idx = self.parse_term()
            return ("put", v, lst, idx, line)

        if kw == "PUSH":
            v = self.parse_term()
            self.expect_word("in")
            lst = self.parse_term()
            return ("push", v, lst, line)

        if kw == "FORGET":
            # [2.4] Mesa forget K from S - drop a key from da stash
            key = self.parse_term()
            self.expect_word("from")
            cont = self.parse_term()
            return ("forget", key, cont, line)

        if kw == "CALL":
            name = self.expect_nameable()
            args = self.parse_call_args(line)
            return ("callstmt", name, args, line)

        if kw == "IF":
            cond = self.parse_expr()
            then_b, ended, _tok = self.parse_branch_block()
            else_b = None
            if ended == "else":
                # da else region: zero or more 'Mesa else tink' items,
                # then optionally one final 'Mesa or else' = da default
                # branch (runs when no 'Mesa else tink' matched).
                default_b = None
                chain = []
                saw_final = False
                while True:
                    t2 = self.peek()
                    if t2 is None:
                        self.error("Mesa no find da 'Mesa finish'! "
                                   "Da block never end!")
                    if t2[0] == "PHRASE" and t2[1] == "FINISH":
                        self.adv()
                        break
                    if t2[0] == "PHRASE" and t2[1] == "ELSE":
                        if saw_final:
                            self.error("Mesa no can have two 'Mesa or else' "
                                       "for one 'Mesa tink'!", t2)
                        self.adv()
                        saw_final = True
                        default_b = []
                        # da default branch runs to da next 'Mesa finish'
                        while True:
                            t3 = self.peek()
                            if t3 is None:
                                self.error("Mesa no find da 'Mesa finish'! "
                                           "Da block never end!")
                            if t3[0] == "PHRASE" and t3[1] == "FINISH":
                                self.adv()
                                break
                            if t3[0] == "PHRASE" and t3[1] == "ELSEIF":
                                self.error("'Mesa else tink' after da final "
                                           "'Mesa or else' no good! Da default "
                                           "come last, boss!", t3)
                            default_b.append(self.parse_statement())
                        break
                    if t2[0] == "PHRASE" and t2[1] == "ELSEIF":
                        if saw_final:
                            self.error("'Mesa else tink' after da final "
                                       "'Mesa or else' no good! Da default "
                                       "come last, boss!", t2)
                        self.adv()
                        econd = self.parse_expr()
                        ebody = self.collect_elseif_body()
                        chain.append((econd, ebody, t2[3]))
                        continue
                    # plain statement right after 'Mesa or else' (no
                    # else-tinks yet) - da ordinary default body.  Plain
                    # statements after an else-tink instead belong to dat
                    # else-tink's body (collect_elseif_body ate dem).
                    if default_b is None:
                        default_b = []
                    default_b.append(self.parse_statement())
                    continue
                if chain:
                    node = default_b
                    for ec, eb, eline in reversed(chain):
                        node = ("if", ec, eb, node, eline)
                    else_b = [node] if node is not None else []
                else:
                    else_b = default_b or []
            return ("if", cond, then_b, else_b, line)

        if kw == "WHILE":
            cond = self.parse_expr()
            body, ended, tok = self.parse_branch_block()
            if ended == "else":
                self.error("'Mesa or else' only good for 'Mesa tink'!", tok)
            return ("while", cond, body, line)

        if kw == "FOR":
            var = self.expect_nameable()
            t2 = self.peek()
            if (t2 is not None and t2[0] == "WORD"
                    and t2[1].lower() == "in"):
                # for-each [2.2]: Mesa zoom zoom NAME in LIST
                self.adv()
                lst = self.parse_expr()
                body, ended, tok = self.parse_branch_block()
                if ended == "else":
                    self.error("'Mesa or else' only good for 'Mesa tink'!",
                               tok)
                return ("foreach", var, lst, body, line)
            self.expect_word("from")
            a = self.parse_expr()
            self.expect_word("to")
            b = self.parse_expr()
            step = None
            t2 = self.peek()
            if t2 is not None and t2[0] == "WORD" and t2[1].lower() == "by":
                self.adv()
                step = self.parse_expr()
            body, ended, tok = self.parse_branch_block()
            if ended == "else":
                self.error("'Mesa or else' only good for 'Mesa tink'!", tok)
            return ("for", var, a, b, step, body, line)

        if kw == "ELSE":
            self.error("'Mesa or else' only good after a 'Mesa tink'!", t)
        if kw == "FINISH":
            self.error("'Mesa finish' belong inside a da block! Yousa mek it "
                       "end someting?", t)
        if kw == "COMMENT":
            self.error("'Da podrace' only good for comments at da start of "
                       "a line!", t)
        if kw == "ELSEIF":
            self.error("'Mesa else tink' belong after 'Mesa or else'! Yousa "
                       "mek it wrong!", t)
        if kw == "FUNCDEF":
            self.error("'Mesa mek a fella' belong at da top level of da "
                       "program!", t)
        self.error("Mesa no understand dat utterance!", t)

    # -- expressions -------------------------------------------------------
    #
    # expr   := or_expr
    # or_expr  := and_expr ("Mesa or den" and_expr)*
    # and_expr := not_expr ("Mesa and den" not_expr)*
    # not_expr := "Mesa no" not_expr | cmp_expr
    # cmp_expr := term (comparison term)*
    # term     := numba | string | Gungan name | call | list | ARITHOP ...
    #
    # No parentheses in MEESA (no symbols allowed!).  Da prefix form removes
    # da need for precedence rules for arithmetic.  Want a different order?
    # Use a temporary variable - dat is da Gungan way: one ting at a time.

    def parse_expr(self):
        return self.parse_or()

    def parse_or(self):
        node = self.parse_and()
        while True:
            t = self.peek()
            if t is not None and t[0] == "PHRASE" and t[1] == "OR":
                line = t[3]
                self.adv()
                rhs = self.parse_and()
                node = ("lor", node, rhs, line)
            else:
                break
        return node

    def parse_and(self):
        node = self.parse_not()
        while True:
            t = self.peek()
            if t is not None and t[0] == "PHRASE" and t[1] == "AND":
                line = t[3]
                self.adv()
                rhs = self.parse_not()
                node = ("land", node, rhs, line)
            else:
                break
        return node

    def parse_not(self):
        t = self.peek()
        if t is not None and t[0] == "PHRASE" and t[1] == "NOT":
            line = t[3]
            self.adv()
            operand = self.parse_not()
            return ("lnot", operand, line)
        return self.parse_cmp()

    def parse_cmp(self):
        node = self.parse_term()
        while True:
            t = self.peek()
            if t is not None and t[0] == "PHRASE" and t[1] in CMP_KINDS:
                op = self.adv()[1]
                rhs = self.parse_term()
                node = ("cmp", op, node, rhs, t[3])
            else:
                break
        return node

    def starts_term(self):
        t = self.peek()
        if t is None:
            return False
        if t[0] in ("NUM", "STR"):
            return True
        if t[0] == "PHRASE":
            return t[1] in TERM_KINDS
        if t[0] == "WORD":
            return t[1].lower() not in ("in", "to", "from", "by", "at", "wiv")
        return False

    def parse_term(self):
        t = self.peek()
        if t is not None and t[0] == "PHRASE":
            k = t[1]
            line = t[3]
            if k == "JOIN":
                # Mesa join is variadic: join as many tings as yousa like
                self.adv()
                node = self.parse_term()
                while self.starts_term():
                    nxt = self.parse_term()
                    node = ("bin", "JOIN", node, nxt, line)
                return node
            if k == "SPLITSTR":
                self.adv()
                s = self.parse_term()
                self.expect_word("by")
                sep = self.parse_term()
                return ("splitstr", s, sep, line)
            if k in BINARY_KINDS:
                op = k
                self.adv()
                a = self.parse_term()
                b = self.parse_term()
                return ("bin", op, a, b, line)
            if k in UNARY_KINDS:
                op = k
                self.adv()
                a = self.parse_term()
                return ("un", op, a, line)
            if k == "PICK":
                self.adv()
                self.expect_word("from")
                a = self.parse_term()
                self.expect_word("to")
                b = self.parse_term()
                return ("pick", a, b, line)
            if k == "GRAB":
                self.adv()
                idx = self.parse_term()
                self.expect_word("from")
                lst = self.parse_term()
                return ("grab", idx, lst, line)
            if k == "POP":
                self.adv()
                lst = self.parse_term()
                return ("pop", None, lst, line)
            if k == "POPAT":
                self.adv()
                idx = self.parse_term()
                self.expect_word("from")
                lst = self.parse_term()
                return ("popat", idx, lst, line)
            if k == "FIND":
                self.adv()
                x = self.parse_term()
                self.expect_word("in")
                lst = self.parse_term()
                return ("find", x, lst, line)
            if k == "SORT":
                self.adv()
                lst = self.parse_term()
                return ("sort", lst, line)
            if k == "EXISTS":
                self.adv()
                item = self.parse_term()
                t2 = self.peek()
                if (t2 is not None and t2[0] == "WORD"
                        and t2[1].lower() == "in"):
                    # membership [2.4]: Mesa know K in S - stash key or
                    # list value test
                    self.adv()
                    cont = self.parse_term()
                    return ("knowin", item, cont, line)
                if item[0] != "var":
                    self.error("Mesa know want a Gungan name - or a ting "
                               "and 'in' for membership!", t2)
                return ("exists", item[1], line)
            if k == "CALL":
                return self.parse_call_term()
            if k == "STASHLIT":
                # [2.4] Mesa mek a stash [wiv K1 V1 K2 V2 ...]
                self.adv()
                pairs = []
                t2 = self.peek()
                if (t2 is not None and t2[0] == "WORD"
                        and t2[1].lower() == "wiv"):
                    self.adv()
                    wline = t2[2]
                    while self.starts_term():
                        key = self.parse_term()
                        if not self.starts_term():
                            self.error("Mesa mek a stash want a key and a "
                                       "value - one ting each!")
                        val = self.parse_term()
                        pairs.extend([key, val])
                        t3 = self.peek()
                        if t3 is None:
                            break
                        tline = t3[3] if t3[0] == "PHRASE" else t3[2]
                        if tline != wline:
                            break
                return ("stash", pairs, line)
            if k == "LISTLIT":
                self.adv()
                t2 = self.peek()
                if t2 is None or t2[0] != "NUM" or not isinstance(t2[1], int):
                    self.error("Mesa mek a list of want a whole numba count! "
                               "Exsceezme!", t2)
                n = t2[1]
                self.adv()
                if n < 0:
                    self.error("Mesa no can mek negative list! Yousa bad!", t2)
                elems = []
                for _ in range(n):
                    elems.append(self.parse_term())
                return ("listlit", elems, line)
            if k == "NUMBA":
                self.adv()
                a = self.parse_term()
                return ("numba", a, line)
            if k == "CUTOUT":
                self.adv()
                a = self.parse_term()
                self.expect_word("to")
                b = self.parse_term()
                self.expect_word("from")
                c = self.parse_term()
                return ("cut", a, b, c, line)
            if k == "WHATKIND":
                self.adv()
                self.expect_word("of")
                a = self.parse_term()
                return ("whatkind", a, line)
        return self.parse_atom()

    def parse_call_term(self):
        line = self.peek()[3]
        self.adv()
        name = self.expect_nameable()
        args = self.parse_call_args(line)
        return ("call", name, args, line)

    def parse_call_args(self, call_line=None):
        # Da rules: (1) arguments live on da same line as da 'Mesa call' -
        # otherwise a call at da end o' a line would swallow da next
        # statement!  (2) arguments are atoms only (numba, string, Gungan
        # name) - a following 'Mesa call' starts a new utterance, not an
        # argument.  To pass a call-result as argument, keep it in a
        # variable first (Mesa keep ... in yousa-name).
        args = []
        while True:
            t = self.peek()
            if t is None:
                break
            if call_line is not None:
                tline = t[3] if t[0] == "PHRASE" else t[2]
                if tline != call_line:
                    break
            if t[0] in ("NUM", "STR", "WORD"):
                # reserved words never join as arguments: 'Mesa call fella
                # 21 in wesa' - da 'in' belongs to da KEEP, not da call!
                if t[0] == "WORD" and t[1].lower() in (
                        "in", "to", "from", "by", "at", "wiv"):
                    break
                args.append(self.parse_atom())
            else:
                break
        return args

    def parse_atom(self):
        t = self.peek()
        if t is None:
            self.error("Mesa expect expression but da sentence done!")
        if t[0] == "NUM":
            self.adv()
            return ("num", t[1], t[2])
        if t[0] == "STR":
            self.adv()
            return ("str", t[1], t[2])
        if t[0] == "WORD":
            name = self.expect_nameable()
            return ("var", name, t[2])
        if t[0] == "PHRASE" and t[1] == "CALL":
            return self.parse_call_term()
        self.error("Mesa expect a numba, a string, or a Gungan name!", t)



# ---------------------------------------------------------------------------
# Interpreter
# ---------------------------------------------------------------------------

CUR_LINE = [None]
LOOP_DEPTH = [0]
GUNGAN_SPEAK = [False]   # --gungan [2.4]: speak da output Gungan-flavored
_MISS = object()         # sentinel for da fast env lookups  [2.4]
FUNCS = {}
GLOBAL_ENV = [{}]        # da world env (for function variable lookup)
MESA_ARGV = [[]]         # program args, set by main() from argv  [2.2]
NS_STACK = []            # include-namespace stack, nested 'as' prefixes


def fmt(v):
    if isinstance(v, dict):
        return ("{" + ", ".join(fmt(k) + ": " + fmt(x)
                                for k, x in v.items()) + "}")
    if isinstance(v, list):
        return "[" + ", ".join(fmt(x) for x in v) + "]"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def is_num(v):
    return isinstance(v, (int, float))


def as_int(v):
    """Whole numbas only for index-ish positions (Mesa cut out bounds,
    Mesa grab index, ...).  Floats dat are whole count too, den."""
    if isinstance(v, bool):
        return None
    if isinstance(v, int):
        return v
    if isinstance(v, float) and v.is_integer():
        return int(v)
    return None


def kind_of(v):
    if isinstance(v, dict):
        return "stash-ting"
    if isinstance(v, list):
        return "list-ting"
    return "numba" if is_num(v) else "string-ting"


def truthy(v):
    if isinstance(v, (list, dict)):
        return len(v) > 0
    if is_num(v):
        return v != 0
    return v != ""


def apply_bin(op, a, b, line):
    if op == "JOIN":
        return fmt(a) + fmt(b)
    ta = type(a)
    tb = type(b)
    if ta is int or ta is float:
        # fast path [2.4]: plain numba - skip da is_num call tower
        if tb is int or tb is float:
            if op == "ADD":
                return a + b
            if op == "SUB":
                return a - b
            if op == "MUL":
                return a * b
            if b == 0:
                if op == "MOD":
                    raise MesaError("Mesa leftover by zero? No no no! "
                                    "Yousa stop!", line)
                raise MesaError("Mesa no can split by zero! Yousa bad!",
                                line)
            if op == "DIV":
                return a / b
            if op == "FLOORDIV":
                return a // b
            if op == "POW":
                try:
                    return a ** b
                except (OverflowError, ValueError, ZeroDivisionError):
                    raise MesaError("Mesa mek big go too big or too weird! "
                                    "Da numba explode! Mesa no like!", line)
            return a % b
    if not (is_num(a) and is_num(b)):
        bad = a if not is_num(a) else b
        hint = ""
        if not is_num(bad):
            hint = " (Mesa join for da string-tings!)"
        raise MesaError("Mesa tink dat no numba! " + kind_of(bad)
                        + " no good for dat!" + hint, line)
    if op in ("DIV", "FLOORDIV") and b == 0:
        raise MesaError("Mesa no can split by zero! Yousa bad!", line)
    if op == "MOD" and b == 0:
        raise MesaError("Mesa leftover by zero? No no no! Yousa stop!", line)
    if op == "ADD":
        return a + b
    if op == "SUB":
        return a - b
    if op == "MUL":
        return a * b
    if op == "DIV":
        return a / b
    if op == "FLOORDIV":
        return a // b
    if op == "POW":
        try:
            return a ** b
        except (OverflowError, ValueError, ZeroDivisionError):
            raise MesaError("Mesa mek big go too big or too weird! Da numba "
                            "explode! Mesa no like!", line)
    return a % b


def eval_cmp(op, a, b, line):
    if op == "EQ":
        return 1 if a == b else 0
    if op == "NEQ":
        return 1 if a != b else 0
    if is_num(a) != is_num(b):
        raise MesaError(
            "Mesa no can compare numba to string-ting! Different kind no go "
            "den each other!", line)
    result = {"LT": a < b, "GT": a > b, "LE": a <= b, "GE": a >= b}[op]
    return 1 if result else 0


def call_function(name, args, line):
    if name not in FUNCS:
        raise MesaError("Mesa no know dat fella '" + name
                        + "'! Mesa no find am inda memory!", line)
    params, body, ns = FUNCS[name]
    if len(args) != len(params):
        raise MesaError("Mesa call '" + name + "' want " + str(len(params))
                       + " tings but mesa get " + str(len(args))
                       + "! Exsceezme!", line)
    local = dict(zip(params, args))
    CUR_LINE[0] = line
    if ns:
        NS_STACK.append(ns)
    try:
        exec_stmts(body, local)
    except MesaReturn as r:
        return r.value
    finally:
        if ns:
            NS_STACK.pop()
    return 0


def eval_expr(node, env):
    k = node[0]
    if k == "num" or k == "str":
        return node[1]
    if k == "var":
        n = node[1]
        v = env.get(n, _MISS)      # fast path [2.4]: one lookup, no tower
        if v is not _MISS:
            return v
        v = GLOBAL_ENV[0].get(n, _MISS)
        if v is not _MISS:
            return v
        raise MesaError("Mesa no know da name '" + n
                        + "'! Mesa no find it inda memory!", node[2])
    if k == "bin":
        a = eval_expr(node[2], env)
        b = eval_expr(node[3], env)
        return apply_bin(node[1], a, b, node[4])
    if k == "un":
        a = eval_expr(node[2], env)
        op = node[1]
        if op == "ABS":
            if not is_num(a):
                raise MesaError("Mesa tink dat no numba! " + kind_of(a)
                                + " no good for Mesa make right!", node[3])
            return abs(a)
        if not isinstance(a, (list, str, dict)):
            raise MesaError("Mesa how many tings want a list, string, or "
                            "stash-ting! " + kind_of(a) + " no good!", node[3])
        return len(a)
    if k == "grab":
        lst = eval_expr(node[2], env)
        idx = eval_expr(node[1], env)
        if isinstance(lst, dict):
            # [2.4] Mesa grab K from S - stash key lookup
            try:
                found = idx in lst
            except TypeError:
                raise MesaError("Mesa grab want a hashable key for da "
                                "stash! Yousa bring " + kind_of(idx) + "!",
                                node[3])
            if not found:
                raise MesaError("Mesa grab no find dat key '" + fmt(idx)
                                + "' inda da stash! Exsceezme!", node[3])
            return lst[idx]
        if not isinstance(lst, (list, str)):
            raise MesaError("Mesa grab want a list-ting or string-ting! "
                            "Yousa bring " + kind_of(lst) + "!", node[3])
        if not isinstance(idx, int):
            raise MesaError("Mesa grab want a whole numba index! Exsceezme!",
                            node[3])
        try:
            return lst[idx]
        except IndexError:
            raise MesaError("Mesa grab no find dat tings! Da list too short!",
                            node[3])
    if k in ("pop", "popat"):
        lst = eval_expr(node[2], env)
        if not isinstance(lst, list):
            raise MesaError("Mesa take want a list-ting! Yousa bring "
                            + kind_of(lst) + "!", node[3])
        if not lst:
            raise MesaError("Mesa take from empty list-ting! Mesa tink "
                            "dat no good!", node[3])
        if node[1] is None:
            return lst.pop()
        idx = eval_expr(node[1], env)
        if not isinstance(idx, int):
            raise MesaError("Mesa take at want a whole numba index! "
                            "Exsceezme!", node[3])
        try:
            return lst.pop(idx)
        except IndexError:
            raise MesaError("Mesa take no find dat tings! Da list too "
                            "short!", node[3])
    if k == "splitstr":
        s = eval_expr(node[1], env)
        sep = eval_expr(node[2], env)
        if not isinstance(s, str):
            raise MesaError("Mesa break apart only works on string-tings!",
                            node[-1])
        if not isinstance(sep, str):
            raise MesaError("Mesa break apart by onya string-ting separator!",
                            node[-1])
        if sep == "":
            raise MesaError("Mesa no can break apart wiv empty separator!",
                            node[-1])
        return s.split(sep)
    if k == "find":
        x = eval_expr(node[1], env)
        lst = eval_expr(node[2], env)
        if not isinstance(lst, list):
            raise MesaError("Mesa find want a list-ting! Yousa bring "
                            + kind_of(lst) + "!", node[3])
        for i, v in enumerate(lst):
            if v == x:
                return i
        return -1
    if k == "sort":
        lst = eval_expr(node[1], env)
        if not isinstance(lst, list):
            raise MesaError("Mesa line up want a list-ting! Yousa bring "
                            + kind_of(lst) + "!", node[2])
        try:
            return sorted(lst)
        except TypeError:
            raise MesaError("Mesa no can line up mixed tings! Numbas and "
                            "string-tings no go together!", node[2])
    if k == "exists":
        known = node[1] in env or node[1] in GLOBAL_ENV[0]
        return 1 if (known or node[1] in FUNCS) else 0
    if k == "call":
        args = [eval_expr(a, env) for a in node[2]]
        return call_function(node[1], args, node[3])
    if k == "listlit":
        return [eval_expr(e, env) for e in node[1]]
    if k == "stash":
        # [2.4] Mesa mek a stash [wiv K1 V1 ...] - da key-value ting
        stash = {}
        for i in range(0, len(node[1]), 2):
            key = eval_expr(node[1][i], env)
            try:
                stash[key] = eval_expr(node[1][i + 1], env)
            except TypeError:
                raise MesaError("Mesa mek a stash want a hashable key! "
                                "Yousa bring " + kind_of(key) + "!",
                                node[2])
        return stash
    if k == "knowin":
        # [2.4] Mesa know K in S - membership test (stash key or list item)
        cont = eval_expr(node[2], env)
        item = eval_expr(node[1], env)
        if isinstance(cont, dict):
            try:
                return 1 if item in cont else 0
            except TypeError:
                raise MesaError("Mesa know in want a hashable key for da "
                                "stash! Yousa bring " + kind_of(item) + "!",
                                node[3])
        if isinstance(cont, list):
            return 1 if any(v == item for v in cont) else 0
        raise MesaError("Mesa know in want a list-ting or a stash-ting! "
                        "Yousa bring " + kind_of(cont) + "!", node[3])
    if k == "numba":
        a = eval_expr(node[1], env)
        if is_num(a):
            return a
        if isinstance(a, str):
            try:
                return int(a)
            except ValueError:
                try:
                    return float(a)
                except ValueError:
                    raise MesaError("Mesa no mek numba from '" + a
                                    + "'! Yousa bring real numba!", node[2])
        raise MesaError("Mesa no mek numba from " + kind_of(a) + "!", node[2])
    if k == "cut":
        a = as_int(eval_expr(node[1], env))
        b = as_int(eval_expr(node[2], env))
        c = eval_expr(node[3], env)
        if a is None or b is None:
            raise MesaError("Mesa cut out want whole numba bounds! Exsceezme!",
                            node[4])
        if not isinstance(c, (str, list)):
            raise MesaError("Mesa cut out want a string-ting or a list-ting! "
                            "Yousa bring " + kind_of(c) + "!", node[4])
        return c[a:b]
    if k == "whatkind":
        return kind_of(eval_expr(node[1], env))
    if k == "pick":
        a = eval_expr(node[1], env)
        b = eval_expr(node[2], env)
        if not (is_num(a) and is_num(b)):
            raise MesaError("Mesa pick numba want numba bounds! Exsceezme!",
                            node[3])
        return random.randint(int(a), int(b))
    if k == "land":
        a = eval_expr(node[1], env)
        if truthy(a):
            return eval_expr(node[2], env)
        return a
    if k == "lor":
        a = eval_expr(node[1], env)
        if truthy(a):
            return a
        return eval_expr(node[2], env)
    if k == "lnot":
        return 0 if truthy(eval_expr(node[1], env)) else 1
    # comparison node: ("cmp", op, lhs, rhs, line)
    a = eval_expr(node[2], env)
    b = eval_expr(node[3], env)
    return eval_cmp(node[1], a, b, node[4])


def exec_stmts(stmts, env):
    for s in stmts:
        exec_one(s, env)


def exec_one(s, env):
    k = s[0]
    CUR_LINE[0] = s[-1] if s[-1] else CUR_LINE[0]
    if k == "say":
        out = fmt(eval_expr(s[1], env))
        if GUNGAN_SPEAK[0]:
            out = gunganize(out)
        print(out)
    elif k == "keep":
        env[s[2]] = eval_expr(s[1], env)
    elif k == "hear":
        try:
            val = input()
        except EOFError:
            val = ""
        env[s[1]] = val
    elif k == "argv":
        env[s[1]] = list(MESA_ARGV[0])
    elif k == "return":
        raise MesaReturn(eval_expr(s[1], env))
    elif k == "break":
        if LOOP_DEPTH[0] == 0:
            raise MesaError("Mesa stop outside da loop! Yousa stop too early!",
                            s[-1])
        raise MesaBreak()
    elif k == "cont":
        if LOOP_DEPTH[0] == 0:
            raise MesaError("Mesa go on outside da loop! Yousa go on too fast!",
                            s[-1])
        raise MesaContinue()
    elif k == "assert":
        if not truthy(eval_expr(s[1], env)):
            err = MesaError("Mesa no sure dat! Yousa mek it false!", s[-1])
            err.is_assert = True
            raise err
    elif k == "readfile":
        path = eval_expr(s[2], env)
        if not isinstance(path, str):
            raise MesaError("Mesa hear from want a file-name string-ting! "
                            "Yousa bring " + kind_of(path) + "!", s[-1])
        try:
            with open(path, encoding="utf-8") as f:
                env[s[1]] = f.read()
        except OSError:
            raise MesaError("Mesa no find dat file '" + path
                            + "'! Exsceezme!", s[-1])
    elif k == "remember":
        # save da world-session [2.2]: dump every variable as reloadable
        # 'Mesa keep' source, so --repl can pick it up later
        try:
            with open(s[1], "w", encoding="utf-8") as f:
                for name in sorted(env):
                    f.write("Mesa keep " + mesa_lit(env[name])
                            + " in " + name + "\n")
        except OSError:
            raise MesaError("Mesa no can remember to '" + s[1]
                            + "'! Exsceezme!", s[-1])
    elif k == "include":
        path = s[1]
        prefix = s[2]
        try:
            with open(path, encoding="utf-8") as f:
                src = f.read()
        except OSError:
            raise MesaError("Mesa no find dat file '" + path
                            + "'! Exsceezme!", s[-1])
        try:
            prog = compile_program(src)
        except MesaError as e:
            raise MesaError("Inside da included file '" + path + "': "
                            + e.msg, s[-1])
        outer = NS_STACK[-1] if NS_STACK else ""
        if outer:
            prefix = outer + "_" + prefix if prefix else outer
        if prefix:
            prog = rename_prog(prog, prefix)
        NS_STACK.append(prefix or "")
        try:
            register_funcs(prog)
            exec_stmts(prog, env)
        finally:
            NS_STACK.pop()
    elif k == "write":
        val = fmt(eval_expr(s[1], env))
        try:
            with open(s[2], "a" if s[3] else "w", encoding="utf-8") as f:
                f.write(val + "\n")
        except OSError:
            raise MesaError("Mesa no can write to '" + s[2]
                            + "'! Exsceezme!", s[-1])
    elif k == "put":
        lst = eval_expr(s[2], env)
        idx = eval_expr(s[3], env)
        val = eval_expr(s[1], env)
        if isinstance(lst, dict):
            try:
                lst[idx] = val
            except TypeError:
                raise MesaError("Mesa put want a hashable key for da "
                                "stash! Yousa bring " + kind_of(idx) + "!",
                                s[-1])
            return
        if not isinstance(lst, list):
            raise MesaError("Mesa put want a list-ting or a stash-ting! "
                            "Yousa bring " + kind_of(lst) + "!", s[-1])
        if not isinstance(idx, int):
            raise MesaError("Mesa put want a whole numba index! Exsceezme!",
                            s[-1])
        try:
            lst[idx] = val
        except IndexError:
            raise MesaError("Mesa put no find dat spot! Da list too short!",
                            s[-1])
    elif k == "push":
        lst = eval_expr(s[2], env)
        val = eval_expr(s[1], env)
        if not isinstance(lst, list):
            raise MesaError("Mesa push want a list-ting! Yousa bring "
                            + kind_of(lst) + "!", s[-1])
        lst.append(val)
    elif k == "forget":
        # [2.4] Mesa forget K from S - drop a key from da stash
        key = eval_expr(s[1], env)
        cont = eval_expr(s[2], env)
        if not isinstance(cont, dict):
            raise MesaError("Mesa forget want a stash-ting! Yousa bring "
                            + kind_of(cont) + "!", s[-1])
        try:
            del cont[key]
        except (KeyError, TypeError):
            raise MesaError("Mesa forget no find dat key '" + fmt(key)
                            + "' inda da stash! Exsceezme!", s[-1])
    elif k == "callstmt":
        args = [eval_expr(a, env) for a in s[2]]
        call_function(s[1], args, s[-1])
    elif k == "funcdef":
        pass   # registered before run starts (see register_funcs)
    elif k == "if":
        if truthy(eval_expr(s[1], env)):
            exec_stmts(s[2], env)
        elif s[3] is not None:
            exec_stmts(s[3] if isinstance(s[3], list) else [s[3]], env)
    elif k == "try":
        # protect block [2.2]: run da body; if it screech, run da
        # recovery block instead.  MesaError only - break/go-on and
        # returns keep flying right past, zoom zoom.
        try:
            exec_stmts(s[1], env)
        except MesaError:
            if s[2] is not None:
                exec_stmts(s[2], env)
    elif k == "while":
        LOOP_DEPTH[0] += 1
        try:
            while truthy(eval_expr(s[1], env)):
                try:
                    exec_stmts(s[2], env)
                except MesaBreak:
                    break
                except MesaContinue:
                    continue
        finally:
            LOOP_DEPTH[0] -= 1
    elif k == "for":
        var, a, b, step, body = s[1], s[2], s[3], s[4], s[5]
        start = eval_expr(a, env)
        end = eval_expr(b, env)
        if not (is_num(start) and is_num(end)):
            raise MesaError("Mesa zoom zoom need numba for 'from' and 'to'! "
                            "Yousa bring numba!", s[-1])
        if step is None:
            step = 1
        else:
            step = eval_expr(step, env)
            if not is_num(step):
                raise MesaError("Mesa zoom zoom 'by' want numba! Yousa bring "
                                "numba!", s[-1])
            if step == 0:
                raise MesaError("Mesa zoom zoom by zero? No no no! Yousa stop!",
                                s[-1])
        LOOP_DEPTH[0] += 1
        try:
            i = start
            while (i <= end) if step > 0 else (i >= end):
                env[var] = i
                try:
                    exec_stmts(body, env)
                except MesaBreak:
                    break
                except MesaContinue:
                    pass   # 'Mesa go on' - skip rest o' body, den advance
                i += step
        finally:
            LOOP_DEPTH[0] -= 1
    elif k == "foreach":
        var, lstnode, body = s[1], s[2], s[3]
        lst = eval_expr(lstnode, env)
        if isinstance(lst, dict):
            # [2.4] foreach over a stash walks da keys
            items = list(lst.keys())
        elif isinstance(lst, list):
            items = lst
        else:
            raise MesaError("Mesa zoom zoom in want a list-ting or a "
                            "stash-ting! Yousa bring " + kind_of(lst) + "!",
                            s[-1])
        LOOP_DEPTH[0] += 1
        try:
            for item in items:
                env[var] = item
                try:
                    exec_stmts(body, env)
                except MesaBreak:
                    break
                except MesaContinue:
                    continue
        finally:
            LOOP_DEPTH[0] -= 1
    else:
        raise MesaError("Mesa no understand dat utterance!", s[-1])


def register_funcs(prog):
    """Mesa mek all 'Mesa mek a fella' definitions known before running.
    Da fella carries da namespace it was defined inda, so includes
    inside its body compose wiv dat namespace even on later calls."""
    ns = NS_STACK[-1] if NS_STACK else ""
    for s in prog:
        if s[0] == "funcdef":
            name = s[1]
            if name in FUNCS:
                raise MesaError("Mesa mek two '" + name
                                + "' fellas! One fella per name!", s[-1])
            FUNCS[name] = (s[2], s[3], ns)


def rename_prog(stmts, prefix):
    """Give every name inside an included program a namespace prefix, so
    two libraries never collide.  Used by 'Mesa hear from ... as NAME'."""
    def pn(name):
        return prefix + "_" + name

    def walk(x):
        if isinstance(x, list):
            return [walk(i) for i in x]
        if not isinstance(x, tuple) or not x or not isinstance(x[0], str):
            return x
        k = x[0]
        if k == "funcdef":
            return ("funcdef", pn(x[1]), [pn(p) for p in x[2]],
                    walk(x[3]), x[4])
        if k == "keep":
            return ("keep", walk(x[1]), pn(x[2]), x[3])
        if k == "hear":
            return ("hear", pn(x[1]), x[2])
        if k == "readfile":
            # [2.4] da path can be any expression now - walk it so a
            # namespaced include renames da names inside it too
            return ("readfile", pn(x[1]), walk(x[2]), x[3])
        if k == "var":
            return ("var", pn(x[1]), x[2])
        if k == "call":
            return ("call", pn(x[1]), walk(x[2]), x[3])
        if k == "callstmt":
            return ("callstmt", pn(x[1]), walk(x[2]), x[3])
        if k == "argv":
            return ("argv", pn(x[1]), x[2])
        if k == "exists":
            return ("exists", pn(x[1]), x[2])
        if k == "for":
            return ("for", pn(x[1]), walk(x[2]), walk(x[3]),
                    walk(x[4]) if x[4] is not None else None,
                    walk(x[5]), x[6])
        if k == "foreach":
            return ("foreach", pn(x[1]), walk(x[2]), walk(x[3]), x[4])
        return tuple(walk(c) for c in x)

    return [walk(s) for s in stmts]


def mesa_lit(v):
    """Serialize a value back into reloadable MEESA source (used by
    'Mesa remember').  Strings keep dose quote marks (escaped wiv a
    backslash!), and numbas wiv scientific notation ride through
    'Mesa mek numba' so da session reloads exactly."""
    if isinstance(v, bool):
        return "1" if v else "0"
    if isinstance(v, list):
        return ("Mesa mek a list of " + str(len(v)) + " "
                + " ".join(mesa_lit(x) for x in v))
    if isinstance(v, dict):
        # [2.4] stashes reload wiv da 'wiv' pair form
        parts = []
        for key, val in v.items():
            parts.append(mesa_lit(key))
            parts.append(mesa_lit(val))
        return ("Mesa mek a stash wiv " + " ".join(parts)
                if parts else "Mesa mek a stash")
    if is_num(v):
        r = repr(v)
        if isinstance(v, float) and ("e" in r or "inf" in r or "nan" in r):
            # da plain tokenizer no read scientific notation - hand da
            # whole string to 'Mesa mek numba' instead
            return 'Mesa mek numba "' + r + '"'
        return r
    esc = (str(v).replace('\\', '\\\\')
                   .replace('"', '\\"')
                   .replace(chr(13), '\\r')
                   .replace(chr(10), '\\n')
                   .replace(chr(9), '\\t'))
    return '"' + esc + '"'


# ---------------------------------------------------------------------------
# Compilation & main
# ---------------------------------------------------------------------------

def compile_program(source):
    lines = []
    for raw in source.splitlines():
        if raw.lstrip().lower().startswith("da podrace"):
            lines.append("")   # keep line numbers for good error messages
        else:
            lines.append(raw)
    cleaned = "\n".join(lines)
    raw = tokenize(cleaned)
    merge = merge_phrases(raw)
    validate_words(merge)
    return Parser(merge).parse_program()


def show_error(e, source=None):
    loc = "line " + str(e.line) + ": " if e.line else ""
    print("MesaError: " + loc + e.msg + "   [MEESA " + __version__ + "]")
    if source is not None and e.line:
        lines = source.splitlines()
        if 1 <= e.line <= len(lines):
            print("  da line: " + lines[e.line - 1])


def run(source):
    FUNCS.clear()
    prog = compile_program(source)
    register_funcs(prog)
    GLOBAL_ENV[0] = {}
    exec_stmts(prog, GLOBAL_ENV[0])
    return prog


_REPL_FAIL = object()


def try_eval_expr_text(text, env):
    """REPL QoL [2.1]: if da buffer is a bare expression, eval it so
    yousa can tink wiv numbas.  Returns _REPL_FAIL if it was not a
    pure expression (or eval went bad) so da caller falls back to
    da normal error path."""
    try:
        lines = []
        for raw in text.splitlines():
            if raw.lstrip().lower().startswith("da podrace"):
                lines.append("")
            else:
                lines.append(raw)
        raw = tokenize("\n".join(lines))
        merge = merge_phrases(raw)
        validate_words(merge)
        p = Parser(merge)
        node = p.parse_expr()
        if p.peek() is not None:
            return _REPL_FAIL    # leftover tings - not a bare expression
        return eval_expr(node, env)
    except (MesaError, RecursionError):
        return _REPL_FAIL


HISTFILE = ".mesa_history"    # REPL history lives here [2.2]
HIST_MAX = 200


def repl_input(hist):
    """Read one REPL line.  Wiv arrow-key history when da terminal
    allows it; plain input() when tings are piped (CI, pipes, ...)."""
    if not sys.stdin.isatty():
        return input("Mesa tink: ")
    try:
        import msvcrt
    except ImportError:
        msvcrt = None
    if msvcrt is None:
        try:
            import readline
            readline.set_auto_history(False)
            readline.clear_history()
            for h in hist[-HIST_MAX:]:
                if h.strip():
                    readline.add_history(h)
        except ImportError:
            readline = None
        if readline is None:
            return input("Mesa tink: ")
        line = input("Mesa tink: ")
        if line.strip():
            readline.add_history(line)
        return line
    # Windows console: raw-mode arrow navigation through da history
    idx = len(hist)
    buf = ""
    prompt = "Mesa tink: "
    shown = 0          # length of da line we last drew, for redrawing
    while True:
        shown_line = prompt + buf
        sys.stdout.write("\r" + shown_line)
        if shown > len(shown_line):
            # scrub da stale tail of a longer previous line
            sys.stdout.write(" " * (shown - len(shown_line)) + "\b")
        sys.stdout.flush()
        shown = len(shown_line)
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):
            code = msvcrt.getwch()
            if code == "H" and idx > 0:
                idx -= 1
                buf = hist[idx] if 0 <= idx < len(hist) else ""
            elif code == "P" and idx < len(hist) - 1:
                idx += 1
                buf = hist[idx] if 0 <= idx < len(hist) else ""
            continue
        if ch in ("\r", "\n"):
            sys.stdout.write("\n")
            sys.stdout.flush()
            return buf
        if ch == "\x03":
            raise KeyboardInterrupt
        if ch == "\x1a":
            # Ctrl-Z on Windows means EOF, same as Ctrl-D
            sys.stdout.write("\n")
            raise EOFError
        if ch in ("\x08", "\x7f"):
            buf = buf[:-1]
        elif ch >= " ":
            buf += ch


def repl(env=None):
    print("Mesa jarjar jarjar meesa!  Da Gungan REPL.")
    print("Mesa tink one line at a time - blocks keep going until 'Mesa finish'.")
    print("Type a bare expression too - mesa show yousa da value!")
    print("Mesa finish da session wiv Ctrl-D (or Ctrl-Z plus Enter on Windows).")
    if env is None:
        GLOBAL_ENV[0] = {}
        env = GLOBAL_ENV[0]
    hist = []
    try:
        with open(HISTFILE, encoding="utf-8") as f:
            hist = f.read().splitlines()[-HIST_MAX:]
    except OSError:
        pass
    buffer = ""
    while True:
        try:
            line = repl_input(hist)
            if line.strip():
                hist.append(line)
                try:
                    with open(HISTFILE, "w", encoding="utf-8") as f:
                        f.write("\n".join(hist[-HIST_MAX:]) + "\n")
                except OSError:
                    pass
        except (EOFError, KeyboardInterrupt):
            print()
            print("Mesa say so long! Zoom zoom!")
            return 0
        buffer += line + "\n"
        try:
            prog = compile_program(buffer)
        except MesaError as e:
            if "never end" in e.msg:
                continue    # incomplete block - wait for more lines
            result = try_eval_expr_text(buffer, env)
            if result is not _REPL_FAIL:
                print(fmt(result))
                buffer = ""
                continue
            show_error(e, buffer)
            buffer = ""
            continue
        except RecursionError:
            print("Mesa mek lots of nesting! Mesa head hurt!")
            buffer = ""
            continue
        try:
            register_funcs(prog)
            exec_stmts(prog, env)
        except MesaError as e:
            show_error(e, buffer)
        except KeyboardInterrupt:
            print()
            print("Mesa stop! Yousa stop da machine!")
        except RecursionError:
            print("Mesa mek lots of nesting! Mesa head hurt!")
        finally:
            buffer = ""


USAGE = """Mesa jarjar jarjar meesa!
MEESA __VER__ - da Gungan Programming Language
Da programming language where every word is a Jar Jar Binks quote.

Usage:
  python meesa.py da_program.mesa   run a program
                                    [2.2: extra args go to da program]
  python meesa.py                   da Gungan REPL (interactive)
  python meesa.py --check FILE      parse-check only, no run
  python meesa.py --trace FILE      run wiv full error dump on error
  python meesa.py --repl [FILE]     REPL, preloaded wiv FILE first [2.1]
  python meesa.py --format FILE     pretty-print a program [2.1]
  python meesa.py --lint FILE       warn about smelly tings [2.2]
  python meesa.py --phonetic FILE   Gungan phoneticizer [2.2]
  python meesa.py --version         show da version
  python meesa.py --help            dis here

Exit codes [2.1]:
  0  all good, zoom zoom
  1  runtime error (bad numba, grab past da end, ...)
  2  usage error (bad flag, file not found, ...)
  3  parse error (syntax, unknown utterance, ...)
  4  'Mesa sure dat' assertion failed"""


def lint_source(source):
    """--lint [2.2]: warn about smelly tings.  Never fails - just
    judges, zoom zoom."""
    problems = []
    for i, raw in enumerate(source.splitlines(), 1):
        if raw != raw.rstrip():
            problems.append((i, "trailing whitespace"))
        indent = raw[:len(raw) - len(raw.lstrip())]
        if "\t" in indent:
            problems.append((i, "tab in indentation - use spaces, zoom zoom"))
        if len(raw) > 100:
            problems.append((i, "long line (" + str(len(raw)) + " chars)"))
    if source and not source.endswith("\n"):
        problems.append((0, "file no end wiv a newline"))
    return problems


PHONETIC_WORDS = {
    "mesa": "mee-sah", "say": "sah", "keep": "kip", "hear": "heer",
    "ting": "ting", "tings": "tings", "yousa": "yoo-sah",
    "wesa": "weh-sah", "mek": "mek", "a": "uh", "fella": "fella",
    "list": "list", "of": "uv", "numba": "num-bah", "big": "big",
    "lots": "lots", "stop": "stop", "go": "go", "on": "on",
    "sure": "shur", "dat": "dat", "tink": "tink", "else": "els",
    "zoom": "zoom", "finish": "fin-ish", "add": "ad", "take": "tek",
    "away": "uh-way", "last": "last", "at": "at", "find": "fynd",
    "line": "lyne", "up": "up", "know": "no", "remember": "ri-mem-ber",
    "all": "awl", "write": "ryte", "put": "put", "push": "push",
    "and": "an", "den": "den", "or": "or", "no": "no", "call": "kawl",
    "grab": "grab", "cut": "kut", "out": "out", "what": "wut",
    "kind": "kynd", "how": "how", "many": "man-ee", "pick": "pik",
    "make": "mayk", "right": "ryte", "split": "split",
    "clean": "kleen", "leftover": "left-oh-ver", "join": "joyn",
    "da": "dah", "podrace": "pod-race", "wiv": "wiv", "in": "in",
    "to": "too", "from": "frum", "if": "iff", "more": "mor",
    "less": "less", "same": "saym", "as": "az", "de": "day",
    "again": "uh-gen", "by": "by", "true": "troo", "false": "fawls",
    "not": "not", "is": "iz", "jarjar": "jar-jar", "gungan": "gun-gun",
}


def phonetic_source(source):
    """--phonetic [2.2]: da Gungan phoneticizer.  Not a compiler -
    just da sound of da language, written down."""
    # comment lines can hold string-tings dat confuse da tokenizer -
    # blank dem out but keep da line positions for da output
    clean = "\n".join(
        "" if ln.strip().lower().startswith("da podrace") else ln
        for ln in source.splitlines())
    tokens = merge_phrases(tokenize(clean))
    nlines = source.count("\n")
    if not source.endswith("\n"):
        nlines += 1
    nlines = max(nlines, 1)
    out = [""] * nlines
    for t in tokens:
        if t[0] == "PHRASE":
            ln = t[3]
            piece = " ".join(PHONETIC_WORDS.get(w, w) for w in t[2].split())
        elif t[0] == "WORD":
            ln = t[2]
            piece = PHONETIC_WORDS.get(t[1].lower(), t[1])
        else:
            ln = t[2]
            piece = str(t[1])
        if 1 <= ln <= nlines:
            out[ln - 1] = ((out[ln - 1] + " " + piece)
                           if out[ln - 1] else piece)
    return "\n".join(out) + "\n"


GUNGAN_WORDS = {
    # da runtime phoneticizer's vocabulary [2.4] - words dat come out
    # more Gungan when da flag is on
    "you": "yousa", "your": "yousa", "yours": "yousa", "you're": "yousa",
    "i": "mesa", "me": "mesa", "my": "mesa", "mine": "mesa",
    "the": "da", "is": "de", "are": "de", "was": "de", "were": "de",
    "very": "sa-woom", "good": "sa-woom", "great": "sa-woom",
    "nice": "sa-woom", "cool": "sa-woom", "wow": "sa-woom",
    "yes": "sa-woom", "amazing": "sa-woom", "awesome": "sa-woom",
    "hello": "Yousaesa", "thanks": "poochoo", "thank": "poochoo",
    "please": "exsceezme", "man": "binks", "guy": "fella",
    "guys": "fellas", "friend": "fella", "friends": "fellas",
    "thing": "ting", "things": "tings", "work": "dooting",
    "problem": "smelly ting", "problems": "smelly tings",
    "world": "galaxy", "money": "watto-bits", "happy": "sa-woom",
}


def gunganize(text):
    """--gungan [2.4]: da runtime phoneticizer.  Not source-level like
    --phonetic - dis dresses da program's spoken tings while it runs.
    Words keep dose capital letters; punctuation rides along free."""
    out = []
    for piece in re.split(r"([A-Za-z']+)", text):
        if piece and piece[0].isalpha():
            rep = GUNGAN_WORDS.get(piece.lower())
            if rep is None:
                out.append(piece)
            elif piece[0].isupper() and " " not in rep:
                out.append(rep.capitalize())
            else:
                out.append(rep)
        else:
            out.append(piece)
    return "".join(out)


def format_source(source):
    """--format [2.1]: conservative pretty-print.  Da rules: strip
    trailing whitespace, collapse runso' blank lines down to one,
    and make sure da file ends wiv a newline.  Indentation is sacred
    (it means blocks!), so mesa never touches it."""
    out = []
    blanks = 0
    for raw in source.splitlines():
        line = raw.rstrip()
        if line.strip() == "":
            blanks += 1
            if blanks > 1:
                continue
            out.append("")
        else:
            blanks = 0
            out.append(line)
    return "\n".join(out) + "\n"


def main():
    argv = sys.argv[1:]
    trace = False
    check = False
    fmt_mode = False
    lint_mode = False
    phon_mode = False
    repl_mode = False
    gungan_mode = False
    positional = []
    for i, a in enumerate(argv):
        al = a.lower()
        if al in ("-h", "--help"):
            print(USAGE.replace("__VER__", __version__))
            return 0
        if al == "--version":
            print("MEESA " + __version__ + " - da Gungan Programming Language")
            return 0
        if al == "--check":
            check = True
            continue
        if al == "--trace":
            trace = True
            continue
        if al == "--format":
            fmt_mode = True
            continue
        if al == "--lint":
            lint_mode = True
            continue
        if al == "--phonetic":
            phon_mode = True
            continue
        if al == "--gungan":
            gungan_mode = True
            continue
        if al == "--repl":
            repl_mode = True
            continue
        if al.startswith("-"):
            print("Mesa no understand dat flag '" + a + "'! Exsceezme!")
            return 2
        # da first filename ends interpreter options - everything from
        # here on belongs to da program (its own args, negative numbas,
        # flags dat meesa no should eat, ...)
        positional.extend(argv[i:])
        break
    # --gungan speaks for any mode dat runs tings (file or REPL)
    GUNGAN_SPEAK[0] = gungan_mode

    if fmt_mode:
        if len(positional) != 1:
            print("Mesa want ONE program file to format! Exsceezme!")
            return 2
        try:
            with open(positional[0], encoding="utf-8") as f:
                source = f.read()
        except OSError:
            print("Mesa no find dat file! Exsceezme!")
            return 2
        sys.stdout.write(format_source(source))
        return 0

    if lint_mode:
        if len(positional) != 1:
            print("Mesa want ONE program file to lint! Exsceezme!")
            return 2
        try:
            with open(positional[0], encoding="utf-8") as f:
                source = f.read()
        except OSError:
            print("Mesa no find dat file! Exsceezme!")
            return 2
        problems = lint_source(source)
        if not problems:
            print("Mesa sure dat " + positional[0] + " clean! "
                  "Da podrace is good.")
            return 0
        for ln, msg in problems:
            where = ("line " + str(ln)) if ln else "da end o' file"
            print(where + ": " + msg)
        print("Mesa find " + str(len(problems)) + " smelly tings!")
        return 0

    if phon_mode:
        if len(positional) != 1:
            print("Mesa want ONE program file to phoneticize! Exsceezme!")
            return 2
        try:
            with open(positional[0], encoding="utf-8") as f:
                source = f.read()
        except OSError:
            print("Mesa no find dat file! Exsceezme!")
            return 2
        try:
            phon = phonetic_source(source)
        except MesaError as e:
            show_error(e, source)
            return 3
        sys.stdout.write(phon)
        return 0

    if repl_mode:
        env = GLOBAL_ENV[0] = {}
        if positional:
            path = positional[0]
            MESA_ARGV[0] = positional[1:]
            try:
                with open(path, encoding="utf-8") as f:
                    source = f.read()
            except OSError:
                print("Mesa no find dat file! Exsceezme!")
                return 2
            try:
                prog = compile_program(source)
                register_funcs(prog)
            except MesaError as e:
                show_error(e, source)
                return 3
            try:
                exec_stmts(prog, env)
            except MesaError as e:
                show_error(e, source)
                return 4 if getattr(e, "is_assert", False) else 1
        return repl(env)

    if not positional:
        return repl()
    path = positional[0]
    MESA_ARGV[0] = positional[1:]
    try:
        with open(path, encoding="utf-8") as f:
            source = f.read()
    except OSError:
        print("Mesa no find dat file! Exsceezme!")
        return 2
    if check:
        try:
            compile_program(source)
            print("Mesa sure dat " + path + " parses fine! Da podrace is clean.")
            return 0
        except MesaError as e:
            show_error(e, source)
            return 3
    prog = None
    try:
        prog = compile_program(source)
        register_funcs(prog)
    except MesaError as e:
        show_error(e, source)
        if trace:
            traceback.print_exc(file=sys.stderr)
            print("AST: " + repr(prog), file=sys.stderr)
        return 3
    try:
        GLOBAL_ENV[0] = {}
        exec_stmts(prog, GLOBAL_ENV[0])
        return 0
    except MesaError as e:
        show_error(e, source)
        if trace:
            traceback.print_exc(file=sys.stderr)
            print("AST: " + repr(prog), file=sys.stderr)
        return 4 if getattr(e, "is_assert", False) else 1
    except RecursionError:
        print("Mesa mek lots of nesting! Mesa head hurt!")
        if trace:
            traceback.print_exc(file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
