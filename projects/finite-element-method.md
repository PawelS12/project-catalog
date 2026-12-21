<!-- catalog:start -->
# finite-element-method

| | |
|---|---|
| Repository | [PawelS12/finite-element-method](https://github.com/PawelS12/finite-element-method) (private) |
| Description | This project implements the Finite Element Method (FEM) for simulating steady-state heat transfer processes. The program is written in C++ and is designed to read input data from files (including node coordinates and technical simulation parameters). The program computes matrices and vectors required for FEM-based heat transfer analysis. |
| Category | Projects |
| Status | active |
| Language | C++ |
| Version | no release yet |

[Back to the catalog](../README.md)
<!-- catalog:end -->

## About

A C++ implementation of the finite element method for steady-state heat transfer. It reads the grid (nodes, elements, boundary conditions) and the simulation parameters from text files, builds the Jacobians and the conductivity (H), boundary (Hbc), capacity (C) and load (P) matrices with Gauss quadrature, solves the system with Gaussian elimination and writes the matrices and temperatures to text files. It started as a university project and will be developed further.
