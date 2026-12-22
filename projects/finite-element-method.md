<!-- catalog:start -->
# finite-element-method

| | |
|---|---|
| Repository | [PawelS12/finite-element-method](https://github.com/PawelS12/finite-element-method) (private) |
| Description | Finite element method in C++ for steady-state heat transfer: reads the grid and parameters from files, builds the FEM matrices and solves for temperatures. |
| Category | Engineering & research |
| Status | active |
| Language | C++ |
| Years | 2024–now |
| Version | no release yet |

[Back to the catalog](../README.md)
<!-- catalog:end -->

## About

A C++ implementation of the finite element method for steady-state heat transfer. It reads the grid (nodes, elements, boundary conditions) and the simulation parameters from text files, builds the Jacobians and the conductivity (H), boundary (Hbc), capacity (C) and load (P) matrices with Gauss quadrature, solves the system with Gaussian elimination and writes the matrices and temperatures to text files. It started as a university project and will be developed further.
