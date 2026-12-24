"""Optional migration check. Run after compiling the archived GCC C++ engine."""
import json
from pathlib import Path
import random
import subprocess

BUILD = Path(__file__).resolve().parents[1] / "build"


def run(name, args, trace):
    result = subprocess.run([str(BUILD / name), *map(str, args)], input=trace,
                            capture_output=True, text=True, check=True, timeout=30)
    return json.loads(result.stdout)


def main():
    rng = random.Random(2026)
    traces = ["0 4 0 8 0", "0xFFFFFFFFFFFFFFFF 0 1 0Xf 15 16",
              " ".join(str(rng.randrange(65536)) for _ in range(3000))]
    checked = 0
    for ways in (1, 2, 4, 8, 16):
        for policy in ("FIFO", "LRU", "Random"):
            for seed in (0, 42, 2**32 - 1):
                args = [64, 4, ways, policy, seed, 1.5, 90]
                for trace in traces:
                    actual = run("cachelab.exe", args, trace)
                    reference = run("cachelab_cpp.exe", args, trace)
                    if actual != reference:
                        raise AssertionError((args, trace[:40]))
                    checked += 1
    print(f"{checked} complete C and C++ results matched.")


if __name__ == "__main__":
    main()
