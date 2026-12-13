---
title: 10. Reading and exploring data
---

# 10. Reading and exploring data

<div class="lecture-meta">
  <span>Session 10</span><span>practice: <code>10-reading-and-exploring-data/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- read CSV and Excel files with the options real files need: separators, decimal
  commas, encodings, dates, missing values;
- look at a new dataset the way `PROC CONTENTS`, `PROC MEANS` and `PROC FREQ` do;
- understand and fix the types of the columns;
- select columns and rows with a mask - SAS `KEEP=` / `DROP=` and the SQL `WHERE`.

From SAS to pandas - the first look at a dataset, two ways:

```sas
proc import datafile="loans.csv" out=loans dbms=csv replace; run;
proc contents data=loans; run;
proc means data=loans n mean min max; var outstanding interest_rate; run;
proc freq data=loans; tables product; run;
```

`PROC CONTENTS` - the columns and their types:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
# PROC CONTENTS: the columns and their types
loans.dtypes
```

`PROC MEANS` - the statistics of two number columns:

```python run
loans = pd.read_csv("data/loans.csv")
# PROC MEANS
loans[["outstanding", "interest_rate"]].describe().round(2)
```

`PROC FREQ` - how many loans of each product:

```python run
loans = pd.read_csv("data/loans.csv")
# PROC FREQ
loans["product"].value_counts()
```

[Lecture 9](./09-numpy-pandas-intro.md) showed NumPy, the `Series` and the
`DataFrame`. Today we read real files with them. As in lecture 9, each example is a
cell of a notebook ([section 1.4 of lecture 9](./09-numpy-pandas-intro.md#work-with-pandas-in-a-jupyter-notebook)):
it shows the value of its last line.

## 1. Reading CSV files

### 1.1. What `read_csv` assumes, and its options {#the-defaults}

[`pd.read_csv(path)`](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html) guesses a lot: the header in the first line, the separator `,`,
the decimal point `.`, numbers as numbers, everything else as text. For `loans.csv`
that is right. For files from other systems, the options tell pandas how to read:

| Option | Means | SAS / informat |
|---|---|---|
| `sep=";"` | the separator | `DLM=';'` |
| `decimal=","` | the decimal comma | `COMMAX.` |
| `thousands=" "` | the thousands separator | `COMMA.` |
| `encoding="cp1251"` | the encoding | `ENCODING=` |
| `dtype={"client_id": str}` | the type of a column | `$` / an informat |
| `parse_dates=[...]`, `dayfirst=True` | dates | `DDMMYY10.` |
| `na_values=["."]` | texts that mean "missing" | `.` is missing in SAS |
| `usecols=[...]`, `nrows=100` | some columns, the first rows | `KEEP=`, `OBS=` |
| `skiprows`, `header` | lines to skip; where the header is | `FIRSTOBS=` |

### 1.2. A messy file: `loans_export.csv` {#a-real-file-loans-export-csv}

Files from other systems are rarely as clean as `loans.csv`. `loans_export.csv` holds
the same loans, as an export of a local system ([the sample data page](../sample-data.md#loans-export-csv)):
`;` between the values, a decimal comma, `dd.mm.yyyy` dates, column names with spaces,
and a SAS-style `.` for missing values. Read it with the defaults first, and see what
goes wrong. How many rows and columns:

```python run
raw = pd.read_csv("data/loans_export.csv")
raw.shape
```

And the first rows:

```python run
raw = pd.read_csv("data/loans_export.csv")
raw.head(2)
```

**What went wrong.** The table has only one column, with everything in it: pandas split
the lines at `,`, but this file uses `;`. The same file with the right options (from
the table in section 1.1) - first the types of the columns:

```python run
loans = pd.read_csv(
    "data/loans_export.csv",
    sep=";", decimal=",",
    na_values=["."],
    parse_dates=["Start date", "Maturity date"], dayfirst=True,
)
loans.dtypes
```

Then the first rows:

```python run
loans = pd.read_csv(
    "data/loans_export.csv",
    sep=";", decimal=",",
    na_values=["."],
    parse_dates=["Start date", "Maturity date"], dayfirst=True,
)
loans.head(3)
```

Now `Outstanding` is a number (the `.` became `NaN`), and the dates are dates.
A CSV file is only text, so `read_csv` needs `parse_dates` to read dates. An Excel
file keeps the type of each cell: [`read_excel`](#read-excel) reads the dates as
`datetime64` without `parse_dates`.

### 1.3. Clean column names {#clean-column-names}

Names with spaces and capitals are awkward in code. Rename them to `snake_case` once,
right after reading:

```python run
loans = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", na_values=["."])
loans.columns = (loans.columns.str.strip().str.lower()
                 .str.replace("%", "pct").str.replace(" ", "_"))
loans.columns.tolist()
```

One name is still not what we want: rename it by hand.

```python run
loans = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", na_values=["."])
loans.columns = (loans.columns.str.strip().str.lower()
                 .str.replace("%", "pct").str.replace(" ", "_"))
