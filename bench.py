#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""dhakira: a small Arabic memory benchmark for LLM agents.

Standard library only. No API key, no network, no model required.

    python3 bench.py                    # run every system, print a table
    python3 bench.py --system heuristic --json
    python3 bench.py --list

A "system" here is anything that keeps what it saw and answers a question
from it. Four are included, two weak and two strong, so the table shows the
benchmark can fail as well as pass.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "ar_memory.jsonl")
COMPETENCIES = ("accurate_retrieval", "test_time_learning", "long_range", "conflict_resolution")

# ---------- Arabic text handling ----------

_DIACRITICS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06dc\u06df-\u06e8\u06ea-\u06ed]")
_ARABIC_INDIC = {ord(c): str(i) for i, c in enumerate("٠١٢٣٤٥٦٧٨٩")}
_EXTENDED_INDIC = {ord(c): str(i) for i, c in enumerate("۰۱۲۳۴۵۶۷۸۹")}


def normalize(text):
    """Fold the variation Arabic actually has, so a memory match is about
    meaning and not about spelling. Removes diacritics and tatweel, folds
    alef/ya/ta-marbuta forms, and turns Arabic-Indic digits into ASCII."""
    if not text:
        return ""
    t = unicodedata.normalize("NFKC", text)
    t = t.translate(_ARABIC_INDIC).translate(_EXTENDED_INDIC)
    t = _DIACRITICS.sub("", t)
    t = t.replace("\u0640", "")            # tatweel
    t = re.sub("[أإآٱ]", "ا", t)
    t = t.replace("ى", "ي").replace("ئ", "ي").replace("ؤ", "و")
    t = t.replace("ة", "ه")
    t = re.sub(r"[\u060c\u061b\u061f\u066a\u066b\u066c\u06d4\u0600-\u0605]", " ", t)
    t = re.sub(r"[^\w\u0621-\u063a\u0641-\u064a\u0660-\u0669]+", " ", t)
    return re.sub(r"\s+", " ", t).strip().lower()


def tokens(text):
    return normalize(text).split()


_PREFIXES = ("وال", "بال", "كال", "فال", "لل", "ال", "و", "ب", "ل", "ف")
_SUFFIXES = ("ات", "ون", "ين", "ان", "ها", "هم", "هن", "كم", "كن", "نا", "ك", "ي", "ه", "ت")


def stem(word):
    """A deliberately crude Arabic stemmer: enough to make "شيفتي" meet "شيفت"
    and "رقمك" meet "رقم". Not linguistics, just the prefixes and suffixes that
    Arabic actually glues on. It over-stems sometimes; that is the price of a
    ten-line rule and it is stated as such in the README."""
    w = word
    for p in _PREFIXES:
        if w.startswith(p) and len(w) - len(p) >= 2:
            w = w[len(p):]
            break
    for _ in range(4):                      # strip until stable: ميزانيتي -> ميزان
        for suf in _SUFFIXES:
            if w.endswith(suf) and len(w) - len(suf) >= 3:
                w = w[: -len(suf)]
                break
        else:
            break
    return w


def stems(text):
    return [stem(w) for w in tokens(text)]


def score_answer(answer, gold):
    """Three views of the same answer: exact match, containment, token F1."""
    a, g = normalize(answer), normalize(gold)
    em = 1.0 if a and a == g else 0.0
    contains = 1.0 if g and g in a else 0.0
    at, gt = a.split(), g.split()
    if not at or not gt:
        return {"em": em, "contains": contains, "f1": 0.0}
    common = 0
    pool = list(at)
    for w in gt:
        if w in pool:
            pool.remove(w)
            common += 1
    if common == 0:
        return {"em": em, "contains": contains, "f1": 0.0}
    precision, recall = common / len(at), common / len(gt)
    return {"em": em, "contains": contains, "f1": 2 * precision * recall / (precision + recall)}


# ---------- systems ----------
# Each system is a class with observe(session_chunks) and ask(question) -> str.

class NoHistory:
    """The floor: keeps nothing. Proves the benchmark can fail."""
    name = "nohistory"
    about = "keeps nothing, answers nothing"

    def observe(self, sessions):
        pass

    def ask(self, question):
        return ""


