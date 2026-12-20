"""A model writes AnTT proofs. AnTT grades them. Run it on Linux or in WSL.

    python3 bench.py --test
    python3 bench.py claude:sonnet
    python3 bench.py http:MODEL          # an OpenAI-compatible server, at BASE_URL
"""
import html
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
ANTT = Path(os.environ.get("ANTT", Path.home() / "rattle/antt"))
SKILL = ANTT.parent / "skills/antt/SKILL.md"
CLAUDE = os.environ.get("CLAUDE", "claude")
BASE_URL = os.environ.get("BASE_URL", "http://localhost:11434/v1")
ATTEMPTS = int(os.environ.get("ATTEMPTS", "5"))
JOBS = int(os.environ.get("JOBS", "5"))
SYSTEM = ("You prove theorems in AnTT. Answer with one ```antt code block that holds the complete "
          "file src/Proof.antt, and nothing else. You have no tools.\n\n")


def load(path):
    definitions, statement = path.read_text("utf-8").split("-- THEOREM\n")
    return definitions, statement.strip()


def grade(definitions, statement, proof):
    """Return (accepted, message). The model controls src/Proof.antt and no other file."""
    with tempfile.TemporaryDirectory() as folder:
        src = Path(folder, "src")
        src.mkdir()
        Path(folder, "antt-project.json").write_text(json.dumps({
            "name": "bench", "mounts": {"std": f"{ANTT}/lib", "native": f"{ANTT}/lib/native"},
            "native-extensions": ["nat"]}))  # no "axioms" entry, so AnTT refuses an axiom
        (src / "Lib.antt").write_text("pub mod Defs\npub mod Proof\npub mod Check\n")
        (src / "Defs.antt").write_text(definitions, "utf-8")
        (src / "Proof.antt").write_text(proof, "utf-8")
        # The statement comes from the task, so a changed statement in Proof.antt cannot pass.
        uses = "".join(line + "\n" for line in definitions.splitlines() if line.startswith("from "))
        names = re.findall(r"^(?:unfoldable )?pub (?:data )?(\w+) :", definitions, re.M)
        (src / "Check.antt").write_text(
            f"{uses}from bench.Defs use {', '.join(names)}\nfrom bench.Proof use solution\n\n"
            f"final : {statement}\nfinal = solution\n", "utf-8")
        for name in ("Defs", "Proof", "Check"):
            try:
                ran = subprocess.run([ANTT / "target/release/antt", "check", f"src/{name}.antt"],
                                     cwd=folder, capture_output=True, text=True, timeout=300)
            except subprocess.TimeoutExpired:
                return False, "The check took more than 300 seconds."
            if ran.returncode:
                if name == "Defs":
                    raise RuntimeError("bad task: " + ran.stdout + ran.stderr)
                return False, (ran.stdout + ran.stderr)[:6000]
    return True, ""


def prompt(definitions, statement, last):
    text = (f"The module bench.Defs is:\n\n```antt\n{definitions}```\n\nWrite src/Proof.antt. It must "
            f"import what it uses from bench.Defs and the libraries, and it must define:\n\n"
            f"```antt\npub solution : {statement}\n```\n\nHoles and axioms are refused.")
    if last:
        text += (f"\n\nYour last file was:\n\n```antt\n{last[0]}\n```\n\nAnTT refused it:\n\n"
                 f"```\n{last[1]}\n```\n\nWrite the complete corrected file.")
    return text


