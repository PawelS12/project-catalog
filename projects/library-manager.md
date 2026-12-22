<!-- catalog:start -->
# library-manager

| | |
|---|---|
| Repository | [PawelS12/library-manager](https://github.com/PawelS12/library-manager) (private) |
| Description | Library management in C++ with SQLite: add, borrow, return and search books, with sorting and statistics exported to CSV. |
| Category | Projects |
| Status | finished |
| Language | C++ |
| Years | 2024 |
| Version | no release yet |

[Back to the catalog](../README.md)
<!-- catalog:end -->

## About

A C++ application with an SQLite database for running a small library: adding, borrowing, returning and removing books, searching by title, author or genre, sorting, and statistics exported to CSV and TXT. The domain classes (books, borrowed books, genres) are separate from the database access and the menu, with a dedicated exception type for database errors.
