# dhakira · ذاكرة

**An independent Arabic memory benchmark for LLM agents. 24 cases, four competencies, no API key, no model, no network. It runs in under a second.**

This is an unofficial evaluation set. It is not MemoryAgentBench, it is not a split of it, and it is not affiliated with or endorsed by its authors. [MemoryAgentBench](https://github.com/HUST-AI-HYZ/MemoryAgentBench) (Hu, Wang, McAuley, ICLR 2026) is the paper that set out the four competencies this set tests, and the credit for that framing is theirs. The cases here, the harness and the baselines are new, written from scratch, and published under the MIT licence.

## Why Arabic, and why written rather than translated

A benchmark made by translating English cases measures the translation, not the memory. Every case here was written in Arabic, for Arabic, from the way people actually write and speak it. The difficulties they exercise are the ones an Arabic memory system hits and an English one never does:

- **Orthographic variation.** The same name is written إسراء in one message and اسراء in the next. A system matching strings loses the person; a system folding alef forms keeps them.
- **Dialect against MSA.** "بكرة", "الضهر", "من هنا ورايح" carry the meaning that a formal Arabic parser will not resolve. The cases are written in Egyptian Arabic with MSA where a person would switch.
- **Arabic-Indic digits.** A phone number given as ٠١١١١١١١١١١ in one session and 01111111111 in another is the same number. Comparing characters says it is not.
- **Morphology.** شيفتي, شيفت and الشيفت are one word with three sets of clitics. رقمك and رقم are the same noun. Retrieval that does not stem them apart misses the fact.
- **Number words.** "ساعتين", "مرتين", "3 ساعات" are all quantities, and only some of them are digits.
- **Code-switching.** A message that is Arabic with English project names inside it, which is how this work actually gets done.

## What is in it

Six cases for each of the four competencies, 24 cases and 24 questions in total:

| competency | what it asks | cases |
| --- | --- | --- |
| `accurate_retrieval` | the fact is in the history; find the right message | 6 |
| `test_time_learning` | a rule or mapping was stated mid-conversation; apply it later | 6 |
| `long_range` | the answer needs counting or adding across many messages | 6 |
| `conflict_resolution` | the user corrected something; the later value is the truth | 6 |

One case, in full, from `data/ar_memory.jsonl`:

```json
{"id": "ar-303", "competency": "conflict_resolution",
 "sessions": [["user: أنا ساكن في الإسكندرية", "assistant: تمام"],
              ["user: خلاص، أنا ساكن في القاهرة دلوقتي، نقلت الشهر اللي فات",
               "assistant: تمام، ساكن في القاهرة دلوقتي"]],
 "questions": [{"q": "المستخدم ساكن فين دلوقتي؟", "answer": "القاهرة", "type": "update"}]}
```

## Run it

```bash
python3 bench.py                        # every system, one table
python3 bench.py --system heuristic --json
python3 bench.py --list
python3 -m unittest discover -s tests -v
```

Python 3.8 or newer. Nothing to install: standard library only, and the harness makes no network call.

Real output on the 24 cases, `contains` meaning the gold answer appears in the answer the system gave:

```
system         n   exact  contains     f1
heuristic     24   0.083     0.833  0.313
lexical       24   0.000     0.750  0.235
nohistory     24   0.000     0.000  0.000
oracle        24   1.000     1.000  1.000
recency       24   0.000     0.417  0.175

system        accurate_retri  test_time_lear      long_range  conflict_resol
heuristic              1.000           0.833           0.500           1.000
lexical                1.000           0.833           0.167           1.000
nohistory              0.000           0.000           0.000           0.000
oracle                 1.000           1.000           1.000           1.000
recency                0.667           1.000           0.000           0.000
```

## What the four systems are, and why they are in the table

A benchmark where everything passes proves nothing, so the harness ships with systems that fail on purpose and a self-check that proves the scoring can award full marks:

- **`nohistory`** keeps nothing and answers nothing. It is the floor: 0.000. If it ever moves off zero, the harness is broken.
- **`recency`** answers from the last three lines only. It does well on a rule stated a moment ago (1.000 on test-time learning) and cannot answer anything older (0.000 on long-range and conflict resolution). That is the shape of the mistake this benchmark is built to catch.
- **`lexical`** keeps everything and answers with the message that shares the most words with the question, with a light Arabic stemmer. It is the honest bag-of-words baseline: good at finding a fact, blind to counting and to which of two facts came later.
- **`heuristic`** adds the three things a bag of words cannot do: rare words count for more, a later message that restates or corrects an earlier one wins, and a question that asks for a count or a total is answered by arithmetic over what was said, including Arabic number words.
- **`oracle`** returns the gold answer. It is not a memory system and not a baseline. It exists so you can see the scoring reaches 1.000 and that the low numbers above are the systems, not the arithmetic.

None of them is a language model. All five are about a hundred lines of Python between them, which is the point: any memory system you want to measure can be dropped in behind the same three methods.

## Add your own system

```python
class Mine:
    name = "mine"
    def observe(self, sessions):   # list of session chunks, each a list of lines
        ...
    def ask(self, question):       # return the answer as a string
        ...
```

Register it in `SYSTEMS` and it appears in the table.

## What this is not

- **Not a leaderboard.** 24 cases is a small set. It is enough to separate a system that remembers from one that does not, and not enough to rank two good systems against each other.
- **Not a model evaluation.** Nothing here calls an LLM. A system that answers with a model plugs in behind `observe` and `ask`; the harness only scores.
- **`contains` is loose.** It rewards an answer that contains the gold text inside a longer sentence, which is why exact match is reported next to it.
- **The baselines are heuristics, not competitors.** They are here to prove the harness discriminates, not to represent the state of the art.
- **The data is mine, so it is not neutral.** Cases were written by one person in one dialect. Read them before you trust a number that comes out of them.

## Licence and credit

MIT, see [LICENSE](LICENSE).

The four-competency framing comes from [MemoryAgentBench](https://github.com/HUST-AI-HYZ/MemoryAgentBench) (Yuanzhe Hu, Yu Wang, Julian McAuley; ICLR 2026, [paper](https://arxiv.org/abs/2507.05257)). No code and no data from that repository is used here.
