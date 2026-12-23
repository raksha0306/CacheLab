# From memory to a cache hit

A CPU executes instructions. An instruction might load a value from RAM, the working memory that holds active code and data. Think of RAM as numbered bytes. An address identifies a byte. Decimal 16 and hexadecimal 0x10 name the same location.

A cache keeps a smaller collection of recently fetched memory blocks closer to the CPU. A **block** is an aligned range of consecutive addresses. A **line** is a slot where one block can reside. With four-byte blocks the ranges are 0–3, 4–7, 8–11 and so on. Reading 3 after 0 can hit because both belong to block zero.

A valid bit tells us whether a slot holds a block. A matching valid tag means **hit**. A **miss** brings a block into the model. If all eligible slots are occupied, one block must leave. That removal is an **eviction**. A first encounter is a compulsory miss. Reuse can also miss when blocks compete for slots (conflict) or the working set exceeds capacity (capacity). CacheLab counts misses together.

## Finding the right line

Group lines into sets. The number of lines per set is the number of ways. For capacity C, block size B and ways W, there are C/B lines and S = C/(B × W) sets. Integer division discards the remainder.

- Offset = address % B, the byte within a block.
- Block number = address / B.
- Set = block number % S, the group to search.
- Tag = block number / S, the identity within that group.

For 32 bytes, four-byte blocks and two ways there are four sets. Address 29 has offset 1, block 7, set 3 and tag 1. Address 13 has the same set and offset but tag 0. Both fit together. The simulator only needs block identity, so it discards the offset after division.

Direct mapping gives each block one possible line. Fully associative placement allows any line. Set-associative placement allows any way in one set.

## Work through five reads

With two four-byte lines and direct mapping, blocks 0 and 2 both require set 0. With fully associative LRU, the most recently used block survives step four.

| Step | Address | Direct lines after read | Fully associative lines after read |
|---|---:|---|---|
| 1 | 0 | 0, empty · miss | 0, empty · miss |
| 2 | 4 | 0, 1 · miss | 0, 1 · miss |
| 3 | 0 | 0, 1 · hit | 0, 1 · hit |
| 4 | 8 | 2, 1 · miss | 0, 2 · miss |
| 5 | 0 | 0, 1 · miss | 0, 2 · hit |

FIFO evicts the earliest arrival. LRU evicts the block with the earliest last use. Random draws a way on each full-set miss. For FIFO, step 3 leaves arrival order unchanged. Predict step 5 and check Comparisons.

## Why programs behave differently

Temporal locality means using the same data again soon. Spatial locality means using nearby data. Try a repeated loop of four words, then a stride equal to the cache capacity. Watch which sets receive reads. Change only one parameter per experiment.

For five reads and three misses the miss fraction is 3/5. With 1 ns charged on every read and 100 ns extra on each miss, total modeled time is 305 ns. Divide by five to get 61 ns per read. Real systems have more cache levels and overlapping operations.
