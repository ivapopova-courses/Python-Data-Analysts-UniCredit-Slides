---
title: 13. NumPy and introduction to pandas
---

# 13. NumPy and introduction to pandas

<div class="lecture-meta">
  <span>Sessions 9 - 10</span><span>practice: <code>13-numpy-pandas-intro/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- calculate on a whole column at once with **NumPy** arrays - no loops;
- choose values with [`np.where`](https://numpy.org/doc/stable/reference/generated/numpy.where.html) and [`np.select`](https://numpy.org/doc/stable/reference/generated/numpy.select.html), the vector version of SQL `CASE WHEN`;
- work with the two objects of **pandas**: the [`Series`](https://pandas.pydata.org/docs/reference/api/pandas.Series.html) (a column) and the
  [`DataFrame`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html) (a table);
- read CSV and Excel files with the options real files need: separators, decimal
  commas, encodings, dates, missing values;
- look at a new dataset the way `PROC CONTENTS`, `PROC MEANS` and `PROC FREQ` do;
- understand and fix the types of the columns.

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

Since [session 1](./01-intro-syntax-types.md) you have done this kind of work with loops over rows. pandas does it
on whole **columns** - with the same ideas inside (sessions 5 and 6), in C, and in one
line each.

## 1. Introduction

### 1.1. What NumPy and pandas are {#what-numpy-and-pandas-are}

[**NumPy**](https://numpy.org/) ("Numerical Python") is the base library for numbers
in Python. Its main object is the **array**: many values of one type, stored side by
side in memory - like one column of a table. An operation on an array works on all
its values at once, in compiled C code, with no Python loop. Almost every data
library in Python is built on NumPy or works with its arrays.

[**pandas**](https://pandas.pydata.org/) is the library for **tables** in Python. It
is built on NumPy and adds what an analyst needs every day:

- the `DataFrame` - a table with named columns of different types (text, numbers,
  dates), like a SAS dataset or an SQL table;
- reading and writing CSV, Excel, SAS and SQL data;
- selecting, filtering, new columns, grouping, joining, reshaping, dates, missing
  values.

Wes McKinney started pandas in 2008 at an investment firm, to analyse financial data
in Python - so the tasks of this course are exactly what it was made for. Today it is
the standard tool for tables in Python: most books, courses, examples and answers on
the internet use it.

### 1.2. Why they are fast {#why-they-are-fast}

A loop handles one value at a time, in Python. A NumPy operation handles the whole
column at once, in compiled C code - often 50 to 100 times faster:

```python run
import time
import numpy as np

amounts = list(range(1_000_000))
start = time.perf_counter()
doubled = [a * 1.05 for a in amounts]
t_loop = time.perf_counter() - start

array = np.arange(1_000_000)
start = time.perf_counter()
doubled_np = array * 1.05
t_numpy = time.perf_counter() - start

round(t_loop / t_numpy)          # how many times faster NumPy is
```

In SAS terms: a DATA step loops over the observations; `PROC MEANS` works on whole
variables. pandas code looks like the second.

::: info pandas 2 and pandas 3
`pip install -r requirements.txt` installs pandas 3 today ([session 1](./01-intro-syntax-types.md#packages-and-pip)); this site runs
pandas 3 too. Where pandas 2.2 behaves differently, these pages say so - mostly the
type of text columns (`str` in 3, `object` in 2.2) and copies of a DataFrame (lecture
14). Check your version: `pd.__version__`.
:::

### 1.3. The alternatives to pandas {#the-alternatives-to-pandas}

pandas is not the only tool for data in Python. The ones you will meet most often:

- [**polars**](https://docs.pola.rs/) - a newer DataFrame library. It uses all the
  cores of the processor and is often much faster than pandas on large data. The
  ideas are the same, the syntax is different.
- [**DuckDB**](https://duckdb.org/docs/) - a small SQL database inside Python. It
  runs your SQL directly on DataFrames, CSV and Parquet files - the closest to what
  you already know from SQL.
- [**PySpark**](https://spark.apache.org/docs/latest/api/python/) - for data too big
  for one computer: the work is split across a cluster (for example, on Databricks).
- [**Dask**](https://docs.dask.org/) - pandas-like code on data larger than the
  memory, split into parts.
- **The database itself** - filtering and summing with SQL before the data reaches
  Python is often still the best first step.

We learn pandas because it is the most widely used, the other tools read and return
pandas DataFrames, and the ideas - whole columns, `GROUP BY`, `JOIN` - are the same
in all of them. After pandas, the others are easy to learn. For the data of a
reporting team (up to a few million rows), pandas on a laptop is enough.

### 1.4. Tools: a Jupyter notebook and Ruff {#work-with-pandas-in-a-jupyter-notebook}

For pandas work, a **Jupyter notebook** is usually better than a script. You load a
file once, in the first cell, and then look at the data step by step: each cell
shows its table right under it, and the kernel keeps the DataFrame between cells -
you do not read the file again for every new question. You met notebooks in
[session 1](./01-intro-syntax-types.md#_7-jupyter-notebooks). A notebook in VS Code,
in short:

1. Open your folder in VS Code (with its `.venv`, as for the homework).
2. Create a new file with the `.ipynb` ending.
3. **Select Kernel** (top right) > **Python Environments** > the `.venv` of the folder.
4. In the first cell: `import pandas as pd` and `loans = pd.read_csv(...)`;
   `Shift+Enter` runs the cell and goes to the next one.

Try the examples of this lecture there, one cell each. Before you trust a result,
**Restart** the kernel and **Run All**.

::: info The pandas examples are notebook cells
Each example of this lecture and of lectures 14 and 15 is written like a cell of a
Jupyter notebook:

- **No `print`.** A cell shows the value of its **last line** under it: a table as a
  table, a column or a number as text. A line in the middle of a cell shows nothing,
  so each example has one result, as you would write it in your notebook.
- **Each example on this site starts from zero**, so it reads its file again. In your
  notebook you read the file once, in the first cell, and the next cells use it.

This works **only in Jupyter and on this site**. A `.py` script (a monthly report,
the tasks of the earlier lectures) shows nothing by itself: there, put `print(...)`
around every value you want to see. A notebook needs `print` too in two cases: inside
a loop, and for a text you build yourself with an f-string.
:::

Use the notebook to explore the data and to build your analysis. When the code
must run again every month, for example a regular report, move it into a .py
script: a script always runs from top to bottom in the same way, and it is easy
to schedule and to review.

**Keep the code clean: Ruff.**

Analysis code grows fast, so a **linter** and a **formatter** are worth having. The
linter finds mistakes before you run the code (a typo in a name, an import you do not
use); the formatter fixes the layout (spaces, quotes, long lines) to the Python style
guide. **Ruff** does both, in `.py` files and in notebooks. In VS Code it is the
extension **Ruff** by Astral. How to set it up and use it:
[Linter and formatter: Ruff](/how-to#ruff).

## 2. NumPy arrays

### 2.1. What an array is {#what-an-array-is}

An **array** is NumPy's version of a list: values in a row, each at a position
(from 0, as in a list). You make one from a list with `np.array`.

First, import NumPy - once, in the first cell of the notebook. It is always imported
under the short name `np`:

```python
import numpy as np
```

The examples below do not repeat this line: in Jupyter, the import stays for the
whole notebook.

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
outstanding
```

Positions and slices work as in a list:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
outstanding[0]
```

`np.float64(1044231.3)` is the number `1044231.3`: Jupyter shows one NumPy (or
pandas) number together with its type. `np.int64(3)` is the whole number `3`.
`print(outstanding[0])` shows only the number.

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
outstanding[1:3]
```

### 2.2. `dtype`: one type for all values {#dtype-one-type-for-all-values}

All values of an array have **the same type**, its `dtype` ("data type"). A list can
mix anything; an array cannot - that is why it is fast. It is like a column of an SQL
table (`DECIMAL`, `INTEGER`) or a SAS variable (numeric or character).

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
outstanding.dtype
```

`float` is a number with decimals (`64` is its size in bits). Whole numbers give
`int`:

```python run
stages = np.array([1, 2, 2, 1, 1])
stages.dtype
```

And `True` / `False` give `bool`:

```python run
defaulted = np.array([False, False, True, False])
defaulted.dtype
```

If you mix types, NumPy converts **all** values to one type. Whole numbers and
decimals become decimals:

```python run
np.array([1, 2.5, 3])
```

::: warning A text value turns everything into text
One string in the list, and all numbers become strings - you can no longer calculate
with them:

```python run
np.array([1200, 800, "n/a"])
```

`<U21` means "text of up to 21 characters". In pandas you will meet the same problem
as a number column read as text (section 8).
:::

### 2.3. `shape`: how many values in each direction {#shape-how-many-values-in-each-direction}

The `shape` says how many values the array has **in each direction**. Each direction
is a **dimension** (NumPy also calls it an **axis**, numbered from 0). `ndim` is the
number of dimensions:

![NumPy array dimensions: a 0D scalar, a 1D vector, a 2D matrix and a 3D array, each with its shape and ndim](/diagrams/numpy-array-dimensions.svg){.diagram width=680 height=520}

In this course you need only 1D and 2D arrays. An array made from a simple list has
one dimension - like one column:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
outstanding.shape
```

`(5,)` means "5 values, one dimension". The shape is always a tuple; the comma is
there because it is a tuple with one element.

An array made from a **list of lists** has two dimensions - a table with rows and
columns:

```python run
# 2 months (rows) x 3 segments (columns)
monthly = np.array([[120.5, 80.2, 45.0],
                    [122.1, 79.8, 46.3]])
monthly
```

Its shape is `(rows, columns)` - here 2 rows and 3 columns:

```python run
monthly = np.array([[120.5, 80.2, 45.0],
                    [122.1, 79.8, 46.3]])
monthly.shape
```

`ndim` is the number of dimensions - the length of the shape:

```python run
monthly = np.array([[120.5, 80.2, 45.0],
                    [122.1, 79.8, 46.3]])
monthly.ndim
```

`len()` gives the size of the **first** dimension - the number of rows:

```python run
monthly = np.array([[120.5, 80.2, 45.0],
                    [122.1, 79.8, 46.3]])
len(monthly)
```

In this course you will use mostly one-dimensional arrays: a pandas column is one.
A pandas table has two dimensions, and its `shape` is `(rows, columns)` too.

### 2.4. Create arrays with `arange`, `linspace`, `zeros`, `ones` {#create-arrays-arange-linspace-zeros-ones}

[`np.arange`](https://numpy.org/doc/stable/reference/generated/numpy.arange.html) works
like `range` - the end is not included:

```python run
np.arange(1, 13)          # the months 1 ... 12
```

[`np.linspace`](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html)
gives a number of evenly spaced values - here 5 values from 0 to 1, both included:

```python run
np.linspace(0, 1, 5)
```

[`np.zeros`](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html) and
[`np.ones`](https://numpy.org/doc/stable/reference/generated/numpy.ones.html) fill an
array with 0 or 1. They give `float64`:

```python run
np.zeros(3)
```

`dtype=int` asks for whole numbers:

```python run
np.ones(3, dtype=int)
```

### 2.5. Operations on the whole array {#operations-on-the-whole-array}

Arithmetic works **element by element** - no loop:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11])
outstanding / 1000                           # every value
```

The values are very different in size, so NumPy shows them in the `e` notation:
`1.04423130e+03` is `1.04423130 x 10**3`, so `1044.2313`, and `6.44250000e-01` is
`0.64425`. `np.round` rounds every value:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11])
np.round(outstanding / 1000, 1)
```

Two arrays of the same length work in pairs: the first value with the first, and so on.
Here the yearly interest of each loan:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11])
rates = np.array([8.83, 5.44, 4.79, 8.35])
outstanding * rates / 100            # yearly interest, each loan
```

And the interest of all loans together - `sum()` adds the values (section 2.7):

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11])
rates = np.array([8.83, 5.44, 4.79, 8.35])
(outstanding * rates / 100).sum().round(2)   # all loans
```

Compare with [session 5](./05-lists-advanced.md#zip-several-lists-side-by-side): `[o * r / 100 for o, r in zip(outstanding, rates)]`. NumPy
writes it as the formula itself.

### 2.6. Comparisons and masks: SQL `WHERE` {#comparisons-and-masks-the-where}

A comparison gives an array of `True` / `False` - a **mask**:

```python run
days = np.array([0, 35, 0, 120, 15, 95])
late = days > 30
late
```

A mask in square brackets keeps the values where it is `True` - SQL `WHERE`. Here the
mask of `days` chooses from `outstanding`, an array of the same length:

```python run
days = np.array([0, 35, 0, 120, 15, 95])
outstanding = np.array([1000.0, 2500.0, 800.0, 4000.0, 1200.0, 300.0])
late = days > 30
outstanding[late]                             # WHERE days_past_due > 30
```

`True` counts as 1 and `False` as 0. So the `sum()` of a mask is the number of late
loans:

```python run
days = np.array([0, 35, 0, 120, 15, 95])
late = days > 30
late.sum()                                    # how many are late
```

And its `mean()` is their share:

```python run
days = np.array([0, 35, 0, 120, 15, 95])
late = days > 30
late.mean()                                   # the share of late loans
```

You can also write the condition directly in the brackets. The outstanding of the
late loans:

```python run
days = np.array([0, 35, 0, 120, 15, 95])
outstanding = np.array([1000.0, 2500.0, 800.0, 4000.0, 1200.0, 300.0])
outstanding[days > 30].sum()          # outstanding of the late loans
```

Two conditions together:

```python run
days = np.array([0, 35, 0, 120, 15, 95])
outstanding = np.array([1000.0, 2500.0, 800.0, 4000.0, 1200.0, 300.0])
outstanding[(days > 0) & (days <= 90)]        # & is AND, | is OR
```

::: warning `&` and `|`, with brackets
In arrays (and in pandas), combine conditions with `&` (and), `|` (or), `~` (not) - not
with `and` / `or`. And put each comparison in **brackets**: `(days > 0) & (days <= 90)`.
Without them, Python reads `days > (0 & days) <= 90` and gives an error or a wrong
result.
:::

### 2.7. Aggregates {#aggregates}

An **aggregate** turns many values into one number - SQL `SUM`, `AVG`, `MIN`, `MAX`,
or SAS `PROC MEANS`. In NumPy they are methods of the array. `sum()` is SQL `SUM`:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
outstanding.sum().round(2)
```

`mean()` is SQL `AVG`:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
outstanding.mean().round(2)
```

`max()` is SQL `MAX`:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
outstanding.max()                             # min() works the same way
```

`argmax()` gives the **position** of the largest value, not the value - use it to
find *which* loan is the largest:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
outstanding.argmax()                          # the POSITION of the maximum
```

`np.percentile(a, [25, 50, 75])` gives the quartiles:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
np.percentile(outstanding, [25, 50, 75])
```

The 50th percentile is the median; `np.median` gives it directly:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
np.median(outstanding)
```

The standard deviation:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
outstanding.std(ddof=1).round(2)     # the sample std (SAS STD)
```

`ddof=1` matters: NumPy's default [`std()`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.std.html) is the **population** standard deviation,
SAS and pandas use the sample one (`n - 1`).

**Cumulative sum.** [`cumsum`](https://numpy.org/doc/stable/reference/generated/numpy.cumsum.html)
adds the values one by one and keeps every step: the 2nd result is the sum of the first
two values, the 3rd of the first three, and so on. It is a running total, like
`RETAIN` in a SAS DATA step or `SUM(...) OVER (ORDER BY ...)` in SQL:

```python run
new_loans = np.array([1200, 800, 1500, 900])      # new loans in each month
np.cumsum(new_loans)                               # 1200, 1200+800, ...
```

**Sort.** [`np.sort`](https://numpy.org/doc/stable/reference/generated/numpy.sort.html)
returns the values from the smallest; `[::-1]` reverses them, so the largest come
first:

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
np.sort(outstanding)[::-1]                    # largest first
```

::: details Advanced: `np.sort(..., descending=True)`
NumPy 2.5 and newer can also sort from the largest with
`np.sort(outstanding, descending=True)`. Older versions (and the NumPy on this
site) do not have this parameter, so we use `[::-1]`, which works everywhere. One
difference: `descending=True` keeps the `NaN` values at the end, `[::-1]` moves them
to the front.
:::

The first three of them are the top 3 of [session 5](./05-lists-advanced.md#the-top-n):

```python run
outstanding = np.array([1044231.30, 651927.30, 644.25, 5875.11, 225.06])
np.sort(outstanding)[::-1][:3]                # the top 3
```

To sort a whole table by one column, pandas has `sort_values` (section 4.3).

### 2.8. `CASE WHEN`: `np.where` and `np.select` {#np-where-case-when-with-two-branches}

**`np.where`: two branches.** [`np.where(condition, value_if_true, value_if_false)`](https://numpy.org/doc/stable/reference/generated/numpy.where.html)
takes a mask and two values. It goes through the mask element by
element: where the mask is `True`, it takes the first value; where it is `False`, the
second one. The result has the same length as the mask. It is SQL
`CASE WHEN condition THEN a ELSE b END`, or SAS `IF ... THEN ...; ELSE ...;`, for a
whole column at once:

```python run
days = np.array([0, 35, 0, 120, 15])
np.where(days > 30, "late", "ok")
```

`days > 30` is the mask `[False, True, False, True, False]`, so the result is
`ok`, `late`, `ok`, `late`, `ok`. The two values can be numbers too:

```python run
days = np.array([0, 35, 0, 120, 15])
np.where(days > 90, 1.0, 0.02)                 # a PD: 1 for defaulted loans
```

**`np.select`: many branches.** For more than two results,
[`np.select(conditions, choices, default=...)`](https://numpy.org/doc/stable/reference/generated/numpy.select.html)
takes two lists of the same length: the conditions (masks) and the choices (one value
for each condition). For each element, it checks the conditions in order and takes the
choice of the **first** true one. If no condition is true, it takes `default`. The same
in SQL:

```sql
CASE WHEN days = 0  THEN 'current'
     WHEN days <= 30 THEN '1-30'
     WHEN days <= 90 THEN '31-90'
     ELSE '90+'
END
```

```python run
days = np.array([0, 35, 0, 120, 15, 60])

conditions = [days == 0, days <= 30, days <= 90]
choices = ["current", "1-30", "31-90"]
np.select(conditions, choices, default="90+")
```

The order matters, as in SQL `CASE WHEN`: `0` also meets `days <= 30`, but `days == 0`
is checked first, so `0` becomes `current`. `60` fails the first two conditions and
meets the third: `31-90`. `120` meets none: `90+`, the default.

### 2.9. Missing values in NumPy: `NaN` {#missing-values-in-numpy-nan}

A missing number is `np.nan` ("not a number", a float). It spreads: any calculation
with `nan` gives `nan`:

```python run
values = np.array([100.0, np.nan, 250.0])
values.sum()                                  # nan: it spreads
```

The `nan...` functions skip the missing values. `np.nansum` adds the other values:

```python run
values = np.array([100.0, np.nan, 250.0])
np.nansum(values)                             # skips the nan
```

`np.nanmean` gives their mean:

```python run
values = np.array([100.0, np.nan, 250.0])
np.nanmean(values)
```

`nan` is not equal to anything, not even to itself:

```python run
np.nan == np.nan
```

So `values == np.nan` finds nothing; `np.isnan` finds the missing values:

```python run
values = np.array([100.0, np.nan, 250.0])
np.isnan(values)
```

`np.nan` is a float, so only a float array can hold it. An array of whole numbers
(`int64`) has no place for a missing value - remember this for pandas (section 8.4).


## 3. `Series`

A NumPy array is a column of values, but with no names: the values have only their
positions `0, 1, 2, ...`. In a report we need more - the loan id of each value, the
name of the column, and many columns side by side. This is what **pandas** adds. It
has two main types of objects (section 1.1):

- a **`Series`** - one column: the values (a NumPy array inside) and a **label** for
  each value;
- a **`DataFrame`** - a table: several `Series` side by side (section 4).

![A NumPy array has only the positions 0, 1, 2; a pandas Series has the same values, plus a label for each value (the index), a name and a dtype](/diagrams/pandas-series.svg){.diagram width=680 height=300}

We start with the `Series`, because a `DataFrame` is made of them: what you learn
here works for every column of a table.

pandas is a separate library. Import it once, like NumPy - in the first cell of the
notebook, under the short name `pd`:

```python
import pandas as pd
```

The examples below do not repeat this line (nor `import numpy as np`).

### 3.1. What a Series is {#what-a-series-is}

You make a Series with `pd.Series(...)`: the first argument is the list of values,
`index=` gives the labels (one for each value, here the loan ids), and `name=` the name
of the column. All the labels together are the **index** of the Series:

```python run
outstanding = pd.Series([1044231.30, 651927.30, 644.25], index=["L000001", "L000002", "L000003"],
                        name="outstanding")
outstanding
```

A Series shows the labels on the left, the values on the right, and below them the
name and the `dtype` (the same `dtype` as in NumPy). `outstanding["L000002"]` finds a
value by its label, like a key in a dictionary:

```python run
outstanding = pd.Series([1044231.30, 651927.30, 644.25], index=["L000001", "L000002", "L000003"],
                        name="outstanding")
outstanding["L000002"]
```

`.index` gives the labels (`.tolist()` turns them into a list):

```python run
outstanding = pd.Series([1044231.30, 651927.30, 644.25], index=["L000001", "L000002", "L000003"],
                        name="outstanding")
outstanding.index.tolist()
```

`.values` gives the NumPy array inside:

```python run
outstanding = pd.Series([1044231.30, 651927.30, 644.25], index=["L000001", "L000002", "L000003"],
                        name="outstanding")
outstanding.values
```

Arithmetic works on all values, as in NumPy:

```python run
outstanding = pd.Series([1044231.30, 651927.30, 644.25], index=["L000001", "L000002", "L000003"],
                        name="outstanding")
(outstanding / 1000).round(1)
```

**Keys become the index.** A Series is like a dictionary with a fixed order: a label ->
a value. So you can also make one from a dictionary - the keys become the index, the
values the values. `sort_values(ascending=False)` sorts the values from the largest:

```python run
by_segment = pd.Series({"corporate": 93087049.89, "retail": 6837600.42, "sme": 31446058.29})
by_segment.sort_values(ascending=False)
```

`sum()` adds all values:

```python run
by_segment = pd.Series({"corporate": 93087049.89, "retail": 6837600.42, "sme": 31446058.29})
by_segment.sum()
```

`idxmax()` gives the **label** of the largest value (NumPy's `argmax` gives its
position):

```python run
by_segment = pd.Series({"corporate": 93087049.89, "retail": 6837600.42, "sme": 31446058.29})
by_segment.idxmax()
```

Dividing by the sum gives the share of each segment:

```python run
by_segment = pd.Series({"corporate": 93087049.89, "retail": 6837600.42, "sme": 31446058.29})
(by_segment / by_segment.sum()).round(4)
```

**A Series from a file.** In real work you do not type the values: you read a file.
`pd.read_csv("data/loans.csv")` reads the whole file into a table (a DataFrame,
section 4), and `["outstanding"]` takes one column of it - a Series, with the same
methods:

```python run
outstanding = pd.read_csv("data/loans.csv")["outstanding"]
type(outstanding)
```

Its index is the row numbers `0, 1, 2, ...`. `head(3)` shows its first 3 values:

```python run
outstanding = pd.read_csv("data/loans.csv")["outstanding"]
outstanding.head(3)
```

[`describe()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.describe.html) gives its count, mean, min, max and more (section 7):

```python run
outstanding = pd.read_csv("data/loans.csv")["outstanding"]
outstanding.describe().round(2)
```

A mask works as in NumPy (section 2.6) - here the loans above 5 million:

```python run
outstanding = pd.read_csv("data/loans.csv")["outstanding"]
outstanding[outstanding > 5_000_000].round(0)       # a mask, as in NumPy
```

### 3.2. A trap: operations match the labels {#a-trap-operations-match-the-labels}

In NumPy, `a - b` pairs the values by their **position**: the first with the first.
Two Series are paired by their **labels** (the index): `retail` with `retail`, whatever
their order. A label that is in only one of them gives `NaN` (missing). Below, the
outstanding of each segment in EUR million, at the end of August and of September -
the order differs, and the segment `project` is new in September:

```python run
august = pd.Series({"retail": 6.9, "sme": 31.2, "corporate": 92.5})
september = pd.Series({"sme": 31.4, "corporate": 93.1, "project": 5.0})
september - august                # matched by name; NaN if one is missing
```

![september - august: sme and corporate are in both Series and give a number; retail and project are only in one and give NaN](/diagrams/pandas-alignment.svg){.diagram width=680 height=300}

`september.sub(august)` is the same as `september - august`, but its `fill_value=0`
counts a missing label as 0:

```python run
august = pd.Series({"retail": 6.9, "sme": 31.2, "corporate": 92.5})
september = pd.Series({"sme": 31.4, "corporate": 93.1, "project": 5.0})
september.sub(august, fill_value=0)      # treat a missing one as 0
```

This pairing by labels is called **alignment**. It is a feature - you never subtract
the wrong rows - but a surprise if you expect positions.

### 3.3. Counting: `value_counts` {#counting-value-counts}

The most common question about a column of codes (a stage, a product, a rating): how
many rows have each value?
[`value_counts()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html)
counts how many times each value appears, the most frequent first - SAS `PROC FREQ`, or
SQL `SELECT stage, COUNT(*) ... GROUP BY stage`:

```python run
stages = pd.Series([1, 2, 2, 1, 3, 1, 1])
stages.value_counts()                       # PROC FREQ
```

`normalize=True` gives the shares instead of the counts:

```python run
stages = pd.Series([1, 2, 2, 1, 3, 1, 1])
stages.value_counts(normalize=True).round(3)
```

::: tip Try it
Make a Series of the outstanding of the three stages, in EUR million, with the index
`1, 2, 3` - for example `pd.Series([95.0, 30.0, 6.0], index=[1, 2, 3])`. Compute the
share of each stage. Then add to it (`+`) a Series that has only the label `3`, for
example `pd.Series([1.5], index=[3])`. Predict first: what happens to stages 1 and 2?
:::

## 4. `DataFrame`

### 4.1. A table of Series {#a-table-of-series}

A **DataFrame** is a table: several Series side by side, with **one** index for all of
them (the row labels), each column with its own type - like a SAS dataset or an SQL
table. 

The parts of a DataFrame:

![A DataFrame: the index on the left, the column names on top, and each column is a Series](/diagrams/pandas-dataframe.svg){.diagram width=680 height=330}

You can create a DataFrame from a dictionary: each key is the name of a column, each
value the list of its values (all lists of the same length):

```python run
loans = pd.DataFrame({
    "loan_id": ["L000001", "L000002", "L000003", "L000004"],
    "product": ["investment", "investment", "credit_card", "overdraft"],
    "outstanding": [1044231.30, 651927.30, 644.25, 5875.11],
    "stage": [1, 2, 2, 1],
})
loans
```

The numbers `0` - `3` on the left are the index: pandas numbers the rows when you do
not give labels. `shape` is `(rows, columns)`, as for a 2D array:

```python run
loans = pd.DataFrame({
    "loan_id": ["L000001", "L000002", "L000003", "L000004"],
    "product": ["investment", "investment", "credit_card", "overdraft"],
    "outstanding": [1044231.30, 651927.30, 644.25, 5875.11],
    "stage": [1, 2, 2, 1],
})
loans.shape
```

`columns` holds the names of the columns:

```python run
loans = pd.DataFrame({
    "loan_id": ["L000001", "L000002", "L000003", "L000004"],
    "product": ["investment", "investment", "credit_card", "overdraft"],
    "outstanding": [1044231.30, 651927.30, 644.25, 5875.11],
    "stage": [1, 2, 2, 1],
})
list(loans.columns)
```

### 4.2. Columns: select, add, drop, rename {#columns}

From here on, the examples read the whole loan portfolio from `data/loans.csv` (as in
section 3.1). `df` stands for any DataFrame. `df["name"]` gives one column as a
**Series**:

```python run
df = pd.read_csv("data/loans.csv")
type(df["outstanding"])                    # one name: a Series
```

`df[["a", "b"]]` (a list inside) gives a **DataFrame** with those columns - SQL
`SELECT a, b`:

```python run
df = pd.read_csv("data/loans.csv")
type(df[["loan_id", "outstanding"]])       # a list of names: a DataFrame
```

Here three columns, the first 3 rows:

```python run
loans = pd.read_csv("data/loans.csv")
loans[["loan_id", "product", "outstanding"]].head(3)
```

A column is a Series, so the methods of section 3 work on it - here its sum:

```python run
loans = pd.read_csv("data/loans.csv")
loans["outstanding"].sum().round(2)
```

**A derived variable.** A new column from other columns - a derived variable of a SAS DATA step, for all rows
at once:

```python run
loans = pd.read_csv("data/loans.csv")
loans["repaid_share"] = (1 - loans["outstanding"] / loans["amount"]).round(4)
loans["yearly_interest"] = (loans["outstanding"] * loans["interest_rate"] / 100).round(2)
loans[["loan_id", "amount", "outstanding", "repaid_share", "yearly_interest"]].head()
```

**Fewer columns, new names.** `drop(columns=[...])` removes columns and
`rename(columns={old: new})` renames them - `DROP=` and `RENAME=` of a SAS DATA step:

```python run
loans = pd.read_csv("data/loans.csv")
small = loans.drop(columns=["start_date", "maturity_date", "amount"])
small = small.rename(columns={"days_past_due": "dpd", "interest_rate": "rate"})
small.columns.tolist()
```

Both return a new DataFrame - `loans` itself is unchanged:

```python run
loans = pd.read_csv("data/loans.csv")
small = loans.drop(columns=["start_date", "maturity_date", "amount"])
small = small.rename(columns={"days_past_due": "dpd", "interest_rate": "rate"})
loans.shape, small.shape                    # loans itself is unchanged
```

### 4.3. Rows: `head`, `tail`, `sample`, a first sort {#rows-head-tail-sample-a-first-sort}

`head(n)` and `tail(n)` show the first and the last `n` rows (5 by default) - SAS
`PROC PRINT (OBS=5)`. Here the last 2 rows:

```python run
loans = pd.read_csv("data/loans.csv")
loans.tail(2)                                  # the last rows
```

`sample(n)` takes `n` random rows; `random_state` fixes the random choice, so you get
the same rows every time:

```python run
loans = pd.read_csv("data/loans.csv")
loans.sample(3, random_state=1)[["loan_id", "product"]]   # random rows, repeatable
```

[`sort_values("col", ascending=False)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html)
sorts from the largest - SAS `PROC SORT` / SQL `ORDER BY`. The 3 largest loans:

```python run
loans = pd.read_csv("data/loans.csv")
loans.sort_values("outstanding", ascending=False).head(3)[["loan_id", "product", "outstanding"]]
```

Selection with conditions (SQL `WHERE`) and `loc` are [lecture 14](./14-pandas-select-aggregate-join.md#loc-rows-and-columns-by-label).

### 4.4. The index: labels for the rows {#the-index}

Every DataFrame has an index - by default the numbers `0, 1, 2, ...`. With
`set_index("column")`, a column can become the index - then rows are found by it, like
values in a dictionary by their keys. `loc[label]` gives the row with that label:

```python run
clients = pd.read_csv("data/clients.csv").set_index("client_id")
clients.loc["C0002"]                            # a row by its label (more in lecture 14)
```

`.index` holds the labels - now the client ids:

```python run
clients = pd.read_csv("data/clients.csv").set_index("client_id")
clients.index[:3].tolist()                      # the first 3 labels
```

::: tip Try it
Read `clients.csv` and add a column `years_client`: 2026 minus the year of
`client_since` (hint: `clients["client_since"].str[:4].astype(int)` takes the year from the
text). Show the 3 oldest clients with [`sort_values`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html).
:::

## 5. Reading CSV files

### 5.1. What `read_csv` assumes, and its options {#the-defaults}

[`pd.read_csv(path)`](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html) guesses a lot: the header in the first line, the separator `,`,
the decimal point `.`, numbers as numbers, everything else as text. For `loans.csv`
that is right. For files from other systems, the options tell pandas how to read:

| Option | Means | SAS / informat |
|---|---|---|
| `sep=";"` | the separator | `DLM=';'` |
| `decimal=","` | the decimal comma | `COMMAX.` |
| `thousands=" "` | the thousands separator | `COMMA.` |
| `encoding="cp1251"` | the encoding ([lecture 8](./08-errors-and-files.md#encodings-utf-8-cp1251-and-cyrillic)) | `ENCODING=` |
| `dtype={"client_id": str}` | the type of a column | `$` / an informat |
| `parse_dates=[...]`, `dayfirst=True` | dates | `DDMMYY10.` |
| `na_values=["."]` | texts that mean "missing" | `.` is missing in SAS |
| `usecols=[...]`, `nrows=100` | some columns, the first rows | `KEEP=`, `OBS=` |
| `skiprows`, `header` | lines to skip; where the header is | `FIRSTOBS=` |

### 5.2. A messy file: `loans_export.csv` {#a-real-file-loans-export-csv}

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
the table in section 5.1) - first the types of the columns:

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

### 5.3. Clean column names {#clean-column-names}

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

`loans.columns.str` gives the string methods of [lecture 7](./07-text-and-regex.md) for all names at once.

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

[`isna()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html)`.sum()` counts the missing values (more in section 7.3):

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

### 5.4. Ids are text {#ids-are-text}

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

### 5.5. Only some columns and rows {#some-columns-some-rows}

`usecols` reads only the listed columns, `nrows` only the first rows - useful for a
first look at a big file (SAS `KEEP=` and `OBS=`):

```python run
pd.read_csv("data/loans.csv", usecols=["loan_id", "product", "outstanding"], nrows=5)
```

### 5.6. Cyrillic text: the file's encoding {#cyrillic-text-the-files-encoding}

`read_csv` expects UTF-8. A file from an old Windows system with Cyrillic text is often
in `cp1251`: give its `encoding`, or the letters come out wrong
([lecture 8](./08-errors-and-files.md#encodings-utf-8-cp1251-and-cyrillic)):

```python run
pd.read_csv("data/regions_bg.csv", encoding="cp1251")     # lecture 8: cp1251
```

## 6. Reading Excel (and SAS) files

### 6.1. `read_excel` {#read-excel}

[`pd.read_excel`](https://pandas.pydata.org/docs/reference/api/pandas.read_excel.html) reads a sheet of an `.xlsx` file (with openpyxl underneath, [lecture 8, Self-study](./08-errors-and-files.md#excel-files-with-openpyxl)).
The types of the columns:

```python run
september = pd.read_excel("data/fx_rates.xlsx", sheet_name="2026-09")
september.dtypes
```

And the first rows:

```python run
september = pd.read_excel("data/fx_rates.xlsx", sheet_name="2026-09")
september.head(3)
```

**All sheets.** `sheet_name=None` reads **all** sheets into a dictionary `name -> DataFrame`:

```python run
sheets = pd.read_excel("data/fx_rates.xlsx", sheet_name=None)
list(sheets)                                   # the names of the sheets
```

A loop goes through the sheets. Inside a loop, `print` is needed to see each value
(section 1.4):

```python run
sheets = pd.read_excel("data/fx_rates.xlsx", sheet_name=None)
for name, df in sheets.items():
    print(name, len(df), "days, USD from", df["USD"].min(), "to", df["USD"].max())
```

**All sheets in one table.** To put the sheets under each other in one table, [`pd.concat`](https://pandas.pydata.org/docs/reference/api/pandas.concat.html) ([lecture 14](./14-pandas-select-aggregate-join.md#concat-one-table-under-another) explains it).
The new table has the rows of all sheets:

```python run
sheets = pd.read_excel("data/fx_rates.xlsx", sheet_name=None)
rates = pd.concat(sheets.values(), ignore_index=True)
rates.shape
```

Its last rows come from the last sheet, `2026-09`:

```python run
sheets = pd.read_excel("data/fx_rates.xlsx", sheet_name=None)
rates = pd.concat(sheets.values(), ignore_index=True)
rates.tail(3)
```

Other useful options: `skiprows` (a title above the table), `usecols="A:C"`,
`dtype`, `na_values` - the same as for CSV.

::: tip Try it
Read all sheets of `fx_rates.xlsx`, and show the mean `GBP` rate of each month.
:::

### 6.2. SAS datasets {#sas-datasets}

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

## 7. A first look at the data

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

### 7.1. `info()` and `describe()` {#info-proc-contents}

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

**Other percentiles.** `describe()` works on a single column too. Its parameter
`percentiles` sets which percentiles to show instead of 25%, 50% and 75%, as numbers
between 0 and 1 (the median is always shown). In risk work the tails often matter
more than the middle: below, `1%` is the amount under which the smallest 1% of the
loans lie, and `99%` the amount under which 99% of them lie - only the largest 1% are
above it.

```python run
loans = pd.read_csv("data/loans.csv")
loans["outstanding"].describe(percentiles=[0.01, 0.5, 0.99]).round(2)
```

### 7.2. `value_counts()`: how many of each value {#value-counts-proc-freq}

In section 3.3, [`value_counts()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html)
counted the values of a small Series. It works the same way on a column of a file: for
each distinct value it gives the number of rows that have it, the most frequent value
first.

```python run
loans = pd.read_csv("data/loans.csv")
loans["product"].value_counts()
```

**Shares instead of counts.** With `normalize=True` (section 3.3) you get the share of
each value instead of its count; the shares add up to 1. `value_counts()` sorts the
result by the count. To see the stages in their natural order 1, 2, 3, add
[`sort_index()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.sort_index.html):
it sorts the result by its index, here the stage numbers.

```python run
loans = pd.read_csv("data/loans.csv")
loans["stage"].value_counts(normalize=True).sort_index().round(3)
```

**Missing values.** By default `value_counts()` leaves out the missing values, so the
counts can add up to less than the number of rows. With `dropna=False` the missing
values are counted too, in a row of their own (`NaN`). The export of section 5 has
products that are missing:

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

**Two columns at once.** `value_counts()` counts the values of one column. To count
the pairs of values of two columns - for example, how many loans of each stage there
are in each currency - use [`pd.crosstab()`](https://pandas.pydata.org/docs/reference/api/pandas.crosstab.html).
Its first argument gives the rows of the result, the second its columns, and each cell
is the number of loans with that pair of values. `margins=True` adds a row and a
column of totals, named `All`. [Lecture 15](./15-pandas-reports.md#pd-crosstab-counts-and-shares)
shows more of it.

```python run
loans = pd.read_csv("data/loans.csv")
pd.crosstab(loans["stage"], loans["currency"], margins=True)
```

### 7.3. Distinct values, missing values, duplicates, dates {#distinct-values-missing-values-duplicates}

Before you trust a new file, check four more things: how many distinct values each
column has, where values are missing, whether rows repeat, and which period the dates
cover. The examples use the export file of section 5 (`loans_export.csv`), which has
all these problems.

**Distinct values.** [`nunique()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nunique.html)
counts the distinct values of each column (the missing values are not counted). A
column with as many distinct values as there are rows, like an id, has no repeated
values; a column with only a few, like the stage, holds categories.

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
section 2.6, for a whole table:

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

Do some loan ids still appear more than once? If they do, the file has rows with the
same id but different values in other columns, and you have to find out which of them
is right.

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", na_values=["."])
unique_rows = export.drop_duplicates()
unique_rows["Loan ID"].duplicated().sum()      # loan ids that still appear more than once
```

Here none do: all the repeated ids were exact copies. To keep only one row for each
id whatever the other columns contain, give the column in `subset`:
`drop_duplicates(subset=["Loan ID"])` compares only that column and keeps the first
row of each id.

**The range of the dates.** The first and the last date show which period the file
covers - is it the month you expected? The parameter `parse_dates` of `read_csv`
(section 5.1) reads the columns as dates, so [`min()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.min.html)
and [`max()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.max.html)
give the earliest and the latest date:

```python run
loans = pd.read_csv("data/loans.csv", parse_dates=["start_date", "maturity_date"])
loans["start_date"].min(), loans["start_date"].max()       # the first and the last date
```

For a column of dates, [`.dt`](https://pandas.pydata.org/docs/reference/api/pandas.Series.dt.html)
gives the parts of each date, for the whole column at once: `.dt.year` is the year,
`.dt.month` the month, `.dt.day` the day ([lecture 15](./15-pandas-reports.md#_3-dates-and-month-ends)
uses it a lot). Below, `.dt.year` takes the year of each maturity date,
`value_counts()` counts how many loans mature in each year, and `head()` shows only
the first five years:

```python run
loans = pd.read_csv("data/loans.csv", parse_dates=["start_date", "maturity_date"])
loans["maturity_date"].dt.year.value_counts().sort_index().head()
```

### 7.4. A function that profiles every column {#a-profile-function}

You ask the same questions about every new file, so it pays to write them once, as a
function ([session 4](./04-functions.md)), and call it on each new file. The function
`profile` below returns a new DataFrame with one row for each column of `df`, and
four facts about that column:

- `type` - the type of the column, from `df.dtypes`.
  [`astype(str)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.astype.html)
  turns each type into its name as text (section 8.2 shows more of `astype`);
- `missing` - the number of missing values, from `df.isna().sum()`;
- `distinct` - the number of distinct values, from `df.nunique()`;
- `example` - the value in the first row.
  [`df.iloc[0]`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iloc.html)
  takes a row by its position, and positions start at 0, as in
  [lecture 3](./03-lists-tuples-sets.md#slices-of-strings-sas-sql-substr).

Each of the four is a Series whose index holds the column names of `df`. When you
build a DataFrame from a dictionary of such Series, pandas lines them up by their
index (the alignment of section 3.2), so each row of the result describes one column:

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
and how many distinct cities does it see (compare with [lecture 7](./07-text-and-regex.md#cities-a-mapping-of-variants))?
:::

## 8. The types of the columns

### 8.1. The types you will meet {#the-types-you-will-meet}

| pandas type | Holds | SAS |
|---|---|---|
| `int64` | whole numbers, no missing values | numeric |
| `float64` | numbers with decimals; `NaN` for missing | numeric |
| `str` (pandas 3) / `object` (pandas 2.2) | text | character |
| `bool` | `True` / `False` | numeric 0 / 1 |
| `datetime64` | dates and times | numeric with a date format |
| `category` | a few repeated values (codes) | a character variable with a format |
| `Int64` (capital I) | whole numbers **with** missing values | - |

How many columns of each type `loans.csv` has:

```python run
loans = pd.read_csv("data/loans.csv")
loans.dtypes.value_counts()                    # how many columns of each type
```

The types of the first three columns - a text column is `str` in pandas 3 and `object`
in pandas 2.2:

```python run
loans = pd.read_csv("data/loans.csv")
loans.dtypes.head(3)                           # text: str in pandas 3, object in pandas 2.2
```

**Count with `True`.** A comparison gives a `bool` column:

```python run
loans = pd.read_csv("data/loans.csv")
late = loans["days_past_due"] > 30
late.dtype
```

`True` counts as 1, so [`sum`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sum.html) counts the `True` values:

```python run
loans = pd.read_csv("data/loans.csv")
late = loans["days_past_due"] > 30
late.sum()                                     # how many are late
```

And [`mean`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.mean.html) gives their share:

```python run
loans = pd.read_csv("data/loans.csv")
late = loans["days_past_due"] > 30
late.mean().round(4)                           # the share of late loans
```

### 8.2. Change a type: `astype` {#change-a-type-astype}

[`astype`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.astype.html)
converts a column to another type and returns a new column - assign it back to keep
it (in SAS, `PUT` / `INPUT` into a new variable). Below, the stage becomes text (a
code, not a number to add), and `product` becomes a `category`:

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

### 8.3. Text to numbers and dates: `to_numeric`, `to_datetime` {#text-to-numbers-and-dates-to-numeric-to-datetime}

[`astype(float)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.astype.html) stops at the first bad value. [`pd.to_numeric(..., errors="coerce")`](https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html)
turns bad values into `NaN` - the `??` informat of SAS ([lecture 8](./08-errors-and-files.md)) - so you can count
them:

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

**Read dates.** [`pd.to_datetime`](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html) with a `format` reads dates - for a whole column, much faster than
[`strptime`](https://docs.python.org/3/library/datetime.html#datetime.datetime.strptime) in a loop ([lecture 7](./07-text-and-regex.md#from-text-to-a-date)).
`31.09.2026` does not exist, so `errors="coerce"` turns it into `NaT` (a missing date):

```python run
raw = pd.Series(["30.09.2026", "15.01.2026", "31.09.2026"])
dates = pd.to_datetime(raw, format="%d.%m.%Y", errors="coerce")
dates
```

Dates can be subtracted; `.dt.days` gives the difference in days:

```python run
raw = pd.Series(["30.09.2026", "15.01.2026", "31.09.2026"])
dates = pd.to_datetime(raw, format="%d.%m.%Y", errors="coerce")
(pd.Timestamp("2026-09-30") - dates).dt.days     # days until 30.09.2026
```

### 8.4. Whole numbers with missing values: `Int64` {#whole-numbers-with-missing-values-int64}

A `float` can be `NaN`, an `int64` cannot - so a column of whole numbers with one
missing value becomes `float64`:

```python run
stage = pd.Series([1, 2, None, 3])
stage                                          # float64: 1.0, 2.0, NaN, 3.0
```

The **nullable** type `Int64` keeps it whole; the missing value is shown as `<NA>`:

```python run
stage = pd.Series([1, 2, None, 3])
stage.astype("Int64")                          # 1, 2, <NA>, 3
```

### 8.5. Save memory with the right types {#memory}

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

::: tip Try it
Read `payments_2026-09.csv` and convert `amount` with `pd.to_numeric(...,
errors="coerce")` and `pay_date` with `pd.to_datetime(..., format="%Y-%m-%d",
errors="coerce")`. How many values of each could not be read?
:::

## 9. Summary
| Topic | Remember |
|-------|----------|
| NumPy | [`np.array`](https://numpy.org/doc/stable/reference/generated/numpy.array.html); one `dtype`; operations on whole arrays; masks `a[a > 90]`; `&`, `\|`, `~` with brackets |
| Aggregates | [`sum`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.sum.html), [`mean`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.mean.html), [`min`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.min.html), [`max`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.max.html), [`argmax`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.argmax.html), [`np.percentile`](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html); [`std(ddof=1)`](https://numpy.org/doc/stable/reference/generated/numpy.ndarray.std.html) for the sample |
| `CASE WHEN` | [`np.where(cond, a, b)`](https://numpy.org/doc/stable/reference/generated/numpy.where.html); [`np.select([conds], [choices], default=...)`](https://numpy.org/doc/stable/reference/generated/numpy.select.html) - the first true wins |
| `NaN` | spreads in NumPy ([`np.nansum`](https://numpy.org/doc/stable/reference/generated/numpy.nansum.html)); not equal to itself; ints cannot hold it |
| Series | values + index; operations match labels (alignment); [`value_counts`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html) |
| DataFrame | columns of Series with one index; `df["a"]` a Series, `df[["a", "b"]]` a DataFrame; new columns from others |
| [`read_csv`](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html) | `sep`, `decimal`, `thousands`, `encoding`, `dtype`, `parse_dates` + `dayfirst`, `na_values`, `usecols`, `nrows` |
| [`read_excel`](https://pandas.pydata.org/docs/reference/api/pandas.read_excel.html) | `sheet_name=...`; `None` for all sheets (a dict); [`read_sas`](https://pandas.pydata.org/docs/reference/api/pandas.read_sas.html) for SAS datasets |
| First look | `shape`, [`info()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.info.html), [`head()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html), [`describe()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.describe.html), [`value_counts()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html), [`nunique()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nunique.html), [`isna().sum()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html), [`duplicated().sum()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html) |
| Types | int64, float64, str / object, bool, datetime64, category, Int64; [`astype`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.astype.html); [`to_numeric`](https://pandas.pydata.org/docs/reference/api/pandas.to_numeric.html) / [`to_datetime`](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html) with `errors="coerce"` |

## Practice
Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)).
The tasks of this lecture are **Jupyter notebooks**, in
`13-numpy-pandas-intro/practice/`. Open one and choose the kernel: **Select Kernel**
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
| 1 | `task1-numpy-arrays.ipynb` | Arrays, masks and aggregates on the outstanding amounts |
| 2 | `task2-predict-numpy.ipynb` | Predict shapes, types, `NaN`, alignment: replace each `"?"` with your prediction (`OK` / `WRONG`, never the real value) |
| 3 | `task3-where-select.ipynb` | [`np.where`](https://numpy.org/doc/stable/reference/generated/numpy.where.html) and [`np.select`](https://numpy.org/doc/stable/reference/generated/numpy.select.html) for buckets, flags and PDs |
| 4 | `task4-read-export.ipynb` | Read `loans_export.csv` with all the right options |
| 5 | `task5-profile.ipynb` | The profile of a dataset: shape, types, describe, counts, missing values |
| 6 | `task6-excel-sheets.ipynb` (Optional) | All sheets of `fx_rates.xlsx`; the monthly averages |

## Homework

1. `13-numpy-pandas-intro/homework.ipynb` (in the homework repository): **load and
   profile the export** - read `loans_export.csv` into a clean DataFrame step by
   step (snake_case names, the right types, missing values as `NaN`, no duplicate
   rows), make a profile of it, and compare its totals with `loans.csv`. Every
   check must print `OK`.
2. The practice tasks you did not finish in class.
3. Optional: create a new notebook in your Homework folder and do section 7 on
   `clients.csv` and `client_register.csv` - the notebook is the natural place for a
   first look.

## Self-study

This part is not covered in class. It is for reading at home: a simulation of the
portfolio loss with NumPy - the "modelling" side of the team's work - and a short note
on SAS files.

### Monte Carlo: the distribution of the portfolio loss

The expected loss (`PD x LGD x EAD`, summed) is one number. A risk manager also wants
the **distribution** of the loss: how bad can a year be? A simple simulation:

1. For each loan, draw a random number; the loan defaults if it is below its PD.
2. The loss of the year is the sum of `LGD x EAD` of the defaulted loans.
3. Repeat 10,000 times; look at the distribution of the 10,000 losses.

**All scenarios at once.** NumPy does all scenarios at once - a 10,000 x 400 array of random numbers:

```python run
loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")
scale = pd.read_csv("data/rating_scale.csv")

pd_of_rating = dict(zip(scale["rating"], (scale["pd_min"] + scale["pd_max"]) / 2))
rating = loans["client_id"].map(dict(zip(clients["client_id"], clients["rating"])))
pd_loan = rating.map(pd_of_rating).to_numpy()            # one PD per loan
ead = loans["outstanding"].to_numpy()
lgd = 0.45

rng = np.random.default_rng(2026)                         # a seed: the same result every run
defaults = rng.random((10_000, len(ead))) < pd_loan       # (10000, 400) True / False
losses = (defaults * (lgd * ead)).sum(axis=1)             # the loss of each scenario

print(f"expected loss (formula):    {np.sum(pd_loan * lgd * ead):>14,.2f}")
print(f"mean of the simulation:     {losses.mean():>14,.2f}")
print(f"99.9% quantile (VaR):       {np.quantile(losses, 0.999):>14,.2f}")
print(f"share of years without loss: {np.mean(losses == 0):.2%}")
```

`rng.random((10_000, len(ead)))` is a table of random numbers: one row for each
scenario, one column for each loan. `< pd_loan` compares every row with the PDs of the
loans, column by column: NumPy uses the same row of PDs for all 10,000 scenarios (this
is called *broadcasting*). `sum(axis=1)` adds up each row - the loss of one scenario.

The mean of the simulation is close to the expected loss of homework 4 (1,140,106.56) -
the formula is the mean of this distribution. The 99.9% quantile is far higher: one or
two large project finance loans that default together make a bad year. (This simple
model treats the defaults as independent; real credit portfolio models add a common
factor for the economy.)

**The scenarios as a histogram.** A histogram (charts: [lecture 15](./15-pandas-reports.md#_7-charts)):

```python run
import matplotlib.pyplot as plt

loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")
scale = pd.read_csv("data/rating_scale.csv")
pd_of_rating = dict(zip(scale["rating"], (scale["pd_min"] + scale["pd_max"]) / 2))
pd_loan = loans["client_id"].map(dict(zip(clients["client_id"], clients["rating"]))).map(pd_of_rating).to_numpy()
ead = loans["outstanding"].to_numpy()

losses = ((np.random.default_rng(2026).random((10_000, len(ead))) < pd_loan) * 0.45 * ead).sum(axis=1)
plt.hist(losses / 1e6, bins=60)
plt.xlabel("loss of the year, EUR million")
plt.ylabel("scenarios")
plt.title("Simulated portfolio loss")
plt.show()
```

**Exercises**

1. Run the simulation with LGD 0.25 and 0.60. How do the mean and the 99.9% quantile
   change? Are they proportional to the LGD?
2. Remove the 7 loans over EUR 5 million (`ead > 5e6`) and run it again. What happens
   to the 99.9% quantile - and why is that the concentration risk of homework 5?

::: details Answer
1. Both are proportional: the losses are `defaults x LGD x EAD`, so all of them scale
   with the LGD (with the same seed, exactly).
2. `keep = ead <= 5e6`, then use `pd_loan[keep]` and `ead[keep]`. The mean drops a
   little, the 99.9% quantile drops a lot: the tail of the distribution comes from the
   few very large loans - the concentration of the top 10 (47% of the portfolio,
   homework 5).
:::

### Reading SAS datasets

[`pd.read_sas`](https://pandas.pydata.org/docs/reference/api/pandas.read_sas.html) reads `.sas7bdat` (and `.xpt`) files without SAS. Points to know:

- **Encoding:** give `encoding=` (the SAS session encoding, often `latin-1` or
  `utf-8`); without it, text columns come as bytes (`b'...'`).
- **Dates:** SAS date variables with a date format arrive as `datetime64`; without a
  format, as numbers of days since 1960-01-01 - convert with
  [`pd.to_datetime(x, unit="D", origin="1960-01-01")`](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html).
- **Missing values:** `.` and the special missing values `.A` - `.Z` become `NaN`.
- **Big files:** `chunksize=` gives pieces ([lecture 12](./12-databases.md#big-tables-in-pieces), Self-study).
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

- NumPy: [the absolute basics for beginners](https://numpy.org/doc/stable/user/absolute_beginners.html)
- pandas: [10 minutes to pandas](https://pandas.pydata.org/docs/user_guide/10min.html),
  [Comparison with SAS](https://pandas.pydata.org/docs/getting_started/comparison/comparison_with_sas.html),
  [Comparison with SQL](https://pandas.pydata.org/docs/getting_started/comparison/comparison_with_sql.html),
  [`read_csv`](https://pandas.pydata.org/docs/reference/api/pandas.read_csv.html)
- pandas 3: [What's new in 3.0](https://pandas.pydata.org/docs/whatsnew/v3.0.0.html)
  (the string type and copy-on-write)
- Book: [Python for Data Analysis, 3rd edition](https://wesmckinney.com/book/) by Wes
  McKinney, the author of pandas - free online

**Next lecture:** pandas - selection with `loc` and masks, new columns with
[`np.select`](https://numpy.org/doc/stable/reference/generated/numpy.select.html) and [`pd.cut`](https://pandas.pydata.org/docs/reference/api/pandas.cut.html), [`groupby`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html) (the SQL `GROUP BY` and SAS `PROC MEANS` of
pandas), [`merge`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html) (the SQL `JOIN`), and missing values.
