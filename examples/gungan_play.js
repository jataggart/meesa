/*
 * DA GUNGAN PLAYGROUND - a MEESA interpreter subset dat rides in da browser
 * ============================================================== [2.4]
 * Pure vanilla JS, zero dependencies.  Supports da sacred tings:
 *   say, keep, hear, tink/or else/else tink, zoom zoom (for + foreach),
 *   keep mek dis happen (while), mek a fella (functions), mek dis (return),
 *   stop, go on, sure dat, put, push, forget,
 *   stash-tings, list-tings, numba-tings, string-tings, arithmetic, joins,
 *   grabs, cut outs, splits, knows, finds, takes, line up, calls,
 *   pick numba, what kind.
 * No includes, no file writes, no remember - da browser sandbox says no.
 */
"use strict";

/* ---------------------------------------------------------- da utterances */
var KEYWORDS = {
  "mesa say": "SAY", "mesa keep": "KEEP", "mesa hear": "HEAR",
  "mesa mek a fella": "FUNCDEF", "mesa mek dis": "RETURN",
  "mesa stop": "BREAK", "mesa go on": "CONTINUE",
  "mesa sure dat": "ASSERT", "mesa hear from": "INCLUDE",
  "mesa hear da tings": "ARGV", "mesa hear if": "TRY",
  "mesa write": "WRITE", "mesa put": "PUT", "mesa push": "PUSH",
  "mesa call": "CALL", "mesa take last from": "POP",
  "mesa take at": "POPAT", "mesa find": "FIND", "mesa line up": "SORT",
  "mesa know": "EXISTS", "mesa remember all in": "REMEMBER",
  "mesa break apart": "SPLITSTR", "mesa mek a stash": "STASHLIT",
  "mesa forget": "FORGET",
  "de same as": "EQ", "no de same as": "NEQ", "less den": "LT",
  "more den": "GT", "less den or de same as": "LE",
  "more den or de same as": "GE",
  "mesa and den": "AND", "mesa or den": "OR", "mesa no": "NOT",
  "mesa tink": "IF", "mesa or else": "ELSE", "mesa else tink": "ELSEIF",
  "mesa keep mek dis happen": "WHILE", "mesa zoom zoom": "FOR",
  "mesa finish": "FINISH", "da podrace": "COMMENT",
  "mesa add": "ADD", "mesa take away": "SUB", "mesa mek lots": "MUL",
  "mesa split": "DIV", "mesa split clean": "FLOORDIV",
  "mesa leftover": "MOD", "mesa join": "JOIN", "mesa mek big": "POW",
  "mesa make right": "ABS", "mesa how many tings": "LEN",
  "mesa cut out": "CUTOUT", "mesa what kind": "WHATKIND",
  "mesa pick numba": "PICK", "mesa grab": "GRAB",
  "mesa mek a list of": "LISTLIT", "mesa mek numba": "NUMBA"
};
var BINARY = ["ADD","SUB","MUL","DIV","FLOORDIV","MOD","POW"];
var CMP = ["EQ","NEQ","LT","GT","LE","GE"];
var NAMEABLE = ["yousa","wesa","zoom","binks","gungan","gunga","otoh",
  "dooting","jar","jarjar","fella","dings","tings","watto","masa","boss",
  "king","queen","padme","naboo","acklay","ackla","hobbie","runa",
  "kitwista","sala"];

function merr(msg, line) {
  var e = new Error(msg);
  e.mesaLine = line || null;
  throw e;
}

/* -------------------------------------------------------------- da lexer */
function stripComments(src) {
  // jus' like Python's compile_program: any line dat starts wiv
  // 'da podrace' (colon and all!) becomes empty - line numbers stay
  // intact for good error messages
  var lines = src.split("\n"), out = [];
  for (var li = 0; li < lines.length; li++) {
    out.push(/^\s*da podrace/i.test(lines[li]) ? "" : lines[li]);
  }
  return out.join("\n");
}

function tokenize(src) {
  var raw = [], line = 1, i = 0, n = src.length;
  while (i < n) {
    var c = src[i];
    if (c === "\n") { line++; i++; continue; }
    if (c === " " || c === "\t" || c === "\r") { i++; continue; }
    if (c === '"') {
      var buf = "", j = i + 1;
      while (j < n && src[j] !== '"') {
        if (src[j] === "\\" && j + 1 < n && "ntr\\\"'".indexOf(src[j+1]) >= 0) {
          var esc = src[j+1];
          buf += esc === "n" ? "\n" : esc === "t" ? "\t" : esc === "r" ? "\r" : esc;
          j += 2;
        } else { buf += src[j]; j++; }
      }
      if (j >= n) merr("Mesa no find da end of dat string! Exsceezme!", line);
      raw.push(["STR", buf, line]);
      i = j + 1;
    } else if ((c >= "0" && c <= "9") || (c === "-" && i+1 < n && src[i+1] >= "0" && src[i+1] <= "9")) {
      var j2 = i;
      if (src[j2] === "-") j2++;
      while (j2 < n && src[j2] >= "0" && src[j2] <= "9") j2++;
      if (src[j2] === "." && src[j2+1] >= "0" && src[j2+1] <= "9") {
        j2++;
        while (j2 < n && src[j2] >= "0" && src[j2] <= "9") j2++;
      }
      var text = src.slice(i, j2);
      raw.push(["NUM", text.indexOf(".") >= 0 ? parseFloat(text) : parseInt(text, 10), line]);
      i = j2;
    } else {
      var j3 = i;
      while (j3 < n && " \t\r\n".indexOf(src[j3]) < 0) j3++;
      raw.push(["WORD", src.slice(i, j3), line]);
      i = j3;
    }
  }
  return raw;
}

