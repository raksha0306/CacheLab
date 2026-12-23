import json
from pathlib import Path
import subprocess

EXE = Path(__file__).resolve().parents[1] / "build" / "cachelab.exe"
POLICIES = ["LRU", "FIFO", "Random"]


def simulate(trace, capacity, block, ways, policy, seed=42, hit=1, penalty=100, summary=False):
    args = [capacity, block, ways, policy, seed, hit, penalty]
    command = [str(EXE), *map(str, args)]
    if summary:
        command.append("--summary")
    if not EXE.exists():
        raise RuntimeError("Run build.bat to compile CacheLab.")
    try:
        process = subprocess.run(command, input=" ".join(map(str, trace)), text=True,
                                 capture_output=True, timeout=30)
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError("Simulation timed out. Try a shorter trace.") from exc
    if process.returncode:
        raise ValueError(process.stderr.strip() or "Simulation failed.")
    return json.loads(process.stdout)


def analyze(trace, capacity, block, ways, policy, seed, hit, penalty, comparison_ways):
    results = {}

    def run(w, p):
        if (w, p) not in results:
            results[w, p] = simulate(trace, capacity, block, w, p, seed, hit, penalty,
                                     summary=bool(results))
        return results[w, p]

    def metrics(result):
        return {k: v for k, v in result.items() if k not in ("events", "lines")}

    primary = run(ways, policy)
    policies = {p: metrics(run(ways, p)) for p in POLICIES}
    layouts = {"Direct": 1, "Fully associative": capacity // block}
    if capacity // block >= 4:
        layouts[f"{comparison_ways}-way"] = comparison_ways
    return primary, policies, {name: metrics(run(w, policy)) for name, w in layouts.items()}
