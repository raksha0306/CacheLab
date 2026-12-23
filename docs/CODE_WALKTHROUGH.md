# Follow one simulation through the code

## 1. Startup

setup.bat creates .venv if missing, installs requirements.txt and invokes build.bat. The latter selects a local compiler, builds both translation units and statically links the executable. The batch files use setlocal to limit environment changes and change to their own directory using a quoted path. run.bat starts Streamlit on localhost. test.bat rebuilds and runs pytest. The theme comes from .streamlit/config.toml.

## 2. dashboard/app.py

Streamlit executes the script from top to bottom when a widget changes. The sidebar first selects a capacity and filters block sizes to legal line counts. One way represents direct mapping. A single set has as many ways as lines. Intermediate powers of two are offered when possible.

The first sequential example runs automatically. The signature groups all inputs. After a run, session_state.saved holds the signature and returned results. Changing controls hides stale metrics. Invalid input displays an error and stops that render. The CSV branch checks size and decodes UTF-8 before parsing.

The overview builds cards and a summary table for export. The access table adds a one-based Step column. Cache explorer uses the final line records. The compare function converts a dictionary of summary records into a DataFrame, renders a stacked bar chart and exposes the underlying values. The download function serializes a frame without its pandas index and provides a CSV button.

## 3. dashboard/workloads.py

- `parse` reads a single column with Python's CSV reader or splits custom text on commas and whitespace. It removes an optional CSV header, validates the count, tests decimal and hexadecimal spelling, then checks the 64-bit limit. Leading zeroes in decimal remain decimal.
- `generate` returns a list of integers. Sequential uses 4 × i. Strided uses stride × i. Repeated uses 4 × (i modulo span), so each loop returns to zero. Random creates a new seeded generator and samples below span.

## 4. dashboard/simulator.py

`simulate` finds the executable relative to its own file, passes arguments as a list without a shell, joins addresses with spaces and waits up to 30 seconds. A failed exit produces an error. json.loads turns successful output into Python dictionaries and lists.

`analyze` uses a nested `run` function to remember results by ways and policy for this one trace. The first request keeps detail, later unique runs ask for summaries. The nested `metrics` function excludes events and lines from comparisons. This avoids repeating the selected simulation and keeps all other input parameters constant.

## 5. src/main.cpp

`main` checks the argument count and optional summary flag. `integer` detects a hex prefix, selects base 16 or 10 and uses from_chars. Both its status and end pointer must indicate a complete conversion. `timing` uses stod and rejects trailing text, nonfinite values and values outside 0–1 billion ns. main constructs one Cache, streams each token through access and calls report once. Exceptions produce an error message and exit code 1.

## 6. src/cache.h and src/cache.cpp

`Line` holds validity, tag, insertion time and most recent use. `Event` captures one lookup and the previous tag for eviction reporting. `Cache` owns a flat vector of lines, geometry, policy, generator, counters and bounded history.

`powerOfTwo` checks for one set bit. Subtracting one clears the lowest set bit and fills lower bits. The bitwise AND therefore returns zero for a positive power of two. The constructor validates sizes, policy and seed, calculates the number of sets and allocates initially invalid lines.

### Cache::access

1. Increment the access counter, also used as a logical timestamp. Reject more than 100,000 accesses.
2. Divide by block size, then compute the set by remainder and tag by division. Start at vector index set × ways.
3. Search the set. Stop at a matching tag or first invalid slot. There are no holes because fills use the first free slot and replacements overwrite in place.
4. A full-set miss requires a victim. Random draws a uniform way. FIFO tracks the smallest insertion timestamp and LRU the smallest last-use timestamp. The second search locates that timestamp. Timestamps are unique because each step touches only one line.
5. Record the old tag before overwriting. A hit updates only last use. A miss installs a valid line with both timestamps equal to the current step. Only replacing a valid line increments evictions.

For the reference trace with two ways, step 3 updates block zero's last use to 3 but leaves its insertion time at 1. At step 4 LRU chooses block one, whose last use was 2. FIFO chooses block zero.

### Cache::report

Reject an empty trace. Compute misses by subtraction and use floating-point division for rates. Multiply the miss fraction by the additional penalty and add hit time. The JSON object includes accesses, hits, misses, evictions, hit_rate, miss_rate and amat. Detailed mode adds two arrays.

| Record | Fields in order |
|---|---|
| events | Hex address, set, way, decimal tag, Hit or Miss, evicted tag or empty string |
| lines | Set, way, valid flag, decimal tag or blank, insertion step, last-use step |

String addresses and tags preserve exact values beyond browser integer precision. The first 1,000 events are retained even in summary runs. All accesses update the final lines.

## 7. dashboard/charts.py

`rates` draws the hit and miss counts as a ring. `cumulative` divides running hit counts by step number. `timeline` plots the selected set against each step, with hover details for address and victim. `comparison` stacks hit and miss fractions by configuration. Teal indicates hits and orange indicates misses.

## 8. Cost and tests

Let N be accesses, L lines, W ways and D = min(N, 1000). Construction costs O(L). A lookup scans at most W lines twice, so total engine time is O(L + NW) and memory is O(L + D). Direct lookup costs O(1). Fully associative lookup costs O(L). The dashboard stores O(N) trace data and serializes it once per distinct run. At most five distinct runs are needed. The fully associative comparison can dominate runtime.

- tests/test_simulator.py checks the reference counts and victims, block boundaries, hexadecimal input and policy differences. Its nested run helper replays seeds. test_against_ordered_lists uses independent queues of block numbers, moving hits to the back only for LRU. Rejection and detail-bound tests check invalid inputs and complete accounting.
- tests/test_workloads.py reads the examples, checks constructed sequences and reproducibility, then rejects malformed CSV entries.
- tests/test_dashboard.py changes the Streamlit controls, clicks Run Simulation, reads metrics and event addresses, counts download buttons and checks that bad input clears visible metrics.

For debugging, start with the README command, compare the JSON events with your paper trace, then run the same settings in the app.
