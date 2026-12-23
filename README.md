# CacheLab — CPU Cache Simulator and Memory Performance Analyzer

Explore how placement, replacement and locality affect a single-level cache. The C++17 engine models reads of byte addresses. The Streamlit app uses actual engine output for every chart. Times are estimates, independent of the host CPU.

## Start on Windows

Open the CacheLab folder in VS Code. Choose **Terminal → New Terminal**. In PowerShell run

```powershell
.\setup.bat
.\test.bat
.\run.bat
```

Setup creates a private .venv, installs the four packages in requirements.txt and calls build.bat. The first install needs Internet access. Tests rebuild the engine. After setup just use .\run.bat and open the localhost URL printed in the terminal. Press Ctrl+C to stop. Rerun .\build.bat after editing C++. Restart the app after rebuilding.

### Prerequisites for a new Windows 10 PC

- Install 64-bit Python 3.13 with pip and **Add python.exe to PATH** enabled. Check `python --version` and `python -m pip --version` in a new terminal.
- Use a C++17 compiler with integer from_chars. This project was built with MSYS2 UCRT64 GCC 14.1. If missing, install MSYS2 in C:\msys64 and open its UCRT64 terminal. Run `pacman -Syu`, reopen if prompted, repeat the update, then run `pacman -S --needed mingw-w64-ucrt-x86_64-gcc`.
- The build script selects C:\msys64\ucrt64\bin locally before trying G++ on PATH. If PowerShell shows an older compiler, check `C:\msys64\ucrt64\bin\g++.exe --version`. No permanent PATH change is needed.
- Git and VS Code are useful for development. Check `git --version` and `code --version`. Run scripts from the project folder, including when its path contains spaces.
- If the default port is busy use `.\run.bat --server.port 8502`. For missing Python modules rerun setup. Use a local copy of the project and recreate .venv if moving between computers.

## First experiment

Choose 8 bytes, then a 4-byte block, Direct mapped, LRU and Custom. Keep `0, 4, 0, 8, 0` and click **Run Simulation**. Inspect step 4 in Access analysis. Now choose Fully associative and run again. The final read becomes a hit.

| Layout | Hits | Misses | Evictions | Hit rate | AMAT |
|---|---:|---:|---:|---:|---:|
| Direct | 1 | 4 | 2 | 20% | 81 ns |
| Fully associative LRU | 2 | 3 | 1 | 40% | 61 ns |

AMAT = hit time + miss fraction × additional miss penalty. Defaults are 1 ns and 100 ns. A 40% hit rate means 0.60 misses per access on average.

## Experiments and exports

- Sequential reads advance by four bytes. Strided advances by a chosen number of bytes. Repeated loops over a chosen number of four-byte words. Random samples byte addresses from zero to the range limit exclusive. Seed controls both generation and random eviction using separate generators.
- Custom accepts commas or whitespace. CSV accepts UTF-8, one unsigned decimal or 0x hexadecimal address per row, optional `address` header. Try examples/validation.csv. CSV size limit is 4 MB. Each address models one lookup, even at a block boundary.
- Overview exports aggregate results. Access analysis exports up to the first 1,000 events. Cache explorer exports final lines. Comparisons exports policy and organization tables with rates as fractions and AMAT in ns. Keep your original workload to replay a run.
- Organizations share capacity and block size. The middle option uses two ways unless you select another set associativity. It appears for at least four lines. Policies share placement. Direct mapping gives them identical results.

## Architecture and CLI

Streamlit → Python trace generation → subprocess → C++ cache → JSON → pandas and Plotly. No trace files are written during a run.

```powershell
'0 4 0 8 0' | .\build\cachelab.exe 8 4 2 LRU 42 1 100
```

Arguments in order are capacity bytes, block bytes, ways, policy (LRU, FIFO or Random), seed, hit ns and additional penalty ns. Optional final `--summary` skips detail output. Standard input accepts whitespace-separated addresses. Invalid input returns a nonzero status and diagnostics on stderr.

## Model limits

Cold start, one level, reads only. No writes, prefetching, coherence, hardware counters or cycle accuracy. Power-of-two capacity and block size, at most 4,096 lines, 1–100,000 reads. The UI offers capacities through 128 KiB. Detail charts are bounded, while counters and final state cover all reads. Random choices can differ across C++ library implementations.

## Study path

1. [Computer architecture](docs/PREREQUISITES.md)
2. [C++ fundamentals](docs/CPP_BASICS.md)
3. [Implementation walkthrough](docs/CODE_WALKTHROUGH.md)
4. [Interview questions](docs/INTERVIEW_PREPARATION.md)
5. [Practice explanations](docs/PROJECT_EXPLANATION.md)
6. [Resume wording](docs/RESUME_DESCRIPTION.md)
