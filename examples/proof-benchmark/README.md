# Proof benchmark

A language model writes AnTT proofs. AnTT grades them. No person judges a result.

## How it works

1. `bench.py` gives the model one theorem, the definitions, and the AnTT skill text from the Rattle repository. The model has no tools.
2. The model writes one proof file.
3. AnTT checks the file. Status 0 means accepted.
4. After a refusal, the model gets its file and the AnTT message, and tries again. The limit is 5 attempts.

The model controls only the proof file. The theorem statement comes from `tasks/`, in a separate file that uses the proof. A changed statement, a hole, or an axiom is refused. `python3 bench.py --test` shows the three refusals.

## Run it

You need Linux or WSL, and the AnTT build in `~/rattle/antt`. Set `ANTT` if the folder is different.

```bash
python3 bench.py --test
python3 bench.py claude:sonnet
BASE_URL=http://localhost:11434/v1 JOBS=1 python3 bench.py http:MODEL
```

The second command uses Claude Code and the limits of your plan. The third command uses a server with the OpenAI chat format, such as Ollama or vLLM. The context window of the server must hold the skill text, about 10,000 tokens, and the reply.

## First result, 2026-12-19

`claude:sonnet` proved 5 of 5 theorems, each in 1 attempt. The run took 66 seconds, with 5 theorems at the same time.

| Theorem | Output tokens | Model time |
|---|---|---|
| `1-double` | 757 | 10 s |
| `2-reverse-twice` | 1,849 | 16 s |
| `3-fast-reverse` | 1,822 | 17 s |
| `4-run-length` | 3,494 | 26 s |
| `5-insertion-sort` | 2,143 | 66 s |

These 5 theorems are too easy to separate strong models. All of them are common textbook theorems. One run for each theorem does not measure how much the results vary.

The folder `results/` has the full report, with each proof.
