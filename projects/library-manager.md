<!-- catalog:start -->
# library-manager

| | |
|---|---|
| Repository | [PawelS12/library-manager](https://github.com/PawelS12/library-manager) (private) |
| Description | The Library Management System is a C++ application integrated with SQLite, designed to help manage a library of books. The system allows users to add, borrow, and return books, as well as remove them when no longer needed. It provides features to manage library data with various sorting and counting features. |
| Category | Projects |
| Status | finished |
| Language | C++ |
| Version | no release yet |

[Back to the catalog](../README.md)
<!-- catalog:end -->

## About

A C++ application with an SQLite database for running a small library: adding, borrowing, returning and removing books, searching by title, author or genre, sorting, and statistics exported to CSV and TXT. The domain classes (books, borrowed books, genres) are separate from the database access and the menu, with a dedicated exception type for database errors.
