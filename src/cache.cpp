#include "cache.h"
#include <iomanip>
#include <iostream>
#include <stdexcept>

static bool powerOfTwo(U64 n) {
    return n && !(n & (n - 1));
}

Cache::Cache(U64 bytes, U64 blockSize, U64 associativity, std::string replacement, U64 seed)
    : block(blockSize), ways(associativity), policy(replacement), random(seed) {
    if (!powerOfTwo(bytes) || !powerOfTwo(block) || !ways || bytes < block ||
        bytes / block > 4096 || (bytes / block) % ways)
        throw std::invalid_argument("Use power-of-two sizes, 1-4096 lines and ways dividing the line count.");
    if (policy != "LRU" && policy != "FIFO" && policy != "Random")
        throw std::invalid_argument("Expected LRU, FIFO or Random.");
    if (seed > UINT32_MAX) throw std::invalid_argument("Seed exceeds 32 bits.");
    sets = bytes / block / ways;
    lines.resize(bytes / block);
}

void Cache::access(U64 address) {
    if (++count > 100000) throw std::invalid_argument("Maximum 100000 accesses.");
    U64 number = address / block;
    U64 set = number % sets, tag = number / sets;
    Line* row = lines.data() + set * ways;
    U64 way = 0, oldest = 0;
    // Empty slots are filled in order, so nothing valid follows the first hole.
    for (; way < ways; ++way) {
        if (!row[way].valid || row[way].tag == tag) break;
        U64 ageKey = policy == "LRU" ? row[way].used : row[way].inserted;
        if (!way || ageKey < oldest) oldest = ageKey;
    }
    if (way == ways) {
        if (policy == "Random")
            way = std::uniform_int_distribution<unsigned>(0, ways - 1)(random);
        else {
            way = 0;
            while ((policy == "LRU" ? row[way].used : row[way].inserted) != oldest) ++way;
        }
    }
    Line& line = row[way];
    bool hit = line.valid && line.tag == tag;
    bool eviction = line.valid && !hit;
    if (count <= 1000) history.push_back({address,set,tag,way,hit,eviction,line.tag});
    hits += hit;
    evictions += eviction;
    if (hit) line.used = count;
    else line = {true,tag,count,count};
}

void Cache::report(double hitTime, double penalty, bool details) const {
    if (!count) throw std::invalid_argument("Enter at least one address.");
    double miss = double(count - hits) / count;
    auto& out = std::cout;
    out << std::setprecision(16) << R"({"accesses":)" << count
        << R"(,"hits":)" << hits << R"(,"misses":)" << count - hits
        << R"(,"evictions":)" << evictions << R"(,"hit_rate":)" << double(hits)/count
        << R"(,"miss_rate":)" << miss << R"(,"amat":)" << hitTime + miss * penalty;
    // Quote addresses and tags to preserve all 64 bits in browser tables.
    if (details) {
        out << R"(,"events":[)";
        bool first = true;
        for (const auto& e : history) {
            if (!first) out << ',';
            first = false;
            out << R"(["0x)" << std::hex << e.address << R"(",)" << std::dec << e.set
                << ',' << e.way << R"(,")" << e.tag << R"(",")" << (e.hit?"Hit":"Miss")
                << R"(",")" << (e.eviction?std::to_string(e.oldTag):"") << R"("])";
        }
        out << R"(],"lines":[)";
        for (U64 i=0; i<lines.size(); ++i) {
            const Line& l = lines[i];
            if (i) out << ',';
            out << '[' << i/ways << ',' << i%ways << ',' << l.valid << R"(,")"
                << (l.valid?std::to_string(l.tag):"") << R"(",)" << l.inserted << ',' << l.used << ']';
        }
        out << ']';
    }
    out << "}\n";
}