function mergePhrases(raw) {
  var byFirst = {};
  Object.keys(KEYWORDS).forEach(function (ph) {
    var ws = ph.split(" ");
    if (!byFirst[ws[0]]) byFirst[ws[0]] = [];
    byFirst[ws[0]].push([ws.length, ph, ws]);
  });
  Object.keys(byFirst).forEach(function (k) {
    byFirst[k].sort(function (a, b) { return b[0] - a[0]; });
  });
  var out = [], i = 0;
  while (i < raw.length) {
    var t = raw[i];
    if (t[0] !== "WORD") { out.push(t); i++; continue; }
    var w = t[1].toLowerCase(), matched = null;
    var cands = byFirst[w] || [];
    for (var ci = 0; ci < cands.length; ci++) {
      var ln = cands[ci][0], ws = cands[ci][2];
      if (i + ln <= raw.length) {
        var ok = true;
        for (var k = 0; k < ln; k++) {
          if (raw[i+k][0] !== "WORD" || raw[i+k][1].toLowerCase() !== ws[k]) { ok = false; break; }
        }
        if (ok) { matched = cands[ci][1]; break; }
      }
    }
    if (matched) { out.push(["PHRASE", KEYWORDS[matched], matched, t[2]]); i += matched.split(" ").length; }
    else { out.push(t); i++; }
  }
  return out;
}

/* -------------------------------------------------------------- da parser */
function Parser(tokens) { this.toks = tokens; this.i = 0; }
Parser.prototype.peek = function (k) { return this.toks[this.i + (k || 0)] || null; };
Parser.prototype.adv = function () { var t = this.toks[this.i]; this.i++; return t; };
Parser.prototype.error = function (msg, tok) {
  merr(msg + (tok && tok[2] ? "  [da line " + tok[2] + "]" : ""), tok ? tok[2] : null);
};
Parser.prototype.expectWord = function (w) {
  var t = this.peek();
  if (!t || t[0] !== "WORD" || t[1].toLowerCase() !== w) {
    this.error("Mesa expect '" + w + "' but mesa get " + (t ? "'" + t[1] + "'" : "nothing") + "! Exsceezme!", t);
  }
  return this.adv();
};
Parser.prototype.expectName = function () {
  var t = this.peek();
  if (!t || t[0] !== "WORD") this.error("Mesa expect a Gungan name here!", t);
  var low = t[1].toLowerCase(), head = low.split("_")[0];
  if (NAMEABLE.indexOf(low) < 0 && (low.indexOf("_") < 0 || NAMEABLE.indexOf(head) < 0)) {
    this.error("Mesa no know da name '" + t[1] + "'! Names must be Gungan names!", t);
  }
  return this.adv()[1].toLowerCase();
};

Parser.prototype.parseProgram = function () {
  var stmts = [];
  while (this.peek()) stmts.push(this.parseStatement());
  return stmts;
};

Parser.prototype.parseBranch = function () {
  var stmts = [];
  while (true) {
    var t = this.peek();
    if (!t) this.error("Mesa no find da 'Mesa finish'! Da block never end!");
    if (t[0] === "PHRASE" && (t[1] === "FINISH" || t[1] === "ELSE")) {
      var tok = this.adv();
      return [stmts, tok[1]];
    }
    stmts.push(this.parseStatement());
  }
};

Parser.prototype.parseElseifBody = function () {
  var stmts = [];
  while (true) {
    var t = this.peek();
    if (!t) this.error("Mesa no find da 'Mesa finish'! Da block never end!");
    if (t[0] === "PHRASE" && (t[1] === "FINISH" || t[1] === "ELSE" || t[1] === "ELSEIF")) return stmts;
    stmts.push(this.parseStatement());
  }
};

