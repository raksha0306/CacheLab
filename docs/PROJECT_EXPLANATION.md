# Practice explaining CacheLab

Use these as speaking notes. Practice the live trace before an interview and describe your use of AI assistance accurately.

## 30 seconds

CacheLab is a C++17 cache simulator with a Python dashboard. It lets me replay a memory trace, change cache organization or replacement policy and see exactly which accesses hit or miss. In a five-read example, direct mapping gives one hit and fully associative LRU gives two. The dashboard shows the eviction that explains the difference, and automated tests check both outcomes.

## 2 minutes

I wanted a practical way to understand why two caches of the same capacity can behave differently. CacheLab separates the simulation from the interface. A C++ program reads byte addresses and maintains a vector of cache lines. Python generates workloads or reads a CSV, runs the program and sends its JSON results to Plotly charts and Streamlit tables.

The key idea is that an address identifies a block. The block determines the set to search, and a matching valid tag gives a hit. On a miss the simulator prefers an empty line. When a set is full, FIFO uses arrival time, LRU uses the last access time and Random draws a way.

For example, use two lines with four bytes per block and read zero, four, zero, eight, zero. Direct mapping forces zero and eight into the same slot. The fourth access removes zero. Fully associative LRU can keep zero because it was just used. That single decision changes the hit rate from 20 to 40 percent.

I checked this behavior using fixed expectations, independent Python lists and tests that operate the dashboard controls. The average time is an estimate based on adjustable costs. The project deliberately starts with one cold cache and read-only traces, so I can explain every modeled decision.

## 5 minutes with a live demonstration

**Minute 1 — Frame the experiment.** Open the default overview. Explain the gap between CPU demand and memory latency. Point out that the trace contains byte addresses and that the simulator stores metadata. With 64-byte blocks, each group of sixteen aligned four-byte sequential reads needs one initial fill. Show 512 reads, 32 misses and 480 hits. Explain why moving ahead continuously still benefits from spatial locality.

**Minute 2 — Derive placement.** Choose 8 bytes and a block size of 4. Select Direct mapped and Custom. Write the five addresses on paper and divide each by four. The blocks are 0, 1, 0, 2, 0. Taking each block modulo two gives sets 0, 1, 0, 0, 0. Run the trace and point to the valid lines and tags. Explain that tag zero is legal and why an empty slot needs its own valid flag.

**Minute 3 — Explain a replacement.** Open Access analysis and walk through every row. The first two misses fill empty slots. The third read hits. The fourth read replaces the block in set zero. The fifth read brings it back. Switch to Fully associative and LRU. Show that the fourth read now evicts block one. Open Comparisons. Explain why FIFO still removes block zero and why every policy gave the same direct-mapped result. Describe how comparing the same trace avoids confounding workload differences with policy effects.

**Minute 4 — Connect behavior to cost.** Write the AMAT equation. Each access pays 1 ns in the example. Each miss adds 100 ns. Four misses in five reads cost 405 ns total. Three cost 305 ns. Divide by five and identify 81 and 61 ns in the dashboard. Change the penalty to zero and rerun. Both timing estimates become 1 ns while hit counts stay the same. Explain why larger caches and greater associativity can affect real hardware hit latency even though this simple experiment holds it constant.

**Minute 5 — Discuss engineering choices.** Show the standalone CLI in the README and explain the subprocess boundary. Describe the flat vector, logical timestamps and linear search within a set. Discuss worst-case O(NW) lookup work and the display limit for long traces. Show the tests for malformed input, fixed reference counts and comparison with an independent queue model. Finish with limitations, including no writes or multilevel behavior. A possible extension is to add dirty bits and count write-backs. Explain how you would first test a dirty eviction against a hand-worked trace.
