#include "cache.h"
#include <charconv>
#include <cmath>
#include <iostream>
#include <stdexcept>

U64 integer(std::string s) {
    bool hex = s.substr(0,2) == "0x" || s.substr(0,2) == "0X";
    U64 value;
    auto end = s.data() + s.size();
    auto result = std::from_chars(s.data() + (hex ? 2 : 0), end, value, hex ? 16 : 10);
    if (result.ec != std::errc{} || result.ptr != end)
        throw std::invalid_argument("Expected unsigned 64-bit decimal or hex integer.");
    return value;
}

double timing(std::string s) {
    size_t used;
    double t = std::stod(s, &used);
    if (used != s.size() || !std::isfinite(t) || t < 0 || t > 1e9)
        throw std::invalid_argument("Timing must be between 0 and 1 billion ns.");
    return t;
}

int main(int argc, char** argv) {
    try {
        if (argc != 8 && !(argc == 9 && std::string(argv[8]) == "--summary"))
            throw std::invalid_argument("Usage: cachelab bytes block ways policy seed hit_ns penalty_ns [--summary]");
        Cache cache(integer(argv[1]),integer(argv[2]),integer(argv[3]),argv[4],integer(argv[5]));
        double hit = timing(argv[6]), penalty = timing(argv[7]);
        std::string token;
        while (std::cin >> token) cache.access(integer(token));
        cache.report(hit, penalty, argc == 8);
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