class Recency:
    """Keeps only the last few lines. Cheap, and wrong the moment the answer
    is older than the window."""
    name = "recency"
    about = "answers from the last 3 lines only"

    def __init__(self, window=3):
        self.lines = []
        self.window = window

    def observe(self, sessions):
        for chunk in sessions:
            self.lines.extend(chunk)

    def ask(self, question):
        return self.lines[-self.window] if self.lines else ""


class Lexical:
    """Keeps everything, answers with the line that shares the most words with
    the question, later lines winning ties."""
    name = "lexical"
    about = "keeps everything, answers with the best word-overlap line"

    def __init__(self):
        self.lines = []

    def observe(self, sessions):
        for chunk in sessions:
            self.lines.extend(chunk)

    def ask(self, question):
        q = set(stems(question))
        if not q:
            return ""
        best, best_score = "", -1.0
        for i, line in enumerate(self.lines):
            overlap = len(q & set(stems(line)))
            if overlap == 0:
                continue
            # later lines break ties: a correction should beat the original
            s = overlap + i * 0.001
            if s > best_score:
                best, best_score = line, s
        return best


class Heuristic:
    """Everything Lexical does, plus the things a memory system needs and a bag
    of words cannot do: rare words count for more than common ones, a later line
    that restates or corrects an earlier one wins, and a question that asks for a
    count or a total is answered by arithmetic over what was actually said,
    including Arabic number words. Still no model, no network, no dependency."""
    name = "heuristic"
    about = "idf retrieval, later revision wins, counting and summing"

    STOP = set("""في من علي على عن الي اللي ايه إيه هو هي انا انت احنا كام مره مرة
    الكلام ده دي دا كان كانت يكون ال المستخدم مستخدم عايز بتاع فيه""".split())

    COUNT_CUES = ("كام مره", "عدد المرات", "جاب سيره")
    SUM_CUES = ("كام جنيه", "المجموع", "مجموع", "اجمالي", "كام ساعه")
    REVISION_CUES = ("لا ", "لأ", "اسف", "خلاص", "اتغير", "الصح", "صحح", "نقلت",
                     "بقي", "بقى", "خليها", "نفس", "دلوقتي", "تاني")
    NUMBERS = {"واحد": 1, "اتنين": 2, "مرتين": 2, "ساعتين": 2, "تلاته": 3, "ثلاثه": 3,
               "اربع": 4, "اربعه": 4, "خمسه": 5, "سته": 6, "سبعه": 7, "تمانيه": 8,
               "تسعه": 9, "عشره": 10, "مرة": 1, "مره": 1, "ساعه": 1}

    def __init__(self):
        self.lines = []
        self.idf = {}
        self.idf_default = 1.0

    def observe(self, sessions):
        for chunk in sessions:
            self.lines.extend(chunk)
        df = {}
        for line in self.lines:
            for w in set(stems(line)):
                df[w] = df.get(w, 0) + 1
        n = max(len(self.lines), 1)
        self.idf = {w: 1.0 + (n / c) for w, c in df.items()}
        self.idf_default = 1.0 + n

    def _content(self, text):
        return [w for w in stems(text) if w not in self.STOP and len(w) > 1]

    def _score(self, question_tokens, line):
        lt = set(stems(line))
        return sum(self.idf.get(w, self.idf_default) for w in question_tokens if w in lt)

    def _ranked(self, question):
        q = self._content(question)
        scored = [(self._score(q, line), i, line) for i, line in enumerate(self.lines)]
        scored = [t for t in scored if t[0] > 0]
        scored.sort(key=lambda t: t[0], reverse=True)
        return scored

    def _numbers(self, line):
        out = [int(x) for x in re.findall(r"\d+", normalize(line))]
        for w in tokens(line):
            if w in self.NUMBERS:
                out.append(self.NUMBERS[w])
        return out

    def ask(self, question):
        ranked = self._ranked(question)
        if not ranked:
            return ""
        nq = normalize(question)
        best = ranked[0][0]
        near = [t for t in ranked if t[0] >= 0.8 * best]

        if any(normalize(c) in nq for c in self.COUNT_CUES):
            return str(len(near))

        if any(normalize(c) in nq for c in self.SUM_CUES):
            nums = [n for _, _, line in near for n in self._numbers(line)]
            return str(sum(nums)) if nums else ranked[0][2]

        revisions = [t for t in near
                     if any(normalize(c) in normalize(t[2]) for c in self.REVISION_CUES)]
        pool = revisions or near
        return pool[-1][2] if pool else ranked[0][2]


