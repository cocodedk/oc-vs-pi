"""report.py: one bullet per agent from runs/: model, thinking, seconds, pi's price estimate, tokens, hidden checks passed."""
import json
import pathlib
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
RUNS = HERE / (sys.argv[1] if len(sys.argv) > 1 else "runs")



def events(agent):
    for line in (RUNS / f"{agent}.json").read_text().splitlines():
        if line.startswith("{"):
            yield json.loads(line)


def opencode():
    t = {"input": 0, "output": 0, "reasoning": 0, "cacheRead": 0, "cacheWrite": 0, "cost": 0.0, "steps": 0}
    for e in events("opencode"):
        if e["type"] == "step_finish":
            p, k = e["part"], e["part"]["tokens"]
            t["input"] += k["input"]; t["output"] += k["output"]; t["reasoning"] += k.get("reasoning", 0)
            t["cacheRead"] += k["cache"]["read"]; t["cacheWrite"] += k["cache"]["write"]
            t["cost"] += p.get("cost", 0); t["steps"] += 1
    model, _, variant = (RUNS / "opencode.model").read_text().strip().partition("#")
    return model, variant, t


def pi():
    t = {"input": 0, "output": 0, "reasoning": 0, "cacheRead": 0, "cacheWrite": 0, "cost": 0.0, "steps": 0}
    model = thinking = ""
    for e in events("pi"):
        m = e.get("message", {})
        if e["type"] == "message_end" and m.get("role") == "assistant":
            u = m["usage"]
            for k in ("input", "output", "reasoning", "cacheRead", "cacheWrite"):
                t[k] += u.get(k, 0)
            t["cost"] += u["cost"]["total"]; t["steps"] += 1
            model, thinking = f'{m["provider"]}/{m["model"]}', m.get("thinkingLevel", "")
    return model, thinking, t


def check(agent):
    r = subprocess.run([sys.executable, "-I", str(HERE / "hidden/check.py"), str(RUNS / agent)],
                       capture_output=True, text=True)
    return r.stdout.strip() or "no roman.py: " + r.stderr.strip().splitlines()[-1]


for name, fn in (("opencode", opencode), ("pi", pi)):
    model, level, t = fn()
    secs = float((RUNS / f"{name}.secs").read_text())
    print(f"- **{name}**: {model} ({level}), {secs:.0f} s, est. ${t['cost']:.4f} (list price, not paid), {t['steps']} model calls, "
          f"tokens in {t['input']} / out {t['output']} / reasoning {t['reasoning']} / cache read {t['cacheRead']} "
          f"/ cache write {t['cacheWrite']}, hidden checks {check(name)}")