def ask(model, text):
    """Return (reply, input tokens, output tokens)."""
    kind, name = model.split(":", 1)
    system = SYSTEM + SKILL.read_text("utf-8")
    if kind == "claude":
        with tempfile.TemporaryDirectory() as folder:
            # Everything goes through stdin, because Windows limits the length of a command line.
            ran = subprocess.run(
                [CLAUDE, "-p", "--model", name, "--output-format", "json", "--safe-mode",
                 "--strict-mcp-config", "--no-session-persistence", "--tools", "",
                 "--system-prompt", "You prove theorems in AnTT."],
                input=system + "\n\n" + text, capture_output=True, text=True, encoding="utf-8",
                timeout=1200, cwd=os.environ.get("CLAUDE_CWD", folder))
        answer = json.loads(ran.stdout)
        if answer.get("is_error"):
            raise RuntimeError(answer.get("result"))
        use = answer["usage"]
        read = sum(use.get(k) or 0 for k in (
            "input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
        return answer["result"], read, use["output_tokens"]
    request = urllib.request.Request(
        BASE_URL + "/chat/completions", headers={"Content-Type": "application/json"},
        data=json.dumps({"model": name, "messages": [
            {"role": "system", "content": system}, {"role": "user", "content": text}]}).encode())
    with urllib.request.urlopen(request, timeout=1200) as response:
        answer = json.load(response)
    use = answer["usage"]
    return answer["choices"][0]["message"]["content"], use["prompt_tokens"], use["completion_tokens"]


def extract(reply):
    blocks = re.findall(r"```(?:\w+)?\n(.*?)```", reply, re.S)
    return max(blocks, key=len) if blocks else reply


def solve(model, path):
    definitions, statement = load(path)
    row = {"task": path.stem, "statement": statement, "accepted": False, "attempts": [],
           "input": 0, "output": 0, "model_seconds": 0, "check_seconds": 0}
    last = None
    for _ in range(ATTEMPTS):
        start = time.time()
        try:
            reply, read, wrote = ask(model, prompt(definitions, statement, last))
        except Exception as error:  # a model failure is not a wrong proof, so record it apart
            row["error"] = f"{type(error).__name__}: {error}"[:500]
            break
        middle = time.time()
        proof = extract(reply)
        accepted, message = grade(definitions, statement, proof)
        row["model_seconds"] += middle - start
        row["check_seconds"] += time.time() - middle
        row["input"] += read
        row["output"] += wrote
        row["attempts"].append({"proof": proof, "message": message})
        print(f"{path.stem}: attempt {len(row['attempts'])}: {'accepted' if accepted else 'refused'}", flush=True)
        if accepted:
            row["accepted"] = True
            break
        last = proof, message
    return row


def report(model, rows):
    show = html.escape
    body = ""
    for r in rows:
        state = "Accepted" if r["accepted"] else "Error" if "error" in r else "Not proved"
        details = "".join(
            f"<details><summary>Attempt {i}: {'accepted' if not a['message'] else 'refused'}</summary>"
            f"<pre>{show(a['proof'])}</pre>{'<pre>' + show(a['message']) + '</pre>' if a['message'] else ''}</details>"
            for i, a in enumerate(r["attempts"], 1))
        body += (f"<section><h2>{show(r['task'])}: {state}</h2><p><code>{show(r['statement'])}</code></p>"
                 f"<p>{show(r['error']) if 'error' in r else ''}</p>{details}</section>")
    table = "".join(
        f"<tr><th scope=row>{show(r['task'])}<td>{'Yes' if r['accepted'] else 'Error' if 'error' in r else 'No'}"
        f"<td>{len(r['attempts'])}<td>{r['input']:,}<td>{r['output']:,}<td>{r['model_seconds']:.0f} s<td>{r['check_seconds']:.1f} s"
        for r in rows)
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<meta name="color-scheme" content="dark"><title>Proof benchmark: {show(model)}</title><style>
body{{background:#0f172a;color:#e2e8f0;font:17px/1.6 system-ui;max-width:56rem;margin:auto;padding:2rem 1rem}}
.wide{{overflow-x:auto}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:.5rem;border-bottom:1px solid #334155}}
pre{{background:#1e293b;padding:1rem;overflow:auto;font-size:.85rem;border-radius:6px}}code{{color:#fdba74}}summary{{cursor:pointer;color:#2dd4bf}}
</style><h1>{sum(r['accepted'] for r in rows)} of {len(rows)} theorems proved</h1>
<p>Model: {show(model)}. Date: {time.strftime('%Y-%m-%d')}. Limit: {ATTEMPTS} attempts for each theorem. AnTT checked each proof. The model got the AnTT skill text and the last refusal, and it had no tools.</p>
<div class=wide><table><tr><th>Theorem<th>Proved<th>Attempts<th>Input tokens<th>Output tokens<th>Model time<th>Check time</tr>{table}</table></div>{body}</html>"""


def test():
    definitions, statement = load(HERE / "tasks/1-double.antt")
    top = ("from Prim.Native.Nat use suc, zero, ℕ, ◌+◌\nfrom std.Path use refl, ◌≡◌\n"
           "from bench.Defs use double\n\n")
    good = top + (f"pub solution : {statement}\nunfolding double\nsolution zero = refl\n"
                  "solution (suc n) = omega (solution n)\n")
    accepted, message = grade(definitions, statement, good)
    assert accepted, message
    for name, bad, reason in (
            ("hole", top + f"pub solution : {statement}\nsolution n = ?todo\n", "hole"),
            ("axiom", top + f"axiom pub solution : {statement}\n", "\"axioms\""),
            ("changed statement", top + "pub solution : (n : ℕ) → n ≡ n\nsolution n = refl\n", "TypeMismatch")):
        accepted, message = grade(definitions, statement, bad)
        assert not accepted and reason in message, (name, message)
        print(f"refused, as expected: {name}: {message.splitlines()[0][:150]}")
    for path in sorted(HERE.glob("tasks/*.antt")):  # each task must load, and its statement must parse
        accepted, message = grade(*load(path), "from Prim.Native.Nat use ℕ\npub solution : ℕ\nsolution = 0\n")
        assert not accepted and "TypeMismatch" in message, (path, message)
    print("PASS")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    elif len(sys.argv) == 2 and sys.argv[1].startswith(("claude:", "http:")):
        model = sys.argv[1]
        with ThreadPoolExecutor(JOBS) as pool:
            rows = list(pool.map(lambda p: solve(model, p), sorted(HERE.glob("tasks/*.antt"))))
        out = HERE / "results"
        out.mkdir(exist_ok=True)
        name = re.sub(r"\W+", "-", model)
        (out / f"{name}.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), "utf-8")
        (out / f"{name}.html").write_text(report(model, rows), "utf-8")
        print(f"{sum(r['accepted'] for r in rows)} of {len(rows)} proved. Report: {out / name}.html")
    else:
        sys.exit(__doc__)
