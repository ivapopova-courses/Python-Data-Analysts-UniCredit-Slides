---
title: 11. Selecting and calculating
---

# 11. Selecting and calculating

<div class="lecture-meta">
  <span>Session 11</span><span>practice: <code>11-select-and-calculate/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- select rows and columns together with [`loc`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html), and rows by position with [`iloc`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iloc.html);
- avoid the traps of the row labels, of `and` / `or`, and of changing a filtered table;
- add calculated columns: amounts in EUR, shares, bands (SQL `CASE WHEN`);
- calculate totals and averages on a column, and across a row;
- sort by several columns and take the top N.

Today is a **workshop** in two parts. Each part is a short demo on this page,
then a case you solve alone in a notebook, then a discussion:

- **Part 1:** [Demo 1](#demo-1) (selecting rows and columns), then
  [Practice 1](#practice-1) (case 1, the watch list).
- **Part 2:** [Demo 2](#demo-2) (new columns, totals and sorting), then
  [Practice 2](#practice-2) (case 2, the portfolio in EUR).

From SQL and SAS to pandas - the stage 2 and 3 loans, in EUR, the largest first:

```sql
SELECT loan_id, stage,
       CASE WHEN currency = 'USD' THEN outstanding / 1.1620
            ELSE outstanding END AS outstanding_eur
FROM loans
WHERE stage IN (2, 3)
ORDER BY outstanding_eur DESC;
```

```sas
data watch;
  set loans(keep=loan_id stage currency outstanding);
  where stage in (2, 3);
  if currency = 'USD' then outstanding_eur = outstanding / 1.1620;
  else outstanding_eur = outstanding;
run;
proc sort data=watch; by descending outstanding_eur; run;
```

The same in pandas:

```python run
import numpy as np
import pandas as pd

loans = pd.read_csv("data/loans.csv")
watch = loans.loc[loans["stage"].isin([2, 3]), ["loan_id", "stage", "currency", "outstanding"]].copy()
watch["outstanding_eur"] = np.where(watch["currency"] == "USD", watch["outstanding"] / 1.1620, watch["outstanding"])
watch.sort_values("outstanding_eur", ascending=False).head()
```

Each line has one job: `loc` is the `WHERE` and the `KEEP=`, `np.where` is the
`CASE WHEN`, `sort_values` is the `ORDER BY`. Today we take them one by one.

::: info The examples are notebook cells
As in [lecture 9](./09-numpy-pandas-intro.md#work-with-pandas-in-a-jupyter-notebook),
each example is written like a cell of a Jupyter notebook: it shows the value of its
last line, and it reads its file again because it starts from zero.
:::

## 1. Demo 1: selecting rows and columns {#demo-1}

**Part 1 of the session.** A short demo (about 25 min), then you solve
[case 1](#practice-1) alone.

### 1.1. `loc`: rows and columns together {#loc-rows-and-columns-together}

::: tip Already done in session 10
A **mask** (a Series of `True` / `False`) selects rows: `loans[loans["stage"] == 3]`;
several conditions with `&`, `|`, `~`; [`isin`](https://pandas.pydata.org/docs/reference/api/pandas.Series.isin.html) for SQL `IN`, `between`, `str.startswith`:
[lecture 10, section 5.2](./10-reading-and-exploring-data.md#rows-a-mask-is-the-where).
A list of names selects columns: [lecture 9, section 4.2](./09-numpy-pandas-intro.md#columns).
:::

[`loc[rows, columns]`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.loc.html) does both in one step: the mask for the rows, before the
comma; the list of columns after it. It is SQL `SELECT cols FROM loans WHERE ...`,
and SAS `KEEP=` with `WHERE`. The loans of stage 2 or 3, four columns:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans.loc[loans["stage"].isin([2, 3]), ["loan_id", "product", "currency", "outstanding"]].head()
```

Step by step, with three columns: `loans["stage"].isin([2, 3])` gives a mask,
`True` where the stage is 2 or 3. `loc` keeps the rows with `True` and the
columns in the list. The rows keep their labels (1, 2, 7, ...): more on this in
[section 1.4](#the-labels-stay-after-a-filter).

![loans.loc with a mask and a list of columns: isin gives True where the stage is 2 or 3; loc keeps those rows and the three listed columns; the rows keep their labels 1, 2, 7, 11](/diagrams/pandas-loc-isin.svg){.diagram width=820 height=490}

### 1.2. One row, one value: `loc` with a label {#one-row-one-value}

Every row has a **label**, its index ([lecture 9, section 4.4](./09-numpy-pandas-intro.md#the-index)): by default
`0, 1, 2, ...`. `loc` with a label and a column name gives one value - the cell
in that row and that column:

```python run
loans = pd.read_csv("data/loans.csv")
loans.loc[5, "outstanding"]                 # the row with the label 5, one column
```

`loans.loc[5]` alone gives the whole row, as a Series.

### 1.3. `iloc`: by position {#iloc-by-position}

[`iloc`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.iloc.html) ("integer location") counts the **positions**, from 0, like a list - the end is
not included. The first 5 rows and the first 3 columns, like SAS `OBS=5` with
the first three variables:

```python run
loans = pd.read_csv("data/loans.csv")
loans.iloc[:5, :3]                          # positions 0 - 4, columns 0 - 2
```

`iloc[-1]` is the last row, as in a list. Use `iloc` only when the position
itself matters (the first row, the last 5); for everything else, `loc` with masks
and names.

### 1.4. The trap: the labels stay after a filter {#the-labels-stay-after-a-filter}

A filter keeps the labels of the rows it keeps. The watch list starts with the
labels `1, 2, 7`, not `0, 1, 2`:

```python run
loans = pd.read_csv("data/loans.csv")
watch = loans.loc[loans["stage"].isin([2, 3]), ["loan_id", "stage", "outstanding"]]
watch.head(3)
```

So `loc[2]` (the label 2) and `iloc[2]` (the third row) are **different** rows
now. [`reset_index(drop=True)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.reset_index.html) numbers the rows again from 0, and drops the old labels:

```python run
loans = pd.read_csv("data/loans.csv")
watch = loans.loc[loans["stage"].isin([2, 3]), ["loan_id", "stage", "outstanding"]]
watch.reset_index(drop=True).head(3)
```

The old labels `1, 2, 7` are gone: the rows are `0, 1, 2` again.

Without `drop=True`, the old labels are not lost. The default is `drop=False`:
the old labels move into a new first column, `index`, and the rows are
numbered again from 0:

```python run
loans = pd.read_csv("data/loans.csv")
watch = loans.loc[loans["stage"].isin([2, 3]), ["loan_id", "stage", "outstanding"]]
watch.reset_index().head(3)
```

Which one to use:

- `reset_index()` (`drop=False`): when you need the old label later, for
  example to find the same row in `loans` with `loans.loc[7]`.
- `reset_index(drop=True)`: when the old labels mean nothing to you. This is
  the usual case after a filter.

`reset_index()` does not change `watch` - it gives a new table. To keep the
result, assign it: `watch = watch.reset_index(drop=True)`.

A sort keeps the labels too. `sort_values("outstanding", ascending=False)`
puts the rows in order by `outstanding`, the largest first (SQL `ORDER BY
outstanding DESC`; more in [2.6](#sorting-sort-values-and-the-top-n)). After it
the labels are in a new order, not `0, 1, 2`:

```python run
loans = pd.read_csv("data/loans.csv")
watch = loans.loc[loans["stage"].isin([2, 3]), ["loan_id", "stage", "outstanding"]]
watch.sort_values("outstanding", ascending=False).head(3)
```

The first row has the label 350, not 0.

### 1.5. The trap: `and`, `or` and the brackets {#and-or-and-the-brackets}

Python's `and` / `or` work on **one** `True` or `False`. A mask has 400 of them,
so pandas stops with an error:

```python run
loans = pd.read_csv("data/loans.csv")
loans.loc[(loans["stage"] >= 2) and (loans["currency"] == "EUR"), "loan_id"]
```

On masks, use `&` (and), `|` (or), `~` (not), with **each condition in brackets**:
`(loans["stage"] >= 2) & (loans["currency"] == "EUR")`. Without the brackets,
`&` is done before `>=` and `==`, and you get another error. The rule is in
[lecture 10, section 5.2](./10-reading-and-exploring-data.md#rows-a-mask-is-the-where).

### 1.6. Change a filtered table: `.copy()`, or one `loc` {#change-a-filtered-table}

In SQL and SAS a filter always makes a new table: you change it, and the
original stays as it was. In pandas this is not always sure: a filtered part of a
table can still be linked to the original. Then a change in the part can also
change the original, or pandas shows a warning (`SettingWithCopyWarning`),
because it does not know what you want.
[`.copy()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.copy.html)
solves this: it makes a new, separate table, like `CREATE TABLE ... AS SELECT` in
SQL. Use it when you keep a part of a table to change it later:

```python run
loans = pd.read_csv("data/loans.csv")
marked = loans.loc[loans["stage"].isin([2, 3])].copy()
marked["on_watch"] = True

print(marked.columns.to_list()[-3:])
print(loans.columns.to_list()[-3:])
```

To change rows **of the original** table - SQL `UPDATE loans SET ... WHERE ...` -
use **one** `loc`, with the mask and the column:

```python run
loans = pd.read_csv("data/loans.csv")
loans["on_watch"] = False
loans.loc[loans["stage"].isin([2, 3]), "on_watch"] = True
loans["on_watch"].sum()                      # 77 rows changed
```

::: danger Two brackets in a row change nothing
`loans[loans["stage"].isin([2, 3])]["on_watch"] = True` changes a temporary table, and
`loans` stays as it was. pandas 2.2 warns with `SettingWithCopyWarning`; pandas 3
(the site) warns with `ChainedAssignmentError`. `.copy()` and one `loc` work
the same in both versions.
:::

## Practice 1: case 1, the watch list {#practice-1}

Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)).
The cases are **Jupyter notebooks** in `11-select-and-calculate/practice/`. Choose
the kernel: **Select Kernel** (top right) > **Python Environments** > the `.venv` of
the repository, and run the **Setup** cell first.

Each case is one process in steps. Each step has its description, a cell for
**your code** (replace each `None`) and a **check** cell (`OK`, `FAIL` or `TODO`).

**Case 1** - `case1-watch-list.ipynb`, **40 min**: the watch list for the risk
committee. The loans of stage 2 or 3 with one `loc`; how many and how much in
EUR; rows with `iloc` and `loc`; a marked copy; the reconciliation with the whole
portfolio (6 steps).

Then we discuss the errors and the different solutions (about 10 min).

## 2. Demo 2: new columns, totals and sorting {#demo-2}

**Part 2 of the session.** A short demo (about 25 min), then you solve
[case 2](#practice-2) alone.

### 2.1. A column from other columns {#a-column-from-other-columns}

::: tip Already done in session 9
A new column from a formula on other columns, `drop`, `rename`:
[lecture 9, section 4.2](./09-numpy-pandas-intro.md#columns).
:::

The share of each loan that is already repaid, rounded to 4 digits - SAS
`repaid_share = round(1 - outstanding / amount, 0.0001);`:

```python run
loans = pd.read_csv("data/loans.csv")
loans["repaid_share"] = (1 - loans["outstanding"] / loans["amount"]).round(4)
loans[["loan_id", "amount", "outstanding", "repaid_share"]].head(3)
```

### 2.2. Two currencies: `np.where` {#two-currencies-np-where}

**The trap.** `loans["outstanding"].sum()` adds EUR and USD as if they were the
same money. The USD part, on its own:

```python run
loans = pd.read_csv("data/loans.csv")
loans.loc[loans["currency"] == "USD", "outstanding"].sum().round(2)    # in USD, not EUR
```

Convert first, then add. With the rate of 30.09, 1.1620 USD for 1 EUR, a USD
amount in EUR is `amount / 1.1620`. [`np.where`](https://numpy.org/doc/stable/reference/generated/numpy.where.html) is `CASE WHEN` with two branches
(tip: [lecture 9, section 2.8](./09-numpy-pandas-intro.md#np-where-case-when-with-two-branches)):

```python run
import numpy as np

USD_PER_EUR = 1.1620                         # one place to change the rate
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / USD_PER_EUR, loans["outstanding"]).round(2)
loans["outstanding_eur"].sum().round(2)     # the total in EUR
```

### 2.3. Bands: `np.select` {#bands-np-select}

The days-past-due bands 0 / 1-30 / 31-90 / 90+, as SQL `CASE WHEN` with several
`WHEN`s. [`np.select`](https://numpy.org/doc/stable/reference/generated/numpy.select.html) takes the list of conditions, the list of choices, and the
`default` for the rows that meet no condition:

```python run
import numpy as np

loans = pd.read_csv("data/loans.csv")
dpd = loans["days_past_due"]
loans["dpd_band"] = np.select([dpd == 0, dpd <= 30, dpd <= 90], ["0", "1-30", "31-90"], default="90+")
loans["dpd_band"].value_counts()
```

**The trap: the order.** As in SQL, the **first** true condition wins. `0`
also meets `dpd <= 90`, so with the widest condition first, almost everything
falls into `31-90`:

```python run
import numpy as np

loans = pd.read_csv("data/loans.csv")
dpd = loans["days_past_due"]
wrong = np.select([dpd <= 90, dpd <= 30, dpd == 0], ["31-90", "1-30", "0"], default="90+")
pd.Series(wrong).value_counts()
```

Without `default`, the rows that meet no condition get `0` - with text choices,
NumPy stops with a `TypeError`. Always give the `default` (SQL `ELSE`).


### 2.4. Totals on a column {#totals-on-a-column}

`sum`, `mean`, `min`, `max`, `count` on a column give one number - SQL aggregates
without `GROUP BY`, `PROC MEANS` without `CLASS`. [`agg`](https://pandas.pydata.org/docs/reference/api/pandas.Series.agg.html) with a list gives several at
once:

```python run
loans = pd.read_csv("data/loans.csv")
loans["interest_rate"].agg(["count", "sum", "mean", "min", "max"])
```

`count` counts the values that are not missing; `len(loans)` counts all rows.

The same totals on `outstanding`. Now the numbers look strange:

```python run
loans = pd.read_csv("data/loans.csv")
loans["outstanding"].agg(["count", "sum", "mean", "min", "max"])
```

`1.313707e+08` is the **scientific notation**: `e+08` means "times 10 to the
power 8", so `1.313707e+08` = 1.313707 x 100,000,000 = 131,370,700. pandas
switches to it by itself when the numbers are too long to show (here the sum,
131 million, with its decimals). The numbers are right; only the way they are shown
is hard to read.

::: tip No more `1.3e+08`
One line at the top of your notebook shows all floats with a thousands separator
and 2 decimals:

```python
pd.options.display.float_format = "{:,.2f}".format
```

With it, the same totals show as:

```text
count           400.00
sum     131,370,708.60
mean        328,426.77
min             105.66
max       8,999,760.03
Name: outstanding, dtype: float64
```

It changes only how numbers are shown, not the numbers.
:::

### 2.5. Across a row: `axis=1` {#across-a-row-axis-1}

The methods from 2.4, such as `sum`, `mean`, `min` and `max`, can also work
**across** a row: with `axis=1` they take the values of several columns in the
same row and give one result for each row.

A small example first: three loans and what each one paid in January and
February (EUR). The totals of `sum()` are in the last row; the totals of
`sum(axis=1)` in the last column:

| | jan | feb | `sum(axis=1)` |
|---|---|---|---|
| L1 | 100 | 10 | **110** |
| L2 | 200 | 20 | **220** |
| L3 | 300 | 30 | **330** |
| `sum()` | **600** | **60** | |

- `sum()`, the same as `sum(axis=0)`, goes **down** each column: one total for each
  column (SQL: `SUM(jan)`, `SUM(feb)`).
- `sum(axis=1)` goes **across** each row: one total for each row, that is for each
  loan (SQL: `jan + feb`).

```python run
paid = pd.DataFrame({"jan": [100, 200, 300], "feb": [10, 20, 30]},
                    index=["L1", "L2", "L3"])
print(paid.sum())            # down each column: jan 600, feb 60
paid.sum(axis=1)             # across each row: L1 110, L2 220, L3 330
```

Now on the loan portfolio: for each loan, the outstanding plus one year of
interest:

```python run
loans = pd.read_csv("data/loans.csv")
loans["yearly_interest"] = (loans["outstanding"] * loans["interest_rate"] / 100).round(2)
loans["owed_in_a_year"] = loans[["outstanding", "yearly_interest"]].sum(axis=1)
loans[["loan_id", "outstanding", "yearly_interest", "owed_in_a_year"]].head(3)
```

SAS: `sum(of outstanding yearly_interest)` in a DATA step.

### 2.6. Sorting: `sort_values` and the top N {#sorting-sort-values-and-the-top-n}

A report is easier to read when its rows are in a useful order: the largest
loans first, or the loans of each stage together. [`sort_values`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html) puts the
**rows** of a table in order by the values of one or more columns - SQL
`ORDER BY`, SAS `PROC SORT`.

A small example first: a table of four loans, in the order they were read.

| label | loan_id | stage | outstanding |
|---|---|---|---|
| 0 | L1 | 2 | 500 |
| 1 | L2 | 1 | 3000 |
| 2 | L3 | 2 | 1200 |
| 3 | L4 | 1 | 800 |

We sort this table in three ways. Each code block makes the table again, so
that every sort starts from the same order.

**1. By one column, from the smallest.** Give the name of the column. The
default order is ascending: from the smallest value to the largest (for text:
from A to Z). Here L1 (500) comes first and L2 (3000) last. SQL
`ORDER BY outstanding`; SAS `PROC SORT; BY outstanding;`.

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4"],
                      "stage": [2, 1, 2, 1],
                      "outstanding": [500, 3000, 1200, 800]})
small.sort_values("outstanding")
```

**2. By one column, from the largest.** Add `ascending=False`: the order is
turned around, from the largest value to the smallest. Now L2 (3000) comes
first and L1 (500) last. SQL `ORDER BY outstanding DESC`; SAS
`PROC SORT; BY DESCENDING outstanding;`.

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4"],
                      "stage": [2, 1, 2, 1],
                      "outstanding": [500, 3000, 1200, 800]})
small.sort_values("outstanding", ascending=False)
```

**3. By several columns.** Give a list of columns. The rows are sorted by the
first column, `stage`. When two rows have the same `stage`, the second column,
`outstanding`, decides which one comes first. `ascending` can be a list too:
one direction for each column, in the same order. Here `[True, False]` means
`stage` from the smallest and `outstanding` from the largest. So the loans of
stage 1 come first (L2 with 3000, then L4 with 800), then the loans of stage 2
(L3 with 1200, then L1 with 500). SQL `ORDER BY stage, outstanding DESC`; SAS
`PROC SORT; BY stage DESCENDING outstanding;`.

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4"],
                      "stage": [2, 1, 2, 1],
                      "outstanding": [500, 3000, 1200, 800]})
small.sort_values(["stage", "outstanding"], ascending=[True, False])
```

Two things to notice:

- Each row keeps its label. After sort 3 the labels on the left are
  `1, 3, 2, 0`, not `0, 1, 2, 3` - the same as after a filter
  ([1.4](#the-labels-stay-after-a-filter)).
- `sort_values` does not change `small`: it gives a **new**, sorted table. In
  SAS, `PROC SORT` without `OUT=` changes the data set itself; `sort_values`
  works like `PROC SORT` with `OUT=`. To keep the sorted table, assign it to a
  name: `small = small.sort_values("outstanding")`.

Now the same on the loan portfolio: the loans by stage, and in each stage the
largest loans first. `head()` shows the first 5 rows:

```python run
loans = pd.read_csv("data/loans.csv")
ordered = loans.sort_values(["stage", "outstanding"], ascending=[True, False])
ordered[["loan_id", "stage", "outstanding"]].head()
```

**The top N.** To get the N largest loans, sort from the largest, then take the
first N rows with [`head(n)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html). SQL: `ORDER BY outstanding DESC FETCH FIRST 5 ROWS
ONLY`; SAS: `PROC SORT; BY DESCENDING outstanding;`, then `OBS=5`. The 5
largest loans of stage 3:

```python run
loans = pd.read_csv("data/loans.csv")
stage3 = loans.loc[loans["stage"] == 3, ["loan_id", "product", "outstanding"]]
stage3.sort_values("outstanding", ascending=False).head(5)
```

## Practice 2: case 2, the portfolio in EUR {#practice-2}

**Case 2** - `case2-portfolio-in-eur.ipynb` (in the same folder as case 1),
**42 min**: the portfolio in EUR. The amounts converted, the share repaid, the
DPD bands, the totals and the average rate, the 10 largest problem loans, the
reconciliation of the bands (7 steps).

Then we discuss the errors and the different solutions (about 10 min).

## 3. Summary

| Topic | Remember |
|-------|----------|
| `loc` | `loans.loc[mask, ["a", "b"]]` = `SELECT a, b ... WHERE`; `loc[label, "col"]` one value |
| `iloc` | by position, from 0, the end not included; `iloc[-1]` the last row |
| Labels | a filter or a sort keeps them: `loc[2]` is not `iloc[2]`; [`reset_index(drop=True)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.reset_index.html) |
| Masks | `&`, `\|`, `~`, each condition in brackets - never `and` / `or` |
| Change a table | `.copy()` first, or one `loc[mask, "col"] = value`; never `df[mask]["col"] = ...` |
| New columns | formulas; [`np.where`](https://numpy.org/doc/stable/reference/generated/numpy.where.html) for two branches; [`np.select`](https://numpy.org/doc/stable/reference/generated/numpy.select.html) with `default` - the first true wins |
| Currencies | convert first, then add |
| Totals | `sum`, `mean`, `min`, `max`, `count`; [`agg([...])`](https://pandas.pydata.org/docs/reference/api/pandas.Series.agg.html); `axis=1` across a row |
| Sorting | [`sort_values([...], ascending=[...])`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html); the top N = sort + `head(n)` |

## Homework

1. `11-select-and-calculate/homework.ipynb` (in the homework repository): **the
   month-end report** - the process of case 2, alone, on
   `data/balances_monthly.csv`: the last month end, the amounts in EUR, the DPD
   bands, the totals and the average days past due, the top 10, and the
   reconciliation with the whole month. Every check must print `OK`.
2. The steps of the cases you did not finish in class.
