<!-- catalog:start -->
# cpp-parallel-computing

| | |
|---|---|
| Repository | [PawelS12/cpp-parallel-computing](https://github.com/PawelS12/cpp-parallel-computing) (public) |
| Description | Engineering thesis: parallel and concurrent programming in modern C++ — threads, semaphores, execution policies, OpenMP and Boost.Asio on classic problems. |
| Category | Engineering & research |
| Status | finished |
| Language | C++ |
| Years | 2025–2026 |
| Version | [1.0.0](https://github.com/PawelS12/cpp-parallel-computing/releases/tag/v1.0.0) (2026-12-22) |
| Latest release | _2 pull requests · 2 commits · 1 day (2026-12-22)_ |

[Back to the catalog](../README.md)
<!-- catalog:end -->

## About

Examples for my engineering thesis on parallel and concurrent programming in modern C++ (C++17 and C++20). They compare thread management (`std::jthread`, `std::async`), synchronization (mutexes, atomics, condition variables, semaphores), parallel execution policies, OpenMP and the Boost.Asio thread pool on classic problems: producers and consumers, readers and writers, numerical integration, and matrix-vector multiplication with different loop decompositions, with attention to performance and scalability.

Completed in January 2026. Version 1.0.0 keeps the thesis code as submitted and adds a CMake build, CI, the MIT license and documentation of each program.
