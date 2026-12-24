#include "cache.h"
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static bool power_of_two(uint64_t n) {
    return n && !(n & (n - 1));
}

// MT19937 keeps Random reproducible with the previous GCC C++ engine.
static unsigned random_way(Cache *c) {
    if (c->next == 624) {
        for (unsigned i = 0; i < 624; ++i) {
            uint32_t x = (c->state[i] & 0x80000000u) |
                         (c->state[(i + 1) % 624] & 0x7fffffffu);
            c->state[i] = c->state[(i + 397) % 624] ^ (x >> 1);
            if (x & 1u) c->state[i] ^= 0x9908b0dfu;
        }
        c->next = 0;
    }
    uint32_t x = c->state[c->next++];
    x ^= x >> 11;
    x ^= (x << 7) & 0x9d2c5680u;
    x ^= (x << 15) & 0xefc60000u;
    x ^= x >> 18;
    // Ways is a power of two. Select uniformly using the high bits.
    return (unsigned)(((uint64_t)x * c->ways) >> 32);
}

const char *cache_init(Cache *c, uint64_t bytes, uint64_t block,
                       uint64_t ways, const char *policy, uint64_t seed) {
    if (!power_of_two(bytes) || !power_of_two(block) || bytes < block ||
        !ways || bytes / block > 4096 || (bytes / block) % ways)
        return "Use power-of-two sizes, 1-4096 lines and ways dividing the line count.";
    if (seed > UINT32_MAX) return "Seed exceeds 32 bits.";

    *c = (Cache){0};
    if (strcmp(policy, "LRU") == 0) c->policy = LRU;
    else if (strcmp(policy, "FIFO") == 0) c->policy = FIFO;
    else if (strcmp(policy, "Random") == 0) c->policy = RANDOM_WAY;
    else return "Expected LRU, FIFO or Random.";

    c->block = block;
    c->ways = (unsigned)ways;
    c->sets = (unsigned)(bytes / block / ways);
    c->state[0] = (uint32_t)seed;
    for (unsigned i = 1; i < 624; ++i) {
        uint32_t prev = c->state[i - 1];
        c->state[i] = 1812433253u * (prev ^ (prev >> 30)) + i;
    }
    c->next = 624;
    c->lines = calloc(c->sets * c->ways, sizeof(Line));
    return c->lines ? NULL : "Unable to allocate cache lines.";
}

void cache_destroy(Cache *c) {
    free(c->lines);
    c->lines = NULL;
}

// The caller limits the trace to MAX_READS.
void cache_access(Cache *c, uint64_t address) {
    uint64_t number = address / c->block;
    unsigned set = (unsigned)(number % c->sets);
    uint64_t tag = number / c->sets;
    Line *row = &c->lines[set * c->ways];
    unsigned way, victim = 0, oldest = UINT32_MAX;
    ++c->count;

    // Slots fill in order, so no valid tag can follow the first empty slot.
    for (way = 0; way < c->ways; ++way) {
        if (!row[way].valid || row[way].tag == tag) break;
        unsigned time = c->policy == LRU ? row[way].used : row[way].inserted;
        if (time < oldest) {
            oldest = time;
            victim = way;
        }
    }
    if (way == c->ways)
        way = c->policy == RANDOM_WAY ? random_way(c) : victim;

    Line *line = &row[way];
    bool hit = line->valid && line->tag == tag;
    bool eviction = line->valid && !hit;
    if (c->count <= MAX_EVENTS)
        c->history[c->count - 1] = (Event){address, tag, line->tag, set, way, hit, eviction};

    if (hit) {
        ++c->hits;
        line->used = c->count;
    } else {
        if (eviction) ++c->evictions;
        *line = (Line){true, tag, c->count, c->count};
    }
}

// The CLI rejects empty traces before reporting.
void cache_report(const Cache *c, double hit_time, double penalty, bool details) {
    unsigned misses = c->count - c->hits;
    double miss_rate = (double)misses / c->count;
    printf("{\"accesses\":%u,\"hits\":%u,\"misses\":%u,\"evictions\":%u,"
           "\"hit_rate\":%.16g,\"miss_rate\":%.16g,\"amat\":%.16g",
           c->count, c->hits, misses, c->evictions, (double)c->hits / c->count,
           miss_rate, hit_time + miss_rate * penalty);
    if (details) {
        // Keep 64-bit addresses and tags as strings for browser precision.
        printf(",\"events\":[");
        for (unsigned i = 0; i < c->count && i < MAX_EVENTS; ++i) {
            const Event *e = &c->history[i];
            if (i) putchar(',');
            printf("[\"0x%" PRIx64 "\",%u,%u,\"%" PRIu64 "\",\"%s\",\"",
                   e->address, e->set, e->way, e->tag, e->hit ? "Hit" : "Miss");
            if (e->eviction) printf("%" PRIu64, e->old_tag);
            printf("\"]");
        }
        printf("],\"lines\":[");
        for (unsigned i = 0; i < c->sets * c->ways; ++i) {
            const Line *line = &c->lines[i];
            if (i) putchar(',');
            printf("[%u,%u,%d,\"", i / c->ways, i % c->ways, line->valid);
            if (line->valid) printf("%" PRIu64, line->tag);
            printf("\",%u,%u]", line->inserted, line->used);
        }
        putchar(']');
    }
    puts("}");
}