Parser.prototype.parseStatement = function () {
  var t = this.peek();
  if (!t) this.error("Mesa no get no utterance!");
  if (t[0] !== "PHRASE") {
    this.error(t[0] === "WORD"
      ? "Mesa no understand: every utterance must start with a sacred phrase!"
      : "Mesa no understand dis floating ting! Exsceezme!", t);
  }
  var kw = t[1], line = t[3];
  this.adv();

  if (kw === "INCLUDE" || kw === "WRITE" || kw === "REMEMBER" || kw === "ARGV" || kw === "TRY") {
    this.error("Dat utterance no ride in da browser sandbox! Da Gungans say no!", t);
  }
  if (kw === "SAY") return ["say", this.parseExpr(), line];
  if (kw === "KEEP") {
    var e = this.parseExpr();
    this.expectWord("in");
    return ["keep", e, this.expectName(), line];
  }
  if (kw === "HEAR") {
    var name = this.expectName();
    var t2 = this.peek();
    if (t2 && t2[0] === "WORD" && t2[1].toLowerCase() === "from") {
      this.error("Mesa hear from no ride in da browser sandbox!", t);
    }
    return ["hear", name, line];
  }
  if (kw === "RETURN") return ["return", this.parseExpr(), line];
  if (kw === "BREAK") return ["break", line];
  if (kw === "CONTINUE") return ["cont", line];
  if (kw === "ASSERT") return ["assert", this.parseExpr(), line];
  if (kw === "PUT") {
    var v = this.parseTerm(); this.expectWord("in");
    var l = this.parseTerm(); this.expectWord("at");
    return ["put", v, l, this.parseTerm(), line];
  }
  if (kw === "PUSH") {
    var pv = this.parseTerm(); this.expectWord("in");
    return ["push", pv, this.parseTerm(), line];
  }
  if (kw === "FORGET") {
    var fk = this.parseTerm(); this.expectWord("from");
    return ["forget", fk, this.parseTerm(), line];
  }
  if (kw === "CALL") {
    var cname = this.expectName();
    return ["callstmt", cname, this.parseCallArgs(line), line];
  }
  if (kw === "FUNCDEF") {
    this.error("'Mesa mek a fella' belong at da top level of da program!", t);
  }
  if (kw === "ELSEIF") {
    // same diagnostic as da Python parser - 'Mesa else tink' only
    // rides inside da 'Mesa or else' region of an if chain
    this.error("'Mesa else tink' belong after 'Mesa or else'! Yousa mek it wrong!", t);
  }
  if (kw === "COMMENT") {
    // da stripComments pre-pass eats da line-start ones; dis one is
    // for a mid-line 'da podrace' - same error as da Python parser
    this.error("'Da podrace' only good for comments at da start of a line!", t);
  }
  if (kw === "IF") {
    var cond = this.parseExpr();
    var thenB = this.parseBranch();
    var body = thenB[0], ended = thenB[1];
    var elseB = null;
    if (ended === "ELSE") {
      var chain = [], defaultB = null, sawFinal = false;
      while (true) {
        var t3 = this.peek();
        if (!t3) this.error("Mesa no find da 'Mesa finish'! Da block never end!");
        if (t3[0] === "PHRASE" && t3[1] === "FINISH") { this.adv(); break; }
        if (t3[0] === "PHRASE" && t3[1] === "ELSE") {
          if (sawFinal) this.error("Mesa no can have two 'Mesa or else' for one 'Mesa tink'!", t3);
          this.adv(); sawFinal = true; defaultB = [];
          while (true) {
            var t4 = this.peek();
            if (!t4) this.error("Mesa no find da 'Mesa finish'! Da block never end!");
            if (t4[0] === "PHRASE" && t4[1] === "FINISH") { this.adv(); break; }
            if (t4[0] === "PHRASE" && t4[1] === "ELSEIF") {
              this.error("'Mesa else tink' after da final 'Mesa or else' no good!", t4);
            }
            defaultB.push(this.parseStatement());
          }
          break;
        }
        if (t3[0] === "PHRASE" && t3[1] === "ELSEIF") {
          if (sawFinal) this.error("'Mesa else tink' after da final 'Mesa or else' no good!", t3);
          this.adv();
          var ec = this.parseExpr();
          var eb = this.parseElseifBody();
          chain.push([ec, eb]);
          continue;
        }
        if (defaultB === null) defaultB = [];
        defaultB.push(this.parseStatement());
      }
      if (chain.length) {
        var node = defaultB;
        for (var ci = chain.length - 1; ci >= 0; ci--) node = ["if", chain[ci][0], chain[ci][1], node, line];
        elseB = node ? [node] : [];
      } else {
        elseB = defaultB || [];
      }
    }
    return ["if", cond, body, elseB, line];
  }
  if (kw === "WHILE") {
    var wc = this.parseExpr();
    var wb = this.parseBranch();
    if (wb[1] === "ELSE") this.error("'Mesa or else' only good for 'Mesa tink'!", t);
    return ["while", wc, wb[0], line];
  }
  if (kw === "FOR") {
    var fv = this.expectName();
    var t5 = this.peek();
    if (t5 && t5[0] === "WORD" && t5[1].toLowerCase() === "in") {
      this.adv();
      var lst = this.parseExpr();
      var fb = this.parseBranch();
      if (fb[1] === "ELSE") this.error("'Mesa or else' only good for 'Mesa tink'!", t);
      return ["foreach", fv, lst, fb[0], line];
    }
    this.expectWord("from");
    var a = this.parseExpr();
    this.expectWord("to");
    var b = this.parseExpr();
    var step = null;
    var t6 = this.peek();
    if (t6 && t6[0] === "WORD" && t6[1].toLowerCase() === "by") {
      this.adv();
      step = this.parseExpr();
    }
    var nb = this.parseBranch();
    if (nb[1] === "ELSE") this.error("'Mesa or else' only good for 'Mesa tink'!", t);
    return ["for", fv, a, b, step, nb[0], line];
  }
  this.error("Mesa no understand dat utterance!", t);
};

Parser.prototype.parseCallArgs = function (callLine) {
  var args = [];
  while (true) {
    var t = this.peek();
    if (!t) break;
    var tline = t[0] === "PHRASE" ? t[3] : t[2];
    if (callLine !== null && tline !== callLine) break;
    if (t[0] === "NUM" || t[0] === "STR" || t[0] === "WORD") {
      if (t[0] === "WORD" && ["in","to","from","by","at","wiv"].indexOf(t[1].toLowerCase()) >= 0) break;
      args.push(this.parseAtom());
    } else break;
  }
  return args;
};

