# The buggy transfer

A money transfer has a bug. Its unit tests pass. A proof finds the bug.

## The bug

`transfer_buggy` in `bank.py` reads both balances before it writes them. Send 50 from an account to the same account. The second write replaces the first write, and the balance goes from 100 to 150. The tests do not find this, because no test uses the same account two times.

## Run it

You need the AnTT build from [the quickstart](https://az9713.github.io/rattle-demos/getting-started/quickstart.html). In the Ubuntu terminal, run:

```bash
bash run.sh
```

Set `ANTT` first if your `antt` folder is not `~/rattle/antt`. The last line must be:

```text
PASS: AnTT accepted the corrected version and refused the buggy version.
```

## What AnTT checks

| File | Theorem | Result |
|---|---|---|
| `src/Bank.antt` | `transfer_keeps_total`: the corrected version does not change the total. This includes a transfer to the same account. | Accepted |
| `src/Bank.antt` | `buggy_makes_money`: the buggy version changes `[ 100 ]` to a total of 150. | Accepted |
| `src/Refused.antt` | `buggy_keeps_total`: the first statement, for the buggy version. | Refused, status 1 |

A refusal alone does not show that a statement is false. It shows only that this proof does not work. `buggy_makes_money` shows that the statement is false.

The theorem has three conditions: both accounts exist, and the amount is not more than the source balance. `bank.py` checks the same conditions and raises an error.

## Limit

The proof is about the model in `src/Bank.antt`. It is not about the Python code. A person must compare the two.