loans = loans.rename(columns={"interest_rate_pct": "interest_rate"})
loans.columns.tolist()[-3:]
```

`loans.columns.str` gives the string methods of [lecture 7](./07-text-processing.md) for all names at once.

**Thousands and a title.** Some reports have a thousands separator in the numbers and
a title above the table. `thousands=" "` removes the spaces in `1 044 231,30`;
`skiprows=2` skips the first 2 lines. To keep the example short, the "file" is a string
in the code: [`io.StringIO`](https://docs.python.org/3/library/io.html#io.StringIO)
(from the standard module `io`) makes a string behave like a file, so `read_csv` can
read it. The next examples use it too:

```python run
import io

text = """Portfolio report 30.09.2026
generated by the core system
loan_id;outstanding
L000001;1 044 231,30
L000002;651 927,30
"""
df = pd.read_csv(io.StringIO(text), sep=";", decimal=",", thousands=" ", skiprows=2)
df
```

The amounts are numbers now, so they add up:

```python run
import io

text = """Portfolio report 30.09.2026
generated by the core system
loan_id;outstanding
L000001;1 044 231,30
L000002;651 927,30
"""
df = pd.read_csv(io.StringIO(text), sep=";", decimal=",", thousands=" ", skiprows=2)
df["outstanding"].sum()                  # numbers: they add up
```

**Many kinds of missing.** Several texts can mean "missing" - list them all in
`na_values`:

```python run
import io

text = """loan_id,rating
L1,5
L2,.
L3,n/a
L4,
L5,NR
"""
df = pd.read_csv(io.StringIO(text), na_values=[".", "n/a", "NR"])
df
```

[`isna()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html)`.sum()` counts the missing values (more in section 3.3):

```python run
import io

text = """loan_id,rating
L1,5
L2,.
L3,n/a
L4,
L5,NR
"""
df = pd.read_csv(io.StringIO(text), na_values=[".", "n/a", "NR"])
df["rating"].isna().sum()                 # how many are missing
```