/* ------------------------------------------------------------ da grammar */
Parser.prototype.parseExpr = function () { return this.parseOr(); };
Parser.prototype.parseOr = function () {
  var node = this.parseAnd();
  while (this.peekKind("OR")) { this.adv(); node = ["land", "or", node, this.parseAnd()]; }
  return node;
};
Parser.prototype.parseAnd = function () {
  var node = this.parseNot();
  while (this.peekKind("AND")) { this.adv(); node = ["land", "and", node, this.parseNot()]; }
  return node;
};
Parser.prototype.parseNot = function () {
  if (this.peekKind("NOT")) { this.adv(); return ["not", this.parseNot()]; }
  return this.parseCmp();
};
Parser.prototype.peekKind = function (k) {
  var t = this.peek();
  return !!(t && t[0] === "PHRASE" && t[1] === k);
};
Parser.prototype.parseCmp = function () {
  var node = this.parseTerm();
  while (true) {
    var t = this.peek();
    if (t && t[0] === "PHRASE" && CMP.indexOf(t[1]) >= 0) {
      this.adv();
      node = ["cmp", t[1], node, this.parseTerm(), t[3]];
    } else break;
  }
  return node;
};
Parser.prototype.startsTerm = function () {
  var t = this.peek();
  if (!t) return false;
  if (t[0] === "NUM" || t[0] === "STR") return true;
  if (t[0] === "PHRASE") {
    if (t[1] === "CALL" || BINARY.indexOf(t[1]) >= 0) return true;
    return ["ABS","LEN","PICK","GRAB","POP","POPAT","FIND","SORT","EXISTS",
            "STASHLIT","LISTLIT","NUMBA","CUTOUT","WHATKIND","JOIN","SPLITSTR"].indexOf(t[1]) >= 0;
  }
  if (t[0] === "WORD") return ["in","to","from","by","at","wiv"].indexOf(t[1].toLowerCase()) < 0;
  return false;
};
Parser.prototype.parseTerm = function () {
  var t = this.peek();
  if (t && t[0] === "PHRASE") {
    var k = t[1], line = t[3];
    if (k === "JOIN") {
      this.adv();
      var node = this.parseTerm();
      while (this.startsTerm()) node = ["bin", "JOIN", node, this.parseTerm(), line];
      return node;
    }
    if (k === "SPLITSTR") {
      this.adv();
      var s = this.parseTerm(); this.expectWord("by");
      return ["splitstr", s, this.parseTerm(), line];
    }
    if (BINARY.indexOf(k) >= 0) {
      this.adv();
      return ["bin", k, this.parseTerm(), this.parseTerm(), line];
    }
    if (k === "ABS" || k === "LEN") {
      this.adv();
      return ["un", k, this.parseTerm(), line];
    }
    if (k === "PICK") {
      this.adv(); this.expectWord("from");
      var pa = this.parseTerm(); this.expectWord("to");
      return ["pick", pa, this.parseTerm(), line];
    }
    if (k === "GRAB") {
      this.adv();
      var gi = this.parseTerm(); this.expectWord("from");
      return ["grab", gi, this.parseTerm(), line];
    }
    if (k === "POP") {
      this.adv();
      var popList = this.parseTerm();
      return ["pop", null, popList, line];
    }
    if (k === "POPAT") {
      this.adv();
      var popIx = this.parseTerm();
      this.expectWord("from");
      var popList2 = this.parseTerm();
      return ["popat", popIx, popList2, line];
    }
    if (k === "FIND") {
      this.adv();
      var findVal = this.parseTerm();
      this.expectWord("in");
      var findList = this.parseTerm();
      return ["find", findVal, findList, line];
    }
    if (k === "SORT") {
      this.adv();
      var sortList = this.parseTerm();
      return ["sort", sortList, line];
    }
    if (k === "EXISTS") {
      this.adv();
      var item = this.parseTerm();
      var t7 = this.peek();
      if (t7 && t7[0] === "WORD" && t7[1].toLowerCase() === "in") {
        this.adv();
        return ["knowin", item, this.parseTerm(), line];
      }
      if (item[0] !== "var") this.error("Mesa know want a Gungan name!", t7);
      return ["exists", item[1], line];
    }
    if (k === "CALL") {
      this.adv();
      var cname = this.expectName();
      return ["call", cname, this.parseCallArgs(line), line];
    }
    if (k === "LISTLIT") {
      this.adv();
      var t8 = this.peek();
      if (!t8 || t8[0] !== "NUM" || t8[1] % 1 !== 0) this.error("Mesa mek a list of want a whole numba count!", t8);
      var count = t8[1]; this.adv();
      if (count < 0) this.error("Mesa no can mek negative list! Yousa bad!", t8);
      var elems = [];
      for (var ei = 0; ei < count; ei++) elems.push(this.parseTerm());
      return ["listlit", elems, line];
    }
    if (k === "STASHLIT") {
      this.adv();
      var pairs = [];
      var t9 = this.peek();
      if (t9 && t9[0] === "WORD" && t9[1].toLowerCase() === "wiv") {
        this.adv();
        var wline = t9[2];
        while (this.startsTerm()) {
          var key = this.parseTerm();
          if (!this.startsTerm()) this.error("Mesa mek a stash want a key and a value!");
          var val = this.parseTerm();
          pairs.push(key, val);
          var t10 = this.peek();
          if (!t10) break;
          var tline2 = t10[0] === "PHRASE" ? t10[3] : t10[2];
          if (tline2 !== wline) break;
        }
      }
      return ["stash", pairs, line];
    }
    if (k === "NUMBA") { this.adv(); return ["numba", this.parseTerm(), line]; }
    if (k === "CUTOUT") {
      this.adv();
      var ca = this.parseTerm(); this.expectWord("to");
      var cb = this.parseTerm(); this.expectWord("from");
      return ["cut", ca, cb, this.parseTerm(), line];
    }
    if (k === "WHATKIND") { this.adv(); this.expectWord("of"); return ["whatkind", this.parseTerm(), line]; }
  }
  return this.parseAtom();
};
Parser.prototype.parseAtom = function () {
  var t = this.peek();
  if (!t) this.error("Mesa expect expression but da sentence done!");
  if (t[0] === "NUM") { this.adv(); return ["num", t[1], t[2]]; }
  if (t[0] === "STR") { this.adv(); return ["str", t[1], t[2]]; }
  if (t[0] === "WORD") {
    var name = this.expectName();
    return ["var", name, t[2]];
  }
  this.error("Mesa expect a numba, a string, or a Gungan name!", t);
};

/* ------------------------------------------------------------- da runtime */
var FUNCS = {}, GENV = {}, STEPS = [0], MAX_STEPS = 400000;
var OUT = [];

