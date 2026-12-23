# CacheLab interview practice

Try answering aloud before reading each explanation.

## Architecture

1. **What problem does CacheLab solve?** It makes the consequences of cache placement and replacement visible for a known address trace.
2. **What is an address?** A number identifying a byte in the modeled address space.
3. **What is a block?** An aligned group of consecutive bytes fetched together in the model.
4. **What is a line?** One cache slot that can represent one block.
5. **Why store only metadata?** Hits and misses depend on block identity. No instruction consumes the actual byte contents.
6. **Why use a valid bit?** Tag zero is legitimate. An unused line must miss even if its initialized tag equals zero.
7. **What is temporal locality?** Accessing recently used data again, as in the repeated workload.
8. **What is spatial locality?** Accessing nearby bytes, as in sequential reads within one block.
9. **How many lines fit in 1 KiB with 64-byte blocks?** 1,024 divided by 64 gives 16 lines.
10. **How many sets does that give at four ways?** Four sets, each holding four lines.
11. **How do you calculate the set?** Divide the byte address by block size and take the remainder modulo the set count.
12. **What does the tag identify?** Which of the many blocks mapping to one set currently occupies a way.
13. **Why can offsets be ignored here?** Every byte within a block has the same placement and hit status.
14. **How do you recover a block number?** Multiply its tag by the number of sets and add the set index.
15. **What is a cold start?** All valid bits begin false on each new simulation.
16. **What is a conflict miss?** A reused block is absent because placement forced competing blocks into limited ways even when other slots were available.

## Placement and replacement

17. **How does direct mapping work?** One possible line per block, selected by its set index.
18. **How does fully associative mapping work?** One set spans all lines, allowing every block to use any line.
19. **What is the compromise in set associativity?** Several candidate slots reduce conflicts while bounding search length.
20. **Why are direct-mapped policy results identical?** The only way must be used on every replacement.
21. **When does an eviction occur?** A miss requires replacing an already valid line.
22. **How does FIFO choose?** Minimum insertion timestamp among eligible ways.
23. **How does LRU choose?** Minimum last-use timestamp among eligible ways.
24. **Why store two timestamps?** Hits refresh recency while preserving arrival order.
25. **When is randomness used?** On a full-set miss with Random replacement. Free slots are filled deterministically.
26. **Why use seeds?** They let us replay workloads and random decisions in the same environment.
27. **Why does the reference direct cache hit once?** Step 3 reuses block zero. Step 4 replaces it, so step 5 misses.
28. **Why does fully associative LRU hit twice?** Step 3 refreshes block zero. Step 4 evicts block one, leaving zero for step 5.
29. **Does FIFO also hit twice here?** No. Block zero arrived first, so FIFO replaces it at step 4.
30. **Why is stopping at the first invalid line safe?** Lines fill in order and the model has no operation that creates holes.

## Metrics and engineering

31. **How do you calculate AMAT?** Add hit time to the miss fraction multiplied by the additional miss penalty.
32. **Why use a fraction instead of a percentage number?** Three misses in five accesses contribute 0.6 times the penalty. Using 60 would exaggerate the extra time a hundredfold.
33. **What is the reference AMAT improvement?** The modeled average falls from 81 to 61 ns, a 20 ns difference for this trace.
34. **Can these results predict laptop execution time?** No. The model omits overlapping requests, other levels, instruction execution and many hardware details.
35. **What is the lookup complexity?** O(W) for W ways, reducing to constant time for direct mapping.
36. **What is engine memory complexity?** O(L + D) for L lines and D retained access events.
37. **Why use a vector?** Contiguous storage gives easy arithmetic for locating each set and automatic cleanup.
38. **Why use unsigned 64-bit integers?** They cover nonnegative addresses up to 2^64 − 1.
39. **How are bad addresses rejected?** Python checks spelling and range. C++ independently checks conversion success and complete token consumption.
40. **Why use a subprocess?** A simple CLI keeps the C++ program independently testable and avoids a Python extension build.
41. **Why use JSON?** A single response can contain both aggregate metrics and nested event and line records.
42. **Why quote the full address?** Some browser number representations lose precision above 2^53 − 1.
43. **How do you avoid misleading comparisons?** Reuse the identical input sequence and timing model. Vary one configuration dimension per comparison.
44. **What happens for a 100,000-read trace?** Every access counts. The event display stops at 1,000 and the line table represents the final state.
45. **How did you verify policy behavior?** Compare engine outcomes and evicted tags with ordered Python lists on a fixed random trace across four associativities.
46. **Which invariants would you monitor?** Hits plus misses equals accesses, evictions never exceed misses and valid line count equals misses minus evictions.
47. **How could you speed up full associativity?** A tag lookup map and an ordered recency list could provide average constant-time LRU updates at greater implementation cost.
48. **What would a write-back extension require?** Add read/write operations, dirty bits and a cost for writing modified victims to the next level. The current engine models reads only.
