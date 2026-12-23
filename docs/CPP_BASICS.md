# C++ for reading CacheLab

Start in src/main.cpp. Python sends a line of text to the compiled program. The operating system calls `main`. A return value of zero indicates success.

```cpp
#include <iostream>
#include <vector>
int main() {
    std::vector<int> tags{0, 1};
    int& first = tags[0];
    first = 2;
    for (int tag : tags) std::cout << tag << ' ';
    return 0;
}
```

This prints 2 and 1. Work through each idea before reading cache.cpp.

- `#include` makes declarations available. A header describes shared types. The compiler translates each .cpp file and the linker connects definitions into one executable. `#pragma once` prevents repeated header inclusion in one translation unit.
- `std::` names the standard library. `std::vector<int>` owns a resizable sequence of integers. Index zero is first. A vector releases its storage when it leaves scope.
- `int&` makes a reference, another name for an existing value. Writing through first updates the vector. Without the ampersand you change a copy.
- `const Line&` lets code read a line without copying or modifying it. A trailing `const` on report promises to leave the cache object unchanged.
- `Line* row` stores an address in the simulator program. `lines.data() + set * ways` moves by whole Line objects. Row indexing uses that starting point. Simulated memory addresses are numbers supplied by the workload and are never dereferenced.
- `using U64 = std::uint64_t` names an unsigned 64-bit integer. `bool` represents true or false. `double` stores fractional values. Integer `3 / 5` yields zero, while `double(3) / 5` yields 0.6.
- `%` gives a remainder. `==` compares, `=` assigns, `!` negates, `&&` requires both conditions, `||` accepts either. Short-circuit evaluation skips later checks once the result is known, protecting division by zero.
- `condition ? a : b` chooses a value. `++count` increments before use. `break` exits a loop. The range loop in the example visits each vector element in order.
- A struct groups fields. `Line line{true, 2, 5, 5};` sets validity, tag and two timestamps in declaration order. A class hides internal state by default. Its public functions define how callers interact with it.
- A constructor initializes an object. Members following the constructor's colon are initialized before the body runs. Each Cache instance owns its counters and seeded generator.
- `std::cin >> token` extracts a whitespace-separated string. `std::cout << value` prints output. `std::hex` changes subsequent integer formatting until `std::dec` restores decimal. Raw strings keep JSON quotes readable.
- `throw` signals an error. `catch` in main prints the message to the error stream so successful output remains valid JSON.

## Practice

Trace `address = 12`, `block = 4` and `sets = 2` on paper. Division yields block 3. The remainder selects set 1 and another division yields tag 1. Find the same operations in Cache::access. Then follow what changes on a second read of address 13.