function kindOf(v) {
  if (v instanceof Map) return "stash-ting";
  if (v !== null && typeof v === "object") return Array.isArray(v) ? "list-ting" : "stash-ting";
  return typeof v === "number" ? "numba" : "string-ting";
}
function isNum(v) { return typeof v === "number"; }
function truthy(v) {
  if (v instanceof Map) return v.size > 0;
  if (v !== null && typeof v === "object") {
    return Array.isArray(v) ? v.length > 0 : Object.keys(v).length > 0;
  }
  if (typeof v === "number") return v !== 0;
  return v !== "";
}
function mfmt(v) {
  if (v instanceof Map) {
    var mp = [];
    v.forEach(function (mv, mk) { mp.push(mfmt(mk) + ": " + mfmt(mv)); });
    return "{" + mp.join(", ") + "}";
  }
  if (v !== null && typeof v === "object") {
    if (Array.isArray(v)) return "[" + v.map(mfmt).join(", ") + "]";
    var parts = [];
    for (var k in v) if (Object.prototype.hasOwnProperty.call(v, k)) parts.push(mfmt(k) + ": " + mfmt(v[k]));
    return "{" + parts.join(", ") + "}";
  }
  if (typeof v === "number" && isFinite(v) && v % 1 === 0 && Math.abs(v) < 1e15) return String(v);
  return String(v);
}
function asInt(v) {
  if (typeof v === "number" && isFinite(v) && v % 1 === 0) return v;
  return null;
}

function pyMod(a, b) {
  // Python's % floored toward da divisor - so -7 % 3 is 2, no -1
  var m = a % b;
  if (m !== 0 && ((m < 0) !== (b < 0))) m += b;
  return m;
}

function deepEqual(a, b) {
  // da Python core compares wiv '==' - dat means deep value equality,
  // so nested list-tings match by content jus' like da Gungans mean it
  if (Array.isArray(a) && Array.isArray(b)) {
    if (a.length !== b.length) return false;
    for (var di = 0; di < a.length; di++) if (!deepEqual(a[di], b[di])) return false;
    return true;
  }
  if (a instanceof Map && b instanceof Map) {
    if (a.size !== b.size) return false;
    var ok = true;
    a.forEach(function (av, ak) {
      if (!b.has(ak) || !deepEqual(av, b.get(ak))) ok = false;
    });
    return ok;
  }
  return a === b;
}
function cmpKind(v) {
  if (typeof v === "number") return "num";
  if (typeof v === "string") return "str";
  if (Array.isArray(v)) return "list";
  return "mix";   // stash-tings and other odd tings no line up - jus' like Python
}
function cmpVal(x, y, line) {
  // emulates Python's sorted(): numba wiv numba, string wiv string,
  // list wiv list (lexicographic, shorta prefix goes first) - and
  // anything else is a TypeError over in Python-land
  var xt = cmpKind(x), yt = cmpKind(y);
  if (xt === "mix" || yt === "mix" || xt !== yt) {
    merr("Mesa no can line up mixed tings! Numbas and string-tings no go together!", line);
  }
  if (xt === "num") return x - y;
  if (xt === "str") return x < y ? -1 : (x > y ? 1 : 0);
  var n = Math.min(x.length, y.length);
  for (var ci = 0; ci < n; ci++) {
    var c = cmpVal(x[ci], y[ci], line);
    if (c !== 0) return c;
  }
  return x.length - y.length;
}

function tick(line) {
  STEPS[0]++;
  if (STEPS[0] > MAX_STEPS) {
    merr("Mesa dooting too long! Yousa mek an infinite loop, boss! Mesa stop!", line);
  }
}

function lookup(name, env) {
  if (Object.prototype.hasOwnProperty.call(env, name)) return env[name];
  if (Object.prototype.hasOwnProperty.call(GENV, name)) return GENV[name];
  merr("Mesa no know da name '" + name + "'! Mesa no find it inda memory!");
}

function applyBin(op, a, b, line) {
  if (op === "JOIN") return mfmt(a) + mfmt(b);
  var na = isNum(a), nb = isNum(b);
  if (!(na && nb)) {
    var bad = na ? b : a;
    var hint = na ? " (Mesa join for da string-tings!)" : "";
    merr("Mesa tink dat no numba! " + kindOf(bad) + " no good for dat!" + hint, line);
  }
  if (op === "ADD") return a + b;
  if (op === "SUB") return a - b;
  if (op === "MUL") return a * b;
  if (b === 0) {
    if (op === "MOD") merr("Mesa leftover by zero? No no no! Yousa stop!", line);
    merr("Mesa no can split by zero! Yousa bad!", line);
  }
  if (op === "DIV") return a / b;
  if (op === "FLOORDIV") return Math.floor(a / b);
  if (op === "MOD") return pyMod(a, b);   // Python floor-modulo, jus' like da core
  var p = Math.pow(a, b);
  if (!isFinite(p)) merr("Mesa mek big go too big or too weird! Da numba explode! Mesa no like!", line);
  return p;
}

function evalCmp(op, a, b, line) {
  var r;
  switch (op) {
    case "EQ": r = a === b; break;
    case "NEQ": r = a !== b; break;
    default:
      var na = isNum(a), nb = isNum(b);
      if (na !== nb) merr("Mesa no can compare numba to string-ting! Different kind no go den each other!", line);
      if (op === "LT") r = a < b;
      else if (op === "GT") r = a > b;
      else if (op === "LE") r = a <= b;
      else r = a >= b;
  }
  return r ? 1 : 0;
}

