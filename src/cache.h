#pragma once
#include <cstdint>
#include <random>
#include <string>
#include <vector>

using U64 = std::uint64_t;

struct Line {
    bool valid = false;
    U64 tag = 0, inserted = 0, used = 0;
};

struct Event {
    U64 address, set, tag, way;
    bool hit, eviction;
    U64 oldTag;
};

class Cache {
    U64 block, ways, sets;
    std::string policy;
    std::mt19937 random;
    std::vector<Line> lines;
    U64 count = 0, hits = 0, evictions = 0;
    std::vector<Event> history;
public:
    Cache(U64 bytes, U64 blockSize, U64 associativity, std::string replacement, U64 seed);
    void access(U64 address);
    void report(double hitTime, double penalty, bool details) const;
};
