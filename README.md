# Project catalog

[![version](https://img.shields.io/badge/version-0.1.1-blue)](CHANGELOG.md)

Catalog of my GitHub repositories with their category and current version: the ones I am working on first, then the finished ones, the most recent first.

<!-- catalog:start -->
| Repository | Category | Description | Version | Language | Years | Visibility | Status |
|---|---|---|---|---|---|---|---|
| [dev-workflow](https://github.com/PawelS12/dev-workflow) · [details](projects/dev-workflow.md) | Tools | Shared release tooling for my projects: Git workflow conventions, changelog by pull request, SemVer tags and reusable GitHub Actions. | [1.2.0](https://github.com/PawelS12/dev-workflow/releases/tag/v1.2.0) | Python | 2026–now | public | active |
| [smart-home-simulator](https://github.com/PawelS12/smart-home-simulator) · [details](projects/smart-home-simulator.md) | Projects | Smart home simulation in C++: rooms with sensors and actuators (heating, lights, locks, windows, alarms) that react to a changing environment. | — | C++ | 2025–now | private | active |
| [finite-element-method](https://github.com/PawelS12/finite-element-method) · [details](projects/finite-element-method.md) | Engineering & research | Finite element method in C++ for steady-state heat transfer: reads the grid and parameters from files, builds the FEM matrices and solves for temperatures. | — | C++ | 2024–now | private | active |
| [cpp-parallel-computing](https://github.com/PawelS12/cpp-parallel-computing) · [details](projects/cpp-parallel-computing.md) | Engineering & research | Engineering thesis: parallel and concurrent programming in modern C++ — threads, semaphores, execution policies, OpenMP and Boost.Asio on classic problems. | [1.0.0](https://github.com/PawelS12/cpp-parallel-computing/releases/tag/v1.0.0) | C++ | 2025–2026 | public | finished |
| [diabetic-retinopathy-ai](https://github.com/PawelS12/diabetic-retinopathy-ai) · [details](projects/diabetic-retinopathy-ai.md) | Engineering & research | Diabetic Retinopathy Classification using EfficientNet-B2 | — | Python | 2025 | public | finished |
| [data-analysis-with-R](https://github.com/PawelS12/data-analysis-with-R) | University coursework | Programs From My University Course written in R Markdown: R basics, data import, dplyr, ggplot2 and tidymodels regression projects. | — | R | 2025 | private | finished |
| [media-masters-website](https://github.com/PawelS12/media-masters-website) | University coursework | University project: a responsive website for Media Masters, a social media marketing agency, presenting its services and achievements. | — | TypeScript | 2025 | private | finished |
| [shelter-manager](https://github.com/PawelS12/shelter-manager) | University coursework | Animal shelter manager in Java: a JavaFX GUI and a Spring Boot REST API over the same data on shelters, animals and ratings. | — | Java | 2024–2025 | private | finished |
| [parallel-programming](https://github.com/PawelS12/parallel-programming) | University coursework | Programs From My University Course written in C (pthreads, OpenMP, MPI) and Java. | — | C | 2024–2025 | private | finished |
| [library-manager](https://github.com/PawelS12/library-manager) · [details](projects/library-manager.md) | Projects | Library management in C++ with SQLite: add, borrow, return and search books, with sorting and statistics exported to CSV. | — | C++ | 2024 | private | finished |
| [object-oriented-programming](https://github.com/PawelS12/object-oriented-programming) | University coursework | Programs From My University Course written in C++: lab exercises in object-oriented programming. | — | C++ | 2023–2024 | private | finished |
| [software-engineering](https://github.com/PawelS12/software-engineering) | University coursework | Programs From My University Course written in C++: design patterns, a radiator control program, sequence diagrams and Git exercises. | — | C++ | 2023–2024 | private | finished |
| [algorithms-and-data-structures](https://github.com/PawelS12/algorithms-and-data-structures) | University coursework | Programs From My University Course written in C++: linked lists, binary search trees and sorting algorithms. | — | C++ | 2023 | private | finished |
| [computer-science-fundamentals](https://github.com/PawelS12/computer-science-fundamentals) | University coursework | Programs From My University Course written in C++: number sequences, number systems, sorting, simple cryptography and file input. | — | C++ | 2023 | private | finished |
| [embedded-systems-fundamentals](https://github.com/PawelS12/embedded-systems-fundamentals) | University coursework | Programs From My University Course written for Arduino (C++): seven lab exercises. | — | C++ | 2023 | private | finished |

_Data from GitHub, 2026-12-22. Private repositories are listed too; their links work only for the owner._
<!-- catalog:end -->

## How it works

The table above is generated: [catalog.toml](catalog.toml) lists the repositories by hand (category, status, page), and [tools/catalog.py](tools/catalog.py) adds their description, visibility, language, latest release and dates from GitHub. **Years** runs from the year the repository was created to `now` for an active one, or to the year of its last commit for a finished one. Each project with a page in [projects/](projects/) has a hand-written About section below its generated summary. See [docs/architecture.md](docs/architecture.md).

```bash
python tools/catalog.py update   # fetch from GitHub with the logged-in gh, then render
python tools/catalog.py render   # render from catalog.toml and catalog.json only (offline)
python tools/catalog.py check    # fail if the rendered files are out of date (CI)
```

`update` uses the GitHub CLI (`gh auth login`), so it sees private repositories without a token in the repository. It warns about repositories on GitHub that `catalog.toml` does not list.

## Tests

```bash
python -m unittest discover -s tests
```