function evalExpr(node, env) {
  tick(node[2] || null);
  var k = node[0];
  if (k === "num" || k === "str") return node[1];
  if (k === "var") return lookup(node[1], env);
  if (k === "bin") return applyBin(node[1], evalExpr(node[2], env), evalExpr(node[3], env), node[4]);
  if (k === "un") {
    var a = evalExpr(node[2], env);
    if (node[1] === "ABS") {
      if (!isNum(a)) merr("Mesa tink dat no numba! " + kindOf(a) + " no good for Mesa make right!", node[3]);
      return Math.abs(a);
    }
    if (a instanceof Map) return a.size;
    if (typeof a === "string") return a.length;
    if (a === null || typeof a !== "object") merr("Mesa how many tings want a list, string, or stash-ting! " + kindOf(a) + " no good!", node[3]);
    return Array.isArray(a) ? a.length : Object.keys(a).length;
  }
  if (k === "grab") {
    var lst = evalExpr(node[2], env), idx = evalExpr(node[1], env);
    if (lst instanceof Map) {
      if (!lst.has(idx)) merr("Mesa grab no find dat key '" + mfmt(idx) + "' inda da stash! Exsceezme!", node[3]);
      return lst.get(idx);
    }
    if (!(Array.isArray(lst) || typeof lst === "string")) merr("Mesa grab want a list-ting or string-ting! Yousa bring " + kindOf(lst) + "!", node[3]);
    var gi = asInt(idx);
    if (gi === null) merr("Mesa grab want a whole numba index! Exsceezme!", node[3]);
    if (gi < 0) gi += lst.length;   // Python-style negative indexing
    if (gi < 0 || gi >= lst.length) merr("Mesa grab no find dat tings! Da list too short!", node[3]);
    return lst[gi];
  }
  if (k === "pop" || k === "popat") {
    var tkl = evalExpr(node[2], env);
    if (!Array.isArray(tkl)) merr("Mesa take want a list-ting! Yousa bring " + kindOf(tkl) + "!", node[3]);
    if (tkl.length === 0) merr("Mesa take from empty list-ting! Mesa tink dat no good!", node[3]);
    if (node[1] === null) return tkl.pop();
    var tkix = asInt(evalExpr(node[1], env));
    if (tkix === null) merr("Mesa take at want a whole numba index! Exsceezme!", node[3]);
    if (tkix < 0) tkix += tkl.length;   // Python-style negative take-at
    if (tkix < 0 || tkix >= tkl.length) merr("Mesa take no find dat tings! Da list too short!", node[3]);
    return tkl.splice(tkix, 1)[0];
  }
  if (k === "find") {
    var fxv = evalExpr(node[1], env);
    var fxl = evalExpr(node[2], env);
    if (!Array.isArray(fxl)) merr("Mesa find want a list-ting! Yousa bring " + kindOf(fxl) + "!", node[3]);
    for (var fxi = 0; fxi < fxl.length; fxi++) if (deepEqual(fxl[fxi], fxv)) return fxi;
    return -1;
  }
  if (k === "sort") {
    var srt = evalExpr(node[1], env);
    if (!Array.isArray(srt)) merr("Mesa line up want a list-ting! Yousa bring " + kindOf(srt) + "!", node[2]);
    var srtLine = node[2];
    return srt.slice().sort(function (x, y) { return cmpVal(x, y, srtLine); });
  }
  if (k === "put") return null;
  if (k === "cut") {
    var ca = asInt(evalExpr(node[1], env)), cb = asInt(evalExpr(node[2], env)), c = evalExpr(node[3], env);
    if (ca === null || cb === null) merr("Mesa cut out want whole numba bounds! Exsceezme!", node[4]);
    if (!(typeof c === "string" || Array.isArray(c))) merr("Mesa cut out want a string-ting or a list-ting! Yousa bring " + kindOf(c) + "!", node[4]);
    return c.slice(ca, cb);
  }
  if (k === "splitstr") {
    var s = evalExpr(node[1], env), sep = evalExpr(node[2], env);
    if (typeof s !== "string") merr("Mesa break apart only works on string-tings!", node[3]);
    if (typeof sep !== "string") merr("Mesa break apart by onya string-ting separator!", node[3]);
    if (sep === "") merr("Mesa no can break apart wiv empty separator!", node[3]);
    return s.split(sep);
  }
  if (k === "exists") {
    return (Object.prototype.hasOwnProperty.call(env, node[1]) ||
            Object.prototype.hasOwnProperty.call(GENV, node[1]) ||
            Object.prototype.hasOwnProperty.call(FUNCS, node[1])) ? 1 : 0;
  }
  if (k === "knowin") {
    var cont = evalExpr(node[2], env), item = evalExpr(node[1], env);
    if (cont instanceof Map) {
      // Python's 'in' on a dict wants a hashable key - list-tings and
      // stash-tings are no hashable over dere, boss
      if (item !== null && typeof item === "object") {
        merr("Mesa know in want a hashable key for da stash! Yousa bring " + kindOf(item) + "!", node[3]);
      }
      return cont.has(item) ? 1 : 0;
    }
    if (Array.isArray(cont)) {
      // Python: any(v == item) - deep value equality for nested tings
      for (var vi = 0; vi < cont.length; vi++) if (deepEqual(cont[vi], item)) return 1;
      return 0;
    }
    merr("Mesa know in want a list-ting or a stash-ting! Yousa bring " + kindOf(cont) + "!", node[3]);
  }
  if (k === "whatkind") return kindOf(evalExpr(node[1], env));
  if (k === "pick") {
    var pa = evalExpr(node[1], env), pb = evalExpr(node[2], env);
    if (!isNum(pa) || !isNum(pb)) merr("Mesa pick numba want numba bounds! Exsceezme!", node[3]);
    return Math.floor(Math.random() * (pb - pa + 1)) + pa;
  }
  if (k === "listlit") return node[1].map(function (e) { return evalExpr(e, env); });
  if (k === "stash") {
    // Map keeps key TYPES jus' like da Python dict does - 1 and "1"
    // stay separate keys, and '__proto__' is jus' another data key
    var stash = new Map();
    for (var si = 0; si < node[1].length; si += 2) {
      var skey = evalExpr(node[1][si], env);
      stash.set(skey, evalExpr(node[1][si + 1], env));
    }
    return stash;
  }
  if (k === "numba") {
    var nv = evalExpr(node[1], env);
    if (isNum(nv)) return nv;
    if (typeof nv === "string") {
      var pn = Number(nv);
      if (!isNaN(pn) && nv.trim() !== "") return pn;
      merr("Mesa no mek numba from '" + nv + "'! Yousa bring real numba!", node[2]);
    }
    merr("Mesa no mek numba from " + kindOf(nv) + "!", node[2]);
  }
  if (k === "cmp") return evalCmp(node[1], evalExpr(node[2], env), evalExpr(node[3], env), node[4]);
  if (k === "land") {
    var av = evalExpr(node[2], env);
    if (node[1] === "and") return truthy(av) ? evalExpr(node[3], env) : 0;
    return truthy(av) ? 1 : evalExpr(node[3], env);
  }
  if (k === "not") return truthy(evalExpr(node[1], env)) ? 0 : 1;
  if (k === "call") return callFunc(node[1], node[2].map(function (a) { return evalExpr(a, env); }), node[3]);
  merr("Mesa no understand dat expression!", node[2] || null);
}