class Oracle:
    """Returns the gold answer. Not a memory system and not a baseline: it is a
    self-check, so a reader can see the scoring code can award full marks and
    that the low scores above are the systems, not the arithmetic."""
    name = "oracle"
    about = "returns the gold answer (self-check of the scoring, not a baseline)"

    def observe(self, sessions):
        pass

    def ask(self, question):
        return getattr(self, "gold", "")


SYSTEMS = {s.name: s for s in (NoHistory, Recency, Lexical, Heuristic, Oracle)}


# ---------- harness ----------

def load_cases(path=DATA):
    cases = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                cases.append(json.loads(line))
            except json.JSONDecodeError as e:
                raise SystemExit(f"{path}:{n}: not valid JSON: {e}")
    return cases


def run(system_name, cases=None):
    """Run one system over the cases. Returns per-question rows and a summary."""
    cases = cases if cases is not None else load_cases()
    rows = []
    for case in cases:
        sysm = SYSTEMS[system_name]()
        sysm.observe(case["sessions"])
        for q in case["questions"]:
            if isinstance(sysm, Oracle):
                sysm.gold = q["answer"]
            answer = sysm.ask(q["q"])
            s = score_answer(answer, q["answer"])
            rows.append({"id": case["id"], "competency": case["competency"],
                         "question": q["q"], "gold": q["answer"], "answer": answer, **s})
    return rows, summarize(rows)


def summarize(rows):
    out = {"overall": _avg(rows), "by_competency": {}}
    for comp in COMPETENCIES:
        sub = [r for r in rows if r["competency"] == comp]
        if sub:
            out["by_competency"][comp] = _avg(sub)
    return out


def _avg(rows):
    if not rows:
        return {"n": 0, "em": 0.0, "contains": 0.0, "f1": 0.0}
    return {"n": len(rows),
            "em": round(sum(r["em"] for r in rows) / len(rows), 3),
            "contains": round(sum(r["contains"] for r in rows) / len(rows), 3),
            "f1": round(sum(r["f1"] for r in rows) / len(rows), 3)}


def print_table(results):
    print(f"{'system':<12}{'n':>4}{'exact':>8}{'contains':>10}{'f1':>7}")
    for name, (_, summary) in results.items():
        o = summary["overall"]
        print(f"{name:<12}{o['n']:>4}{o['em']:>8.3f}{o['contains']:>10.3f}{o['f1']:>7.3f}")
    print()
    comps = list(COMPETENCIES)
    print(f"{'system':<12}" + "".join(f"{c[:14]:>16}" for c in comps))
    for name, (_, summary) in results.items():
        cells = []
        for c in comps:
            s = summary["by_competency"].get(c)
            cells.append(f"{s['contains']:.3f}".rjust(16) if s else " " * 16)
        print(f"{name:<12}" + "".join(cells))
    print("\n(contains = the gold answer appears in the system's answer)")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Arabic memory benchmark")
    ap.add_argument("--system", choices=sorted(SYSTEMS), help="run one system")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--list", action="store_true", help="list systems and cases")
    args = ap.parse_args(argv)

    cases = load_cases()
    if args.list:
        for name, cls in sorted(SYSTEMS.items()):
            print(f"{name:<12}{cls.about}")
        print(f"\n{len(cases)} cases, {sum(len(c['questions']) for c in cases)} questions")
        return 0

    if args.system:
        rows, summary = run(args.system, cases)
        if args.json:
            print(json.dumps({"system": args.system, "summary": summary, "rows": rows},
                             ensure_ascii=False, indent=2))
        else:
            print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    results = {name: run(name, cases) for name in sorted(SYSTEMS)}
    if args.json:
        print(json.dumps({n: {"summary": s, "rows": r} for n, (r, s) in results.items()},
                         ensure_ascii=False, indent=2))
    else:
        print_table(results)
    return 0


if __name__ == "__main__":
    sys.exit(main())