To keep codes like `NR` (not rated) as text, and not as missing: [section 4.4](#codes-like-na-and-nr).

### 1.4. Ids are text {#ids-are-text}

An id that looks like a number - an EIK, an account, a branch code `0042` - must stay
**text**: as a number, its leading zeros are lost and nobody should calculate with it.
With the defaults, pandas reads such ids as numbers:

```python run
import io

text = """branch,eik,limit
0042,131234567,1000
0107,000123456,2500
"""
pd.read_csv(io.StringIO(text))       # 42, 123456: zeros lost
```

`dtype` fixes the type when reading:

```python run
import io

text = """branch,eik,limit
0042,131234567,1000
0107,000123456,2500
"""
pd.read_csv(io.StringIO(text), dtype={"branch": str, "eik": str})
```

### 1.5. Only some columns and rows {#some-columns-some-rows}

`usecols` reads only the listed columns, `nrows` only the first rows - useful for a
first look at a big file (SAS `KEEP=` and `OBS=`):

```python run
pd.read_csv("data/loans.csv", usecols=["loan_id", "product", "outstanding"], nrows=5)
```

### 1.6. Cyrillic text: the file's encoding {#cyrillic-text-the-files-encoding}

`read_csv` expects UTF-8. A file from an old Windows system with Cyrillic text is often
in `cp1251`: give its `encoding`, or the letters come out wrong:

```python run
pd.read_csv("data/regions_bg.csv", encoding="cp1251")     # cp1251
```

## 2. Reading Excel (and SAS) files

### 2.1. `read_excel` {#read-excel}

[`pd.read_excel`](https://pandas.pydata.org/docs/reference/api/pandas.read_excel.html) reads a sheet of an `.xlsx` file (with openpyxl underneath).
Here we read the sheet `2026-09` of `fx_rates.xlsx` and look at the types of its columns:

```python run
september = pd.read_excel("data/fx_rates.xlsx", sheet_name="2026-09")
september.dtypes
```

And here are its first rows:

```python run
september = pd.read_excel("data/fx_rates.xlsx", sheet_name="2026-09")
september.head(3)
```

**All sheets.** With `sheet_name=None`, `read_excel` reads all sheets of the file at
once. The result is not one DataFrame, but a dictionary
([lecture 6](./06-dictionaries.md)): its keys are the names of the sheets, and the
value of each key is the DataFrame of that sheet. Printing the whole dictionary would
show all the tables, so here we show only its keys:

```python run
sheets = pd.read_excel("data/fx_rates.xlsx", sheet_name=None)
sheets.keys()
```

To get one sheet, use its name as the key. This is the same table as `september` above:

```python run
sheets = pd.read_excel("data/fx_rates.xlsx", sheet_name=None)
sheets["2026-09"].head(3)
```

A loop goes through the sheets. Inside a loop, `print` is needed to see each value
([lecture 9, section 1.4](./09-numpy-pandas-intro.md#work-with-pandas-in-a-jupyter-notebook)):

```python run
sheets = pd.read_excel("data/fx_rates.xlsx", sheet_name=None)
for name, df in sheets.items():
    print(name, len(df), "days, USD from", df["USD"].min(), "to", df["USD"].max())
```

**All sheets in one table.** To put the sheets under each other in one table, [`pd.concat`](https://pandas.pydata.org/docs/reference/api/pandas.concat.html) (lecture 14 explains it).
The new table has the rows of all sheets:

```python run
sheets = pd.read_excel("data/fx_rates.xlsx", sheet_name=None)
rates = pd.concat(sheets.values(), ignore_index=True)
rates.shape
```

Other useful options: `skiprows` (a title above the table), `usecols="A:C"`,
`dtype`, `na_values` - the same as for CSV.

::: tip Try it
Read all sheets of `fx_rates.xlsx`, and show the mean `GBP` rate of each month.
:::

### 2.2. SAS datasets {#sas-datasets}

pandas reads `.sas7bdat` and `.xpt` files directly - useful while SAS and Python live
side by side:

```python
loans = pd.read_sas("loans.sas7bdat", encoding="latin-1")        # or "utf-8", "cp1251"
loans = pd.read_sas("big.sas7bdat", chunksize=100_000)            # an iterator of pieces
```

SAS dates arrive as dates (pandas converts them), SAS missing values as `NaN`. To get
the **labels** and **formats** of the variables as well, the package `pyreadstat`
(`pip install pyreadstat`) reads them: `df, meta = pyreadstat.read_sas7bdat(path)`,
then `meta.column_labels`.

## 3. A first look at the data

When you get a new dataset - an export from another system, a file from a colleague,
a new month of the portfolio - do not start the analysis right away. First take a
short look at the data and check that it is what you expect. The questions are the
same every time: How many rows and columns are there? Which columns are there, and
what is the type of each one? What do a few rows look like? What are the smallest,
the largest and the average values of the numbers? Which values does each category
column have, and how often? Are any values missing? Are any rows repeated?

These checks take a few minutes, and they catch most problems early: a column of
numbers that was read as text, a filter that was forgotten in the export, a month in
which half of the loans are missing. If you skip them, you find the same problems
later, as a wrong number in a report.

In SAS you answer these questions with a few procedures: `PROC CONTENTS`,
`PROC PRINT`, `PROC MEANS` and `PROC FREQ`. In pandas, each question is answered by
one method (or attribute) of the DataFrame. The table below shows, for each question,
the SAS procedure you know and the pandas method that does the same job. The
subsections after it run each method on the loan portfolio.

| Question | SAS | pandas |
|---|---|---|
| how big? | `PROC CONTENTS` | [`df.shape`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.shape.html), [`len(df)`](https://docs.python.org/3/builtins/functions.html#len) |
| which columns, which types? | `PROC CONTENTS` | [`df.dtypes`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.dtypes.html), [`df.info()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.info.html) |
| what do rows look like? | `PROC PRINT (OBS=10)` | [`df.head(10)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html), [`df.sample(5)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sample.html) |
| numbers: n, mean, min, max? | `PROC MEANS` | [`df.describe()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.describe.html) |
| categories: how many of each? | `PROC FREQ` | [`df["col"].value_counts()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html) |
| missing values? | `PROC MEANS NMISS` | [`df.isna().sum()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html) |
| duplicates? | `PROC SORT NODUPKEY` + the log | [`df.duplicated().sum()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html) |

### 3.1. `info()` and `describe()` {#info-proc-contents}

Two methods give you the big picture of a whole DataFrame: `info()` shows its
structure (the columns and their types), and `describe()` gives the basic statistics
of its values.

**`info()`: the columns and their types.** [`info()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.info.html)
prints a short report about the DataFrame. The first line gives the number of rows
(`RangeIndex: 400 entries`). Then, for every column, it shows its name, how many of
its values are not missing (`Non-Null Count`) and its type (`Dtype`). The last lines
count the columns of each type and show how much memory the table takes.

```python run
loans = pd.read_csv("data/loans.csv")
loans.info()
```

Compare the `Non-Null Count` of each column with the number of rows. If a column has
fewer non-null values than there are rows, some of its values are missing. Here all
columns have 400 values, so nothing is missing. `info()` prints its report itself, so
you do not need `print()` around it.

**`describe()`: statistics of the number columns.** [`describe()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.describe.html)
computes summary statistics for every number column and returns them as a new
DataFrame: one column for each number column of `loans`, one row for each statistic.
The text columns are left out. `.round(2)` only rounds the result to 2 decimals, so
that it is easier to read:

```python run
loans = pd.read_csv("data/loans.csv")
loans.describe().round(2)
```

The rows of the result are:

- `count` - how many values are not missing;
- `mean` - the average;
- `std` - the standard deviation: how far the values are spread around the mean;
- `min` and `max` - the smallest and the largest value;
- `25%`, `50%` and `75%` - the percentiles: a quarter of the values are below the
  `25%` value, half of them below the `50%` value (the median), and three quarters
  below the `75%` value.

A quick check: when the mean is much larger than the median, a few very large values
pull the mean up. This is typical for loan amounts.

**Text columns.** By default `describe()` looks only at the number columns. The
parameter `include` chooses which columns to describe; `include="all"` takes all of
them, numbers and text:

```python run
clients = pd.read_csv("data/clients.csv")
clients.describe(include="all")
```

A text column has no mean and no minimum, so it gets other statistics: `count` (the
values that are not missing), `unique` (how many distinct values it has), `top` (the
most frequent value) and `freq` (how many times `top` appears). Where a statistic does
not apply to a column, the cell shows `NaN`. To describe only the text columns, write
`include="object"` in pandas 2.2 and `include="str"` in pandas 3; `include="all"` works
the same in both versions.


### 3.2. `value_counts()`: how many of each value {#value-counts-proc-freq}

In [lecture 9, section 3.3](./09-numpy-pandas-intro.md#counting-value-counts), [`value_counts()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html)
counted the values of a small Series. It works the same way on a column of a file: for
each distinct value it gives the number of rows that have it, the most frequent value
first.

```python run
loans = pd.read_csv("data/loans.csv")
loans["product"].value_counts()
```

**Shares instead of counts.** With `normalize=True` ([lecture 9, section 3.3](./09-numpy-pandas-intro.md#counting-value-counts)) you get the share of
each value instead of its count; the shares add up to 1. `value_counts()` sorts the
result by the count. To see the values of the column `stage` in their natural order
1, 2, 3, add
[`sort_index()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.sort_index.html):
it sorts the result by its index, here the values of `stage`.

```python run
loans = pd.read_csv("data/loans.csv")
loans["stage"].value_counts(normalize=True).sort_index().round(3)
```

**Missing values.** By default `value_counts()` leaves out the missing values, so the
counts can add up to less than the number of rows. With `dropna=False` the missing
values are counted too, in a row of their own (`NaN`). In the export of section 1,
some values of the column `Product` are missing:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", na_values=["."])
export["Product"].value_counts(dropna=False)      # also count the missing ones
```

**Counts by range.** For a column with many different numbers, like an interest rate,
counting each value tells you little. The parameter `bins` gives the limits of ranges
instead: [`value_counts(bins=[0, 4, 8, 12, 16])`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html)
puts each number into one of the ranges 0 - 4, 4 - 8, 8 - 12 and 12 - 16 and counts
the rows in each one - a first histogram, as a table. In the result, `(4.0, 8.0]`
means "above 4, up to and including 8": a round bracket leaves the limit out, a square
bracket includes it. The first range starts a little below 0 (`-0.001`), so that a
rate of exactly 0 is counted too.

```python run
loans = pd.read_csv("data/loans.csv")
loans["interest_rate"].value_counts(bins=[0, 4, 8, 12, 16]).sort_index()
```

### 3.3. Distinct values, missing values, duplicates, dates {#distinct-values-missing-values-duplicates}

Before you trust a new file, check four more things: how many distinct values each
column has, where values are missing, whether rows repeat, and which period the dates
cover. The examples use the export file of section 1 (`loans_export.csv`), which has
all these problems.

**Distinct values.** [`nunique()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nunique.html)
counts the distinct values of each column (the missing values are not counted). A
column with as many distinct values as there are rows, like an id, has no repeated
values; a column with only a few, like `Stage`, holds categories.

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", na_values=["."])
export.nunique()                                # distinct values per column
```

Notice that `Loan ID` has fewer distinct values than the file has rows: some ids
appear more than once. We come back to them below.

**Missing values.** [`isna()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html)
checks every cell of the table. It returns a DataFrame of the same size, with `True`
where the value is missing and `False` everywhere else. [`.sum()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sum.html)
then adds up each column. `True` counts as 1 and `False` as 0, so the result is the
number of missing values in each column - the same idea as the sum of a mask in
[lecture 9, section 2.6](./09-numpy-pandas-intro.md#comparisons-and-masks-the-where), for a whole table:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", na_values=["."])
export.isna().sum()                             # missing values per column
```

**Repeated rows.** [`duplicated()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html)
goes through the rows from top to bottom and marks with `True` each row that is an
exact copy of a row above it: all its values are the same. The first row of a group
of copies gets `False`; only the repeats get `True`. `.sum()` counts them:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", na_values=["."])
export.duplicated().sum()                       # rows that are exact copies of an earlier row
```

On a single column, `duplicated()` compares only the values of that column: it marks
each value that already appeared higher up. On the loan ids, it counts the ids that
appear more than once, even when the rows differ in the other columns:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", na_values=["."])
export["Loan ID"].duplicated().sum()            # loan ids that appear more than once
```

**Remove the copies.** [`drop_duplicates()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop_duplicates.html)
returns a new DataFrame without the exact copies. Of each group of identical rows it
keeps the first one, and the rows stay in their order. The original DataFrame does
not change. The number of rows before and after:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", na_values=["."])
unique_rows = export.drop_duplicates()
len(export), len(unique_rows)                  # the rows before and after
```

**The range of the dates.** The first and the last date show which period the file
covers - is it the month you expected? The parameter `parse_dates` of `read_csv`
(section 1.1) reads the columns as dates, so [`min()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.min.html)
and [`max()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.max.html)
give the earliest and the latest date:

```python run
loans = pd.read_csv("data/loans.csv", parse_dates=["start_date", "maturity_date"])
loans["start_date"].min(), loans["start_date"].max()       # the first and the last date
```

For a column of dates, [`.dt`](https://pandas.pydata.org/docs/reference/api/pandas.Series.dt.html)
gives the parts of each date, for the whole column at once: `.dt.year` is the year,
`.dt.month` the month, `.dt.day` the day (lecture 12
uses it a lot). Below, `.dt.year` takes the year of each date in `maturity_date`,
`value_counts()` counts how many loans mature in each year, and `head()` shows only
the first five years:

```python run
loans = pd.read_csv("data/loans.csv", parse_dates=["start_date", "maturity_date"])
loans["maturity_date"].dt.year.value_counts().sort_index().head()
```

### 3.4. A function that profiles every column {#a-profile-function}

You ask the same questions about every new file, so it pays to write them once, as a
function ([session 4](./04-functions.md)), and call it on each new file. The function
`profile` below returns a new DataFrame with one row for each column of `df`, and
four facts about that column:

- `type` - the type of the column, from `df.dtypes`.
  [`astype(str)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.astype.html)
  turns each type into its name as text (section 4.2 shows more of `astype`);
- `missing` - the number of missing values, from `df.isna().sum()`;
- `distinct` - the number of distinct values, from `df.nunique()`;
- `example` - the value in the first row.
  [`df.iloc[0]`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iloc.html)
  takes a row by its position, and positions start at 0, as in
  [lecture 3](./03-lists-tuples-sets.md#slices-of-strings-sas-sql-substr).

Each of the four is a Series whose index holds the column names of `df`. When you
build a DataFrame from a dictionary of such Series, pandas lines them up by their
index (the alignment of [lecture 9, section 3.2](./09-numpy-pandas-intro.md#a-trap-operations-match-the-labels)), so each row of the result describes one column:

```python run
def profile(df):
    """One row per column: type, missing, distinct, an example."""
    return pd.DataFrame({
        "type": df.dtypes.astype(str),
        "missing": df.isna().sum(),
        "distinct": df.nunique(),
        "example": df.iloc[0],
    })

loans = pd.read_csv("data/loans.csv")
profile(loans)
```

::: tip Try it
Profile `client_register.csv` with the function. Which columns have missing values,
and how many distinct cities does it see (compare with [lecture 7](./07-text-processing.md#cities-a-mapping-of-variants))?
:::

## 4. The types of the columns

### 4.1. The types you will meet {#the-types-you-will-meet}

| pandas type | Holds | SAS |
|---|---|---|
| `int64` | whole numbers, no missing values | numeric |
| `float64` | numbers with decimals; `NaN` for missing | numeric |
| `str` (pandas 3) / `object` (pandas 2.2) | text | character |
| `bool` | `True` / `False` | numeric 0 / 1 |
| `datetime64` | dates and times | numeric with a date format |
| `category` | a few repeated values (codes) | a character variable with a format |
| `Int64` (capital I) | whole numbers **with** missing values | - |

[`select_dtypes`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.select_dtypes.html)
keeps only the columns of some types. `"number"` means all the number types (`int`
and `float`) - like the `_NUMERIC_` list of variables in SAS:

```python run
loans = pd.read_csv("data/loans.csv")
loans.select_dtypes("number").dtypes
```

### 4.2. Change a type: `astype` {#change-a-type-astype}

[`astype`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.astype.html)
converts a column to another type and returns a new column - assign it back to keep
it (in SAS, `PUT` / `INPUT` into a new variable). Below, the column `stage` becomes
text (a code, not a number to add), and `product` becomes a `category`:

```python run
loans = pd.read_csv("data/loans.csv")
loans["stage"] = loans["stage"].astype(str)              # a code, not a number to add
loans["product"] = loans["product"].astype("category")   # few distinct values
loans[["stage", "product"]].dtypes
```

A `category` column stores each distinct text once, and a small code for each row.
`cat.categories` shows the distinct texts:

```python run
loans = pd.read_csv("data/loans.csv")
loans["stage"] = loans["stage"].astype(str)              # a code, not a number to add
loans["product"] = loans["product"].astype("category")   # few distinct values
loans["product"].cat.categories.tolist()     # the distinct texts, stored once
```

### 4.3. Text to numbers: `to_numeric` {#text-to-numbers-to-numeric}

[`astype(float)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.astype.html) stops at the first bad value. [`pd.to_numeric(..., errors="coerce")`](https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html)
turns bad values into `NaN`, so you can count them. Look closely at `"12O.50"` below: it has
the letter `O` in place of the digit `0` - a typing error that is easy to miss, and
pandas cannot read it as a number:

```python run
raw = pd.Series(["125.50", "12O.50", "", "n/a", "7"])
numbers = pd.to_numeric(raw, errors="coerce")
numbers
```

How many values could not be read:

```python run
raw = pd.Series(["125.50", "12O.50", "", "n/a", "7"])
numbers = pd.to_numeric(raw, errors="coerce")
numbers.isna().sum()                    # how many could not be read
```

And which texts they were - the mask `numbers.isna()` chooses them from `raw`:

```python run
raw = pd.Series(["125.50", "12O.50", "", "n/a", "7"])
numbers = pd.to_numeric(raw, errors="coerce")
raw[numbers.isna()].tolist()           # the texts that could not be read
```

Dates from text, in any format, with [`pd.to_datetime`](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html): lecture 12,
together with everything else about dates.

### 4.4. Which texts are not numbers: codes like `NA` and `NR` {#codes-like-na-and-nr}

In section 4.3, every text that is not a number became `NaN`. But in a rating
column, "no number" can mean two different things:

- **a missing value**: an empty cell, or `.` from SAS;
- **a code with a meaning**: `NR` (not rated), `NA` (not applicable).

The codes must not be lost: a loan that is not rated is not the same as a loan
whose rating is missing. Here is a small file with both kinds:

```text
loan_id,rating
L1,5
L2,.
L3,NA
L4,
L5,NR
L6,7
L7,NR
```

First the idea, step by step, as tables; the code that does it comes after.

**Reading.** If we read this file with `pd.read_csv(..., na_values=["."])`, `NR`
stays text, but `NA` becomes `NaN`, like `.` and the empty cell: by default
`read_csv` treats `NA`, `N/A`, `NULL`, `nan` and an empty cell as missing.

| loan_id | in the file | `rating` after `read_csv` |
|---|---|---|
| L1 | `5` | `5` |
| L2 | `.` | `NaN` |
| L3 | `NA` | `NaN` |
| L4 | (empty) | `NaN` |
| L5 | `NR` | `NR` |
| L6 | `7` | `7` |
| L7 | `NR` | `NR` |

**Step 1.** `pd.to_numeric(s, errors="coerce")` turns every value that is not a
number into `NaN`. So `NaN` now means two things: "was missing" or "was a code".

**Step 2.** Two masks tell them apart: `not_numbers` - no number came out;
`missing` - the value was missing already in the file.

**Step 3.** The codes are the rows that are **not numbers** and **not missing**:
`codes = not_numbers & ~missing`.

| `rating` | step 1: number | step 2: `not_numbers` | step 2: `missing` | step 3: `codes` |
|---|---|---|---|---|
| `5` | `5.0` | False | False | False |
| `NaN` | `NaN` | True | True | False |
| `NaN` | `NaN` | True | True | False |
| `NaN` | `NaN` | True | True | False |
| `NR` | `NaN` | True | False | **True** |
| `7` | `7.0` | False | False | False |
| `NR` | `NaN` | True | False | **True** |

**Step 4.** `s[codes].value_counts()`: which codes, and how many of each - here
`NR` twice. `NA` is not there: it was lost when the file was read.

The code of steps 1 - 4:

```python run
import io

text = """loan_id,rating
L1,5
L2,.
L3,NA
L4,
L5,NR
L6,7
L7,NR
"""
df = pd.read_csv(io.StringIO(text), na_values=["."])
s = df["rating"]

numbers = pd.to_numeric(s, errors="coerce")   # step 1: not a number -> NaN
not_numbers = numbers.isna()                  # step 2: True = no number came out
missing = s.isna()                            # step 2: True = missing in the file
codes = not_numbers & ~missing                # step 3: not a number, not missing

print(pd.DataFrame({"rating": s, "not_numbers": not_numbers,
                    "missing": missing, "codes": codes}))
s[codes].value_counts()                       # step 4: which codes, how many
```

`~missing` is the same as `s.notna()`; `df.loc[codes]` gives the whole rows with a code.

**Step 5. Keep `NA` as a code.** Turn off the default list with
`keep_default_na=False`: then only the values in `na_values` are missing. Put the
empty text `""` in the list too - without it an empty cell stays an empty text and
counts as a code:

| in the file | default | `keep_default_na=False`, `na_values=["."]` | `keep_default_na=False`, `na_values=[".", ""]` |
|---|---|---|---|
| `.` | `NaN` | `NaN` | `NaN` |
| `NA` | `NaN` | `NA` | `NA` |
| (empty) | `NaN` | `""` - counts as a code | `NaN` |
| `NR` | `NR` | `NR` | `NR` |

For one column only: `na_values={"rating": [".", ""]}`.

**Step 6.** Calculate with a new numeric column. The old column keeps the codes, so
each code can be handled in its own way (for example `df.loc[df["rating"] == "NR", ...]`).

The code of steps 5 - 6:

```python run
import io

text = """loan_id,rating
L1,5
L2,.
L3,NA
L4,
L5,NR
L6,7
L7,NR
"""
# step 5: only "." and the empty cell are missing; NA and NR stay text
df = pd.read_csv(io.StringIO(text), keep_default_na=False, na_values=[".", ""])
s = df["rating"]

codes = pd.to_numeric(s, errors="coerce").isna() & s.notna()   # steps 1 - 3 in one line
print(s[codes].value_counts())                # now NA is here too

df["rating_num"] = pd.to_numeric(s, errors="coerce")   # step 6: the numbers, to calculate
df
```

### 4.5. Whole numbers with missing values: `Int64` {#whole-numbers-with-missing-values-int64}

A `float` can be `NaN`, an `int64` cannot - so a column of whole numbers with one
missing value becomes `float64`:

```python run
stage = pd.Series([1, 2, None, 3])
stage                                          # float64: 1.0, 2.0, NaN, 3.0
```

::: details Advanced: the nullable type `Int64`
The **nullable** type `Int64` keeps it whole; the missing value is shown as `<NA>`:

```python run
stage = pd.Series([1, 2, None, 3])
stage.astype("Int64")                          # 1, 2, <NA>, 3
```
:::

### 4.6. Save memory with the right types {#memory}

`category` and the right types save memory - it matters with millions of rows.
`memory_usage(deep=True)` gives the bytes of each column (`deep=True` also counts
the text itself); `.sum()` adds them up. Below, the same file before and after the
two conversions:

```python run
history = pd.read_csv("data/ratings_history.csv")
before = history.memory_usage(deep=True).sum()
history["client_id"] = history["client_id"].astype("category")
history["month_end"] = pd.to_datetime(history["month_end"])
after = history.memory_usage(deep=True).sum()
round(before / 1024), round(after / 1024)          # KB: before, after
```

## 5. Selecting rows and columns

### 5.1. Columns: `KEEP` and `DROP` {#columns-keep-and-drop}

You know `df["col"]` (a Series) and `df[["a", "b"]]` (a DataFrame) from [lecture 9](./09-numpy-pandas-intro.md#columns).
A list of columns keeps only these columns - SAS `KEEP=`:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans[["loan_id", "product", "outstanding"]].head(3)      # KEEP=
```

[`drop`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop.html) removes columns - SAS `DROP=`. Here the names of the columns that are left:

```python run
loans = pd.read_csv("data/loans.csv")
loans.drop(columns=["amount", "maturity_date"]).columns.tolist()   # DROP=
```

**By type, and new names.** `select_dtypes` chooses the columns by their type:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans.select_dtypes("number").columns.tolist()            # all number columns
```

`rename` gives columns new names - SAS `RENAME=`:

```python run
loans = pd.read_csv("data/loans.csv")
short = loans.rename(columns={"outstanding": "balance", "days_past_due": "dpd"})
short.columns.tolist()
```

### 5.2. Rows: a mask is the `WHERE` {#rows-a-mask-is-the-where}

A comparison on a column gives a Series of `True` / `False` (a mask, as in NumPy).
`True` counts as 1, so the `sum()` of the mask is the number of rows where it is `True`:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
late = loans["days_past_due"] > 90                  # a mask: one True / False per row
late.sum()                                          # loans more than 90 days past due
```

The mask in square brackets keeps the rows where it is `True`:

```python run
loans = pd.read_csv("data/loans.csv")
late = loans["days_past_due"] > 90
loans[late][["loan_id", "product", "outstanding", "days_past_due"]].head()
```

**`&`, `|` and `~`.** Several conditions: `&` (and), `|` (or), `~` (not), each comparison in brackets -
the rule of [lecture 9](./09-numpy-pandas-intro.md). The number of rows that meet all
three:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
mask = (loans["currency"] == "EUR") & (loans["stage"] >= 2) & ~(loans["product"] == "overdraft")
mask.sum()                                          # rows
```

And their total outstanding:

```python run
loans = pd.read_csv("data/loans.csv")
mask = (loans["currency"] == "EUR") & (loans["stage"] >= 2) & ~(loans["product"] == "overdraft")
loans.loc[mask, "outstanding"].sum().round(2)
```

**`IN`, `BETWEEN`, `LIKE`.** SQL `IN (...)`, `BETWEEN` and `LIKE 'abc%'` have their own methods.
`isin` is SQL `IN (...)` - here, how many loans are mortgages or investment loans:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans["product"].isin(["mortgage", "investment"]).sum()          # IN (...)
```

`between` is SQL `BETWEEN`:

```python run
loans = pd.read_csv("data/loans.csv")
loans["interest_rate"].between(5, 6).sum()                      # BETWEEN 5 AND 6 (both ends included)
```

`str.startswith` is SQL `LIKE 'abc%'`:

```python run
loans = pd.read_csv("data/loans.csv")
loans["client_id"].str.startswith("C00").sum()                  # LIKE 'C00%'
```

`~` before `isin` is SQL `NOT IN`:

```python run
loans = pd.read_csv("data/loans.csv")
(~loans["currency"].isin(["EUR"])).sum()                        # NOT IN
```

::: info Compare with session 5
`[row for row in loans if row["days_past_due"] > 90]` was the SQL `WHERE` with a list.
The mask does the same for a whole column at once, and keeps the table a table.
:::

## 6. Summary

| Topic | Remember |
|-------|----------|
| [`read_csv`](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html) | `sep`, `decimal`, `thousands`, `encoding`, `dtype`, `parse_dates` + `dayfirst`, `na_values`, `usecols`, `nrows` |
| [`read_excel`](https://pandas.pydata.org/docs/reference/api/pandas.read_excel.html) | `sheet_name=...`; `None` for all sheets (a dict); [`read_sas`](https://pandas.pydata.org/docs/reference/api/pandas.read_sas.html) for SAS datasets |
| First look | `shape`, [`info()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.info.html), [`head()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html), [`describe()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.describe.html), [`value_counts()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html), [`nunique()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nunique.html), [`isna().sum()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html), [`duplicated().sum()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html) |
| Types | int64, float64, str / object, bool, datetime64, category, Int64; [`astype`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.astype.html); [`select_dtypes("number")`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.select_dtypes.html); [`to_numeric`](https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html) with `errors="coerce"`; dates: lecture 12 |
| Selecting | `df[["a", "b"]]` = `KEEP=`; [`drop(columns=...)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop.html) = `DROP=`; [`rename`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.rename.html) = `RENAME=`; `df[mask]` = `WHERE`; `&`, `\|`, `~` with each condition in brackets; [`isin`](https://pandas.pydata.org/docs/reference/api/pandas.Series.isin.html) = `IN`, [`between`](https://pandas.pydata.org/docs/reference/api/pandas.Series.between.html) = `BETWEEN` |

## Practice

Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)).
The tasks of this lecture are **Jupyter notebooks**, in
`10-reading-and-exploring-data/practice/`. Open one and choose the kernel: **Select Kernel**
(top right) > **Python Environments** > the `.venv` of the repository (it has NumPy
and pandas).

Each notebook starts with a **Setup** cell: run it first. Then each part has:

- a Markdown cell with the task: what to compute, the name of the result and its
  type, a hint, and the SQL / SAS equivalent;
- a cell for **your code**: replace each `None` with your code;
- a **check** cell: run it after your cell. It prints `OK`, `FAIL` (with what
  you got and what is expected) or `TODO` (not done yet).

The last cell prints how many checks are OK. Before you trust it, **Restart** the
kernel and **Run All**: is everything still `OK`?

| Task | Notebook | What you do |
|------|------|-------------|
| 4 | `task4-read-export.ipynb` | Read `loans_export.csv` with all the right options |
| 5 | `task5-profile.ipynb` | The profile of a dataset: shape, types, describe, counts, missing values |
| 6 | `task6-excel-sheets.ipynb` (Optional) | All sheets of `fx_rates.xlsx`; the monthly averages |

## Homework

1. `10-reading-and-exploring-data/homework.ipynb` (in the homework repository): **load and
   profile the export** - read `loans_export.csv` into a clean DataFrame step by
   step (snake_case names, the right types, missing values as `NaN`, no duplicate
   rows), make a profile of it, and compare its totals with `loans.csv`. Every
   check must print `OK`.
2. The practice tasks you did not finish in class.
3. Optional: create a new notebook in your Homework folder and do section 3 on
   `clients.csv` and `client_register.csv` - the notebook is the natural place for a
   first look.

## Self-study

This part is not covered in class. It is for reading at home: a short note on SAS
files.

### Reading SAS datasets

[`pd.read_sas`](https://pandas.pydata.org/docs/reference/api/pandas.read_sas.html) reads `.sas7bdat` (and `.xpt`) files without SAS. Points to know:

- **Encoding:** give `encoding=` (the SAS session encoding, often `latin-1` or
  `utf-8`); without it, text columns come as bytes (`b'...'`).
- **Dates:** SAS date variables with a date format arrive as `datetime64`; without a
  format, as numbers of days since 1960-01-01 - convert with
  [`pd.to_datetime(x, unit="D", origin="1960-01-01")`](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html).
- **Missing values:** `.` and the special missing values `.A` - `.Z` become `NaN`.
- **Big files:** `chunksize=` gives pieces.
- **Labels and formats:** `pyreadstat.read_sas7bdat(path)` returns `(df, meta)`;
  `meta.column_names_to_labels` maps the variable names to their labels.

```python
days = pd.Series([24379, 24745])                      # days since 1960-01-01 (a SAS date)
pd.to_datetime(days, unit="D", origin="1960-01-01")
```

**Exercise**

1. Convert the SAS date numbers `0`, `366` and `24379` into dates. What is the SAS date
   of 30.09.2026?

::: details Answer
```python
pd.to_datetime(pd.Series([0, 366, 24379]), unit="D", origin="1960-01-01")
```

```python
(pd.Timestamp("2026-09-30") - pd.Timestamp("1960-01-01")).days     # 24379
```
`0` is 1960-01-01, `366` is 1961-01-01 (1960 was a leap year), `24379` is 2026-09-30.
:::

## Read more

- pandas: [Comparison with SAS](https://pandas.pydata.org/docs/getting_started/comparison/comparison_with_sas.html),
  [Comparison with SQL](https://pandas.pydata.org/docs/getting_started/comparison/comparison_with_sql.html),
  [`read_csv`](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html)
- Book: [Python for Data Analysis, 3rd edition](https://wesmckinney.com/book/) by Wes
  McKinney, the author of pandas - free online

**Next session:** selecting and calculating - `loc`, new columns from other columns,
SQL `CASE WHEN` with `np.where` and `np.select`, and sorting
([lecture 11](./11-select-and-calculate.md)).
