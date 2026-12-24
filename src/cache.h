#ifndef CACHE_H
#define CACHE_H
#include <stdbool.h>
#include <stdint.h>

#define MAX_EVENTS 1000
#define MAX_READS 100000

typedef enum { LRU, FIFO, RANDOM_WAY } Policy;

typedef struct {
    bool valid;
    uint64_t tag;
    unsigned inserted, used;
} Line;

typedef struct {
    uint64_t address, tag, old_tag;
    unsigned set, way;
    bool hit, eviction;
} Event;

typedef struct {
    uint64_t block;
    unsigned ways, sets, count, hits, evictions;
    Policy policy;
    Line *lines;
    Event history[MAX_EVENTS];
    uint32_t state[624];
    unsigned next;
} Cache;

const char *cache_init(Cache *cache, uint64_t bytes, uint64_t block,
                       uint64_t ways, const char *policy, uint64_t seed);
void cache_access(Cache *cache, uint64_t address);
void cache_report(const Cache *cache, double hit_time, double penalty, bool details);
void cache_destroy(Cache *cache);
#endif
