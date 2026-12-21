# Project catalog

[![version](https://img.shields.io/badge/version-0.1.0-blue)](CHANGELOG.md)

Catalog of my GitHub repositories, grouped by category, with their current versions.

<!-- catalog:start -->
## Tools

| Repository | Description | Version | Language | Visibility | Status |
|---|---|---|---|---|---|
| [dev-workflow](https://github.com/PawelS12/dev-workflow) · [details](projects/dev-workflow.md) | Shared release tooling for my projects: Git workflow conventions, changelog by pull request, SemVer tags and reusable GitHub Actions. | [1.0.0](https://github.com/PawelS12/dev-workflow/releases/tag/v1.0.0) | Python | public | active |

## Projects

| Repository | Description | Version | Language | Visibility | Status |
|---|---|---|---|---|---|
| [smart-home-simulator](https://github.com/PawelS12/smart-home-simulator) · [details](projects/smart-home-simulator.md) | This project implements a Smart Home Simulator, written in C++, that models the interaction between sensors and actuators in a home environment. The program simulates environmental parameters such as temperature, humidity, light, motion, doors, windows, and pollution levels. | — | C++ | private | active |
| [library-manager](https://github.com/PawelS12/library-manager) · [details](projects/library-manager.md) | The Library Management System is a C++ application integrated with SQLite, designed to help manage a library of books. The system allows users to add, borrow, and return books, as well as remove them when no longer needed. It provides features to manage library data with various sorting and counting features. | — | C++ | private | finished |
| [finite-element-method](https://github.com/PawelS12/finite-element-method) · [details](projects/finite-element-method.md) | This project implements the Finite Element Method (FEM) for simulating steady-state heat transfer processes. The program is written in C++ and is designed to read input data from files (including node coordinates and technical simulation parameters). The program computes matrices and vectors required for FEM-based heat transfer analysis. | — | C++ | private | active |

## Engineering & research

| Repository | Description | Version | Language | Visibility | Status |
|---|---|---|---|---|---|
| [cpp-parallel-computing](https://github.com/PawelS12/cpp-parallel-computing) · [details](projects/cpp-parallel-computing.md) | This repository presents practical examples of parallel and concurrent programming for my engineering thesis, using C++17 and C++20. It includes standard synchronization mechanisms, parallel execution models, and selected external libraries applied to classic concurrency problems and computational tasks. | — | C++ | private | finished |
| [diabetic-retinopathy-ai](https://github.com/PawelS12/diabetic-retinopathy-ai) · [details](projects/diabetic-retinopathy-ai.md) | Diabetic Retinopathy Classification using EfficientNet-B2 | — | Python | public | finished |

## University projects and coursework

| Repository | Description | Version | Language | Visibility | Status |
|---|---|---|---|---|---|
| [shelter-manager](https://github.com/PawelS12/shelter-manager) | The Shelter Manager is a Java application to manage animal shelters. It provides both a JavaFX GUI for users to interact with the system and a Spring Boot API to allow external access to the same shelter data. The system allows users to manage shelters, animals, and ratings either through the graphical interface or via a RESTful API. | — | Java | private | finished |
| [media-masters-website](https://github.com/PawelS12/media-masters-website) | This is the official website for Media Masters, a social media marketing agency. The project aims to create a dynamic, responsive platform that effectively showcases the agency's services, achievements, and expertise. The website is designed with future deployment in mind and will evolve to meet the growing needs of the agency. | — | TypeScript | private | finished |
| [computer-science-fundamentals](https://github.com/PawelS12/computer-science-fundamentals) | Programs From My University Course written in C++: number sequences, number systems, sorting, simple cryptography and file input. | — | C++ | private | finished |
| [object-oriented-programming](https://github.com/PawelS12/object-oriented-programming) | Programs From My University Course written in C++: lab exercises in object-oriented programming. | — | C++ | private | finished |
| [algorithms-and-data-structures](https://github.com/PawelS12/algorithms-and-data-structures) | Programs From My University Course written in C++: linked lists, binary search trees and sorting algorithms. | — | C++ | private | finished |
| [software-engineering](https://github.com/PawelS12/software-engineering) | Programs From My University Course written in C++: design patterns, a radiator control program, sequence diagrams and Git exercises. | — | C++ | private | finished |
| [embedded-systems-fundamentals](https://github.com/PawelS12/embedded-systems-fundamentals) | Programs From My University Course written for Arduino (C++): seven lab exercises. | — | C++ | private | finished |
| [parallel-programming](https://github.com/PawelS12/parallel-programming) | Programs From My University Course written in C (pthreads, OpenMP, MPI) and Java. | — | C | private | finished |
| [data-analysis-with-R](https://github.com/PawelS12/data-analysis-with-R) | Programs From My University Course written in R Markdown: R basics, data import, dplyr, ggplot2 and tidymodels regression projects. | — | R | private | finished |

_Data from GitHub, 2026-12-21. Private repositories are listed too; their links work only for the owner._
<!-- catalog:end -->

## How it works

The tables above are generated: [catalog.toml](catalog.toml) lists the repositories by hand (category, status, page), and [tools/catalog.py](tools/catalog.py) adds their description, visibility, language and latest release from GitHub. Each project with a page in [projects/](projects/) has a hand-written About section below its generated summary. See [docs/architecture.md](docs/architecture.md).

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