function callFunc(name, args, line) {
  if (!Object.prototype.hasOwnProperty.call(FUNCS, name)) {
    merr("Mesa no know dat fella '" + name + "'! Mesa no find am inda memory!", line);
  }
  var f = FUNCS[name];
  if (args.length !== f.params.length) {
    merr("Mesa call '" + name + "' want " + f.params.length + " tings but mesa get " + args.length + "! Exsceezme!", line);
  }
  var local = {};
  for (var pi = 0; pi < f.params.length; pi++) local[f.params[pi]] = args[pi];
  try {
    execStmts(f.body, local);
  } catch (e) {
    if (e.mesaReturn) return e.value;
    throw e;
  }
  return 0;
}

function execStmts(stmts, env) {
  for (var i = 0; i < stmts.length; i++) execOne(stmts[i], env);
}

function execOne(s, env) {
  tick(s[s.length - 1]);
  var k = s[0];
  if (k === "funcdef") return;   /* registered before run starts */
  if (k === "say") { OUT.push(mfmt(evalExpr(s[1], env))); return; }
  if (k === "keep") { env[s[2]] = evalExpr(s[1], env); return; }
  if (k === "hear") {
    var val = "";
    if (typeof window !== "undefined" && window.prompt) {
      var got = window.prompt("Mesa want to hear a ting, boss:", "");
      if (got !== null) val = got;
    }
    env[s[1]] = val;
    return;
  }
  if (k === "return") throw { mesaReturn: true, value: evalExpr(s[1], env) };
  if (k === "break") throw { mesaBreak: true };
  if (k === "cont") throw { mesaContinue: true };
  if (k === "assert") {
    if (!truthy(evalExpr(s[1], env))) merr("Mesa no sure dat! Yousa mek it false!", s[s.length - 1]);
    return;
  }
  if (k === "put") {
    var lst = evalExpr(s[2], env), idx = evalExpr(s[3], env), val = evalExpr(s[1], env);
    if (lst instanceof Map) { lst.set(idx, val); return; }
    if (!Array.isArray(lst)) merr("Mesa put want a list-ting or a stash-ting! Yousa bring " + kindOf(lst) + "!", s[s.length - 1]);
    var pi2 = asInt(idx);
    if (pi2 === null) merr("Mesa put want a whole numba index! Exsceezme!", s[s.length - 1]);
    if (pi2 < 0) pi2 += lst.length;   // Python-style negative indexing
    if (pi2 < 0 || pi2 >= lst.length) merr("Mesa put no find dat spot! Da list too short!", s[s.length - 1]);
    lst[pi2] = val;
    return;
  }
  if (k === "push") {
    var pl = evalExpr(s[2], env);
    if (!Array.isArray(pl)) merr("Mesa push want a list-ting! Yousa bring " + kindOf(pl) + "!", s[s.length - 1]);
    pl.push(evalExpr(s[1], env));
    return;
  }
  if (k === "forget") {
    var fc = evalExpr(s[2], env), fk = evalExpr(s[1], env);
    if (!(fc instanceof Map)) merr("Mesa forget want a stash-ting! Yousa bring " + kindOf(fc) + "!", s[s.length - 1]);
    if (!fc.has(fk)) merr("Mesa forget no find dat key '" + mfmt(fk) + "' inda da stash! Exsceezme!", s[s.length - 1]);
    fc.delete(fk);
    return;
  }
  if (k === "callstmt") { callFunc(s[1], s[2].map(function (a) { return evalExpr(a, env); }), s[s.length - 1]); return; }
  if (k === "if") {
    if (truthy(evalExpr(s[1], env))) execStmts(s[2], env);
    else if (s[3]) {
      /* da else slot is EITHER a list o statements OR a bare nested
         'if' node (da elseif chain) - JS arrays can't tell dose apart
         like Python tuples can, so sniff da first element */
      var eb = s[3];
      if (!eb.length) return;
      execStmts(Array.isArray(eb[0]) ? eb : [eb], env);
    }
    return;
  }
  if (k === "while") {
    while (truthy(evalExpr(s[1], env))) {
      try { execStmts(s[2], env); }
      catch (e) {
        if (e.mesaBreak) break;
        if (e.mesaContinue) continue;
        throw e;
      }
    }
    return;
  }
  if (k === "for") {
    var from = evalExpr(s[2], env), to = evalExpr(s[3], env);
    var step = s[4] ? evalExpr(s[4], env) : 1;
    var fl = s[s.length - 1];
    if (!isNum(from) || !isNum(to) || !isNum(step)) {
      merr("Mesa zoom zoom need numba for 'from' and 'to'! Yousa bring " + kindOf(from) + "!", fl);
    }
    if (!isFinite(from) || !isFinite(to) || !isFinite(step)) {
      merr("Mesa zoom zoom no ride to infinity! Exsceezme!", fl);
    }
    if (step === 0) merr("Mesa zoom zoom by zero? Yousa stop!", fl);
    // tick every iteration - even when da body is empty, boss!
    if (step > 0) { for (var i = from; i <= to; i += step) { tick(fl); env[s[1]] = i; try { runBody(s[5], env); } catch (e) { if (e.mesaBreak) break; if (e.mesaContinue) continue; throw e; } } }
    else { for (var j = from; j >= to; j += step) { tick(fl); env[s[1]] = j; try { runBody(s[5], env); } catch (e) { if (e.mesaBreak) break; if (e.mesaContinue) continue; throw e; } } }
    return;
  }
  if (k === "foreach") {
    var lst = evalExpr(s[2], env);
    var items;
    if (lst instanceof Map) items = Array.from(lst.keys());
    else if (Array.isArray(lst)) items = lst;
    else merr("Mesa zoom zoom in want a list-ting or a stash-ting! Yousa bring " + kindOf(lst) + "!", s[s.length - 1]);
    for (var ii = 0; ii < items.length; ii++) { env[s[1]] = items[ii]; try { runBody(s[3], env); } catch (e) { if (e.mesaBreak) break; if (e.mesaContinue) continue; throw e; } }
    return;
  }
  merr("Mesa no understand dat utterance!", s[s.length - 1]);
}

