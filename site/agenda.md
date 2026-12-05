---
title: Agenda
outline: [2, 3]
---

# Agenda

**16 sessions of 4 academic hours**, 64 academic hours in total, on Mondays and
Wednesdays, 10:00 - 13:00 (two 10-minute breaks).

**Goal:** a smooth move to Python as the main tool for the same daily work with
data that you now do in SQL and SAS: reporting, modelling and ad-hoc analysis.

**How we work:** a lot of practice. Every topic is connected
to what you already know from SQL and SAS. All examples and tasks use made-up
data in the shape of the data you work with (a loan portfolio: clients, loans,
a rating scale) - never real data.

## Sessions

The dates are planned and may change.

|  | Date | Topic |
|---|---|---|
| 1 | Mon 26.10 | [Introduction, syntax, data types and variables](/lectures/01-intro-syntax-types) |
| 2 | Wed 28.10 | [Conditional statements and loops](/lectures/02-conditions-and-loops) |
| 3 | Mon 02.11 | [Lists (basics), tuples and sets](/lectures/03-lists-tuples-sets) |
| 4 | Wed 04.11 | [Functions](/lectures/04-functions) |
| 5 | Mon 09.11 | [Lists (advanced)](/lectures/05-lists-advanced) |
| 6 | Wed 11.11 | [Dictionaries](/lectures/06-dictionaries) |
| 7 | Mon 16.11 | [Text processing and regular expressions](/lectures/07-text-and-regex) |
| 8 | Wed 18.11 | [Text processing and regular expressions](/lectures/07-text-and-regex) (end) |
| 9 | Mon 07.12 | [NumPy and introduction to pandas](/lectures/13-numpy-pandas-intro) (start) |
| 10 | Wed 09.12 | [Introduction to pandas](/lectures/13-numpy-pandas-intro) (end); [pandas: selection and new columns](/lectures/14-pandas-select-aggregate-join) |
| 11 | Mon 14.12 | [pandas: aggregation, joins, missing values](/lectures/14-pandas-select-aggregate-join) |
| 12 | Wed 16.12 | [pandas: reports](/lectures/15-pandas-reports) |
| 13 | Mon 11.01 | [Error handling and file handling](/lectures/08-errors-and-files) |
| 14 | Wed 13.01 | [Modules, packages, Git and GitHub](/lectures/09-modules-and-git) |
| 15 | Mon 18.01 | [OOP: first steps, classes and objects](/lectures/10-oop-classes); [OOP in practice: nomenclatures](/lectures/11-oop-nomenclatures) |
| 16 | Wed 20.01 | [Working with databases](/lectures/12-databases); [Final project](/project) |

From session 9 on, pandas comes first, as the group asked. The lectures keep their
numbers, so the lecture number is not the session number.

## Session details

### 1. Introduction, syntax, data types and variables

- Python next to SQL and SAS: what each one is used for.
- Working with VS Code and Jupyter notebooks.
- `int`, `float`, `str`, `bool`, `None`; converting between types; operators.
- f-strings; `Decimal` for money values.

### 2. Conditional statements and loops

- `if` / `elif` / `else`, logical operators, `match`.
- `for`, `range`, `while`, `break` / `continue`.
- The Python version of `CASE WHEN` and of the loops in a DATA step.
- Tasks: sorting clients into risk classes.

### 3. Lists (basics), tuples and sets

- Creating lists, indexing, slicing, the methods of `list`.
- Tuples as records that cannot change.
- Sets for unique values, and set operations like `UNION` / `INTERSECT` / `EXCEPT`.

### 4. Functions

- `def`, parameters and default values, `*args` / `**kwargs`, `return`.
- Scope of variables, docstrings, type hints, `lambda`.
- Functions instead of SAS macros.

### 5. Lists (advanced)

- List comprehensions; `sorted` with `key`; `min` / `max`.
- `zip`, `enumerate`, `map`, `filter`.
- Nested lists: a table as a list of rows; copies and references.

### 6. Dictionaries

- Working with `dict`, looping over it, nested dictionaries, dict comprehensions.
- Lookup tables and nomenclatures.

### 7. Text processing and regular expressions

- The methods of `str`: `split` / `join`, `strip`, `replace`, formatting.
- Cleaning text data: names, codes, identifiers.
- Dates from text with `datetime`.
- The `re` module: patterns, groups, `search` / `findall` / `sub`.
- Validating IBANs, company ids (EIK), e-mails and dates; extracting values from
  free text.
- The Python version of `PRXMATCH` (SAS) and `LIKE` / `REGEXP` (SQL).

### 8. Text processing and regular expressions (end)

- The rest of session 7: the `re` module, patterns and groups, cleaning text data.

### 9. NumPy and introduction to pandas

- Why NumPy and pandas; `ndarray`, vector operations, broadcasting, aggregates, `np.where`.
- `Series` and `DataFrame`; reading CSV and Excel files.

### 10. Introduction to pandas; selection and new columns

- `head`, `info`, `describe`, the types of the columns.
- `loc` / `iloc`, boolean masks, `query`, new columns; sorting and the top N.

### 11. pandas: aggregation, joins, missing values

- `groupby` / `agg` (like `GROUP BY` and `PROC MEANS`).
- `merge` / `concat` (like `JOIN` and `MERGE` in a DATA step); missing values.

### 12. pandas: reports

- `pivot_table`, `melt`, dates and time series, export to Excel with several
  sheets.
- Monthly history (like `LAG` in SAS), a rating migration matrix, charts.

### 13. Error handling and file handling

- `try` / `except` / `else` / `finally`, kinds of exceptions, `raise`.
- `pathlib`, `with open`; text, CSV and JSON files, encodings.

### 14. Modules, packages, Git and GitHub

- `import`, your own modules, the standard library (`datetime`, `collections`,
  `statistics`, `os`).
- `pip` and virtual environments; the structure of a project.
- Git: `commit`, `branch`, `merge`, `.gitignore`. GitHub: `clone`, `push`, `pull`,
  pull requests.

### 15. OOP: classes and objects; nomenclatures

- Class and object, `__init__`, attributes, methods, `self`.
- `__str__` / `__repr__`; dataclasses.
- A nomenclature as a class: data, metadata, validation rules and processing
  methods, applied the same way to different datasets.
- For reading at home: `property`, `classmethod` and `staticmethod`, inheritance
  and composition.

### 16. Working with databases; final project

- DB-API and `sqlite3`: connection, cursor, parameterised queries, transactions.
- Drivers for Oracle / MS SQL / PostgreSQL (overview).
- SQLAlchemy engine; the result of a query straight into a DataFrame.
- [Final project](/project): load data from a file and a database, nomenclatures
  as classes, cleaning, aggregation and a finished report.
