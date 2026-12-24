#include "cache.h"
#include <ctype.h>
#include <errno.h>
#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static bool integer(const char *s, uint64_t *out) {
    int base = 10;
    if (s[0] == '0' && (s[1] == 'x' || s[1] == 'X')) {
        base = 16;
        s += 2;
    }
    // strtoull also accepts signs, which are invalid for this CLI.
    if (!isxdigit((unsigned char)*s) || (s[0] == '0' && (s[1] == 'x' || s[1] == 'X')))
        return false;
    char *end;
    errno = 0;
    *out = strtoull(s, &end, base);
    return !errno && end != s && *end == '\0';
}

static bool timing(const char *s, double *out) {
    char *end;
    errno = 0;
    *out = strtod(s, &end);
    return !errno && end != s && !*end && isfinite(*out) && *out >= 0 && *out <= 1e9;
}

static const char *read_trace(Cache *cache) {
    char token[64];
    while (scanf("%63s", token) == 1) {
        // A long token must never become two separate memory reads.
        int next = getchar();
        if (next != EOF && !isspace(next)) return "Address too long.";
        if (cache->count == MAX_READS) return "Maximum 100000 accesses.";
        uint64_t address;
        if (!integer(token, &address)) return "Expected unsigned 64-bit decimal or hex integer.";
        cache_access(cache, address);
    }
    if (ferror(stdin)) return "Cannot read input.";
    return cache->count ? NULL : "Enter at least one address.";
}

static int fail(const char *message) {
    fprintf(stderr, "%s\n", message);
    return EXIT_FAILURE;
}

int main(int argc, char **argv) {
    if (argc != 8 && !(argc == 9 && strcmp(argv[8], "--summary") == 0))
        return fail("Usage: cachelab bytes block ways policy seed hit_ns penalty_ns [--summary]");
    uint64_t bytes, block, ways, seed;
    double hit, penalty;
    if (!integer(argv[1], &bytes) || !integer(argv[2], &block) ||
        !integer(argv[3], &ways) || !integer(argv[5], &seed))
        return fail("Expected unsigned sizes and seed.");
    if (!timing(argv[6], &hit) || !timing(argv[7], &penalty))
        return fail("Timing must be between 0 and 1 billion ns.");

    Cache cache;
    const char *error = cache_init(&cache, bytes, block, ways, argv[4], seed);
    if (error) return fail(error);
    error = read_trace(&cache);
    if (!error) cache_report(&cache, hit, penalty, argc == 8);
    cache_destroy(&cache);
    return error ? fail(error) : EXIT_SUCCESS;
}