function runBody(body, env) {
  try { execStmts(body, env); }
  catch (e) {
    if (e.mesaBreak || e.mesaContinue) throw e;
    throw e;
  }
}

/* ------------------------------------------------------------ da pipeline */
function compile(src) {
  var toks = mergePhrases(tokenize(stripComments(src)));
  var parser = new Parser(toks);
  var stmts = parser.parseProgram();
  /* hoist funcdefs like da real interpreter does */
  stmts.forEach(function (s) {
    if (s[0] === "funcdef") {
      FUNCS[s[1]] = { params: s[2], body: s[3] };
    }
  });
  return stmts;
}

/* extend parser with top-level FUNCDEF (not allowed inside statements) */
Parser.prototype.parseProgram = function () {
  var stmts = [];
  while (this.peek()) {
    var t = this.peek();
    if (t[0] === "PHRASE" && t[1] === "FUNCDEF") stmts.push(this.parseFuncdef());
    else stmts.push(this.parseStatement());
  }
  return stmts;
};
Parser.prototype.parseFuncdef = function () {
  var t = this.peek(), line = t[3];
  this.adv();
  var name = this.expectName();
  var params = [];
  var t2 = this.peek();
  if (t2 && t2[0] === "WORD" && t2[1].toLowerCase() === "wiv") {
    this.adv();
    while (true) {
      var t3 = this.peek();
      if (t3 && t3[0] === "WORD") params.push(this.expectName());
      else break;
    }
  }
  var body = this.parseBranch();
  if (body[1] === "ELSE") {
    this.error("'Mesa or else' no good inside 'Mesa mek a fella'!", t);
  }
  return ["funcdef", name, params, body[0], line];
};

/* --------------------------------------------------------------- da boot */
window.addEventListener("DOMContentLoaded", function () {
  var codeEl = document.getElementById("code");
  var outEl = document.getElementById("out");
  var runBtn = document.getElementById("runbtn");
  var exBtn = document.getElementById("exsel");
  var statusEl = document.getElementById("status");

  var EXAMPLES = JSON.parse(document.getElementById("examples-json").textContent);

  function runCode() {
    OUT = [];
    FUNCS = {};
    GENV = {};
    STEPS[0] = 0;
    var src = codeEl.value;
    var t0 = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
    var report = [];
    try {
      var stmts = compile(src);
      execStmts(stmts, GENV);
    } catch (e) {
      if (e.mesaReturn || e.mesaBreak || e.mesaContinue) {
        report.push("Mesa stop mid-dooting (control flow escaped)!");
      } else if (e.mesaLine || e.message) {
        report.push("MesaError" + (e.mesaLine ? " [line " + e.mesaLine + "]" : "") + ": " + e.message);
      } else {
        report.push("Mesa tink dat no good: " + e);
      }
    }
    var t1 = (typeof performance !== "undefined" && performance.now) ? performance.now() : Date.now();
    outEl.textContent = report.length && OUT.length === 0 ? report.join("\n")
      : OUT.concat(report).join("\n");
    outEl.className = report.length && OUT.length === 0 ? "err" : "";
    statusEl.textContent = OUT.length + " utterances - " + Math.round(t1 - t0) + "ms - sa-woom!";
    outEl.scrollTop = outEl.scrollHeight;
  }

  runBtn.addEventListener("click", runCode);
  codeEl.addEventListener("keydown", function (e) {
    if ((e.ctrlKey || e.metaKey) && e.key === "Enter") { e.preventDefault(); runCode(); }
    /* tab inserts spaces */
    if (e.key === "Tab") {
      e.preventDefault();
      var s = codeEl.selectionStart, en = codeEl.selectionEnd;
      codeEl.value = codeEl.value.slice(0, s) + "    " + codeEl.value.slice(en);
      codeEl.selectionStart = codeEl.selectionEnd = s + 4;
    }
  });
  exBtn.addEventListener("change", function () {
    if (EXAMPLES[exBtn.value]) { codeEl.value = EXAMPLES[exBtn.value]; }
  });
  var keys = Object.keys(EXAMPLES);
  if (keys.length) codeEl.value = EXAMPLES[keys[0]];
  runCode();
});
