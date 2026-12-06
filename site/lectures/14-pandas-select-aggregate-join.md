---
title: "14. pandas: selection, aggregation, joins"
---

# 14. pandas: selection, aggregation, joins

<div class="lecture-meta">
  <span>Sessions 10 - 11 (section 7: session 16)</span><span>practice: <code>14-pandas-select-aggregate-join/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- select rows and columns with masks, `loc`, `iloc` and [`query`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.query.html) - the SQL `WHERE` of
  pandas;
- add new columns: formulas, SQL `CASE WHEN` with [`np.select`](https://numpy.org/doc/stable/reference/generated/numpy.select.html), bands with [`pd.cut`](https://pandas.pydata.org/docs/reference/api/pandas.cut.html),
  codes with [`map`](https://pandas.pydata.org/docs/reference/api/pandas.Series.map.html);
- sort and take the top N;
- group and aggregate with [`groupby`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html) and [`agg`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.agg.html) - SQL `GROUP BY` and SAS `PROC MEANS`;
- join tables with [`merge`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html) and stack them with [`concat`](https://pandas.pydata.org/docs/reference/api/pandas.concat.html) - SQL `JOIN`, SAS `MERGE` and
  `SET`;
- handle missing values in all of these;
- read the result of an SQL query straight into a DataFrame, with pandas and
  SQLAlchemy.

From SQL to pandas - one query, two ways:

```sql
SELECT c.segment, l.stage,
       COUNT(*)           AS loans,
       SUM(l.outstanding) AS outstanding
FROM loans l
JOIN clients c ON c.client_id = l.client_id
WHERE l.currency = 'EUR'
GROUP BY c.segment, l.stage
HAVING SUM(l.outstanding) > 1000000
ORDER BY outstanding DESC;
```

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")

result = (
    loans[loans["currency"] == "EUR"]                         # WHERE
    .merge(clients, on="client_id")                           # JOIN
    .groupby(["segment", "stage"], as_index=False)            # GROUP BY
    .agg(loans=("loan_id", "count"), outstanding=("outstanding", "sum"))
)
result = result[result["outstanding"] > 1_000_000]            # HAVING
result.sort_values("outstanding", ascending=False)            # ORDER BY
```

Every clause has its own tool, and the tools can be chained. Today we take them one by
one.

::: info The examples are notebook cells
As in [lecture 13](./13-numpy-pandas-intro.md#work-with-pandas-in-a-jupyter-notebook),
each example is written like a cell of a Jupyter notebook: it shows the value of its
last line, without `print`, and it reads its file again because it starts from zero.
:::

## 1. Selecting rows and columns

### 1.1. Columns: `KEEP` and `DROP` {#columns-keep-and-drop}

You know `df["col"]` (a Series) and `df[["a", "b"]]` (a DataFrame) from [lecture 13](./13-numpy-pandas-intro.md#columns).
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

### 1.2. Rows: a mask is the `WHERE` {#rows-a-mask-is-the-where}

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
the rule of [lecture 13](./13-numpy-pandas-intro.md). The number of rows that meet all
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

### 1.3. `loc`: rows and columns by label {#loc-rows-and-columns-by-label}

`loc[rows, columns]` selects both at once. The rows can be a mask, the columns a list:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans.loc[loans["stage"] == 3, ["loan_id", "client_id", "outstanding"]].head()
```

**Rows by label.** With an index of ids ([lecture 13](./13-numpy-pandas-intro.md#the-index)), `loc` takes the labels - like a lookup in a
dictionary. One label gives one row, as a Series:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv").set_index("loan_id")
loans.loc["L000002"]                                   # one row: a Series
```

A label and a column give one value:

```python run
loans = pd.read_csv("data/loans.csv").set_index("loan_id")
loans.loc["L000002", "outstanding"]                    # one value
```

Two lists give a smaller table - these rows and these columns:

```python run
loans = pd.read_csv("data/loans.csv").set_index("loan_id")
loans.loc[["L000001", "L000003"], ["product", "outstanding"]]
```

A range of labels, with `:`, includes **both** ends:

```python run
loans = pd.read_csv("data/loans.csv").set_index("loan_id")
loans.loc["L000001":"L000004", "stage"]                # a range of labels: BOTH ends included
```

### 1.4. `iloc`: by position {#iloc-by-position}

`iloc` counts positions from 0, like a list - the end is **not** included. `iloc[0]`
is the first row:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans.iloc[0]                    # the first row
```

Ranges of rows and columns, like SAS `FIRSTOBS=` / `OBS=`:

```python run
loans = pd.read_csv("data/loans.csv")
loans.iloc[:3, :4]               # rows 0 - 2, columns 0 - 3 (FIRSTOBS / OBS)
```

`-1` counts from the end, as in a list:

```python run
loans = pd.read_csv("data/loans.csv")
loans.iloc[-1]["loan_id"]        # the last row
```

::: warning `loc` includes the end, `iloc` does not
`loc["L000001":"L000004"]` has 4 rows (labels, both ends); `iloc[0:4]` has 4 rows too
(positions 0, 1, 2, 3). Use `loc` with names and masks, `iloc` only when the position
itself matters (the first row, the last 5).
:::

### 1.5. `query`: the `WHERE` as text {#query-the-where-as-text}

[`query`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.query.html) takes the condition as a string - shorter, and close to SQL. `@name` uses a
Python variable (like `&macro_var` in SAS). The number of EUR loans of stage 3:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
len(loans.query("stage == 3 and currency == 'EUR'"))
```

`@limit` takes the value of the variable `limit`:

```python run
loans = pd.read_csv("data/loans.csv")
limit = 1_000_000
loans.query("outstanding > @limit and product in ['investment', 'project_finance']")[["loan_id", "product", "outstanding"]].head()
```

`and`, `or`, `not` and `in` are allowed inside [`query`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.query.html). Column names with spaces go
in backticks: `` query("`Days past due` > 90") ``.

### 1.6. Change a filtered table: make a copy {#change-a-filtered-table-make-a-copy}

A filtered DataFrame is a new table. If you want to change it, say so with [`.copy()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.copy.html):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
late = loans[loans["days_past_due"] > 30].copy()     # a separate table
late["flag"] = "late"
late[["loan_id", "flag"]].head(3)
```

The original table did not get the new column:

```python run
loans = pd.read_csv("data/loans.csv")
late = loans[loans["days_past_due"] > 30].copy()
late["flag"] = "late"
"flag" in loans.columns                       # the original did not change
```

Without [`.copy()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.copy.html), pandas 2.2 shows a `SettingWithCopyWarning` (it cannot know if you
wanted to change `loans` too). pandas 3 has **copy-on-write**: a filtered table always
behaves as a copy, and the warning is gone - [`.copy()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.copy.html) is still clear, and works in
both.

**Change the original.** To change rows **of the original**, use one `loc` with the mask and the column:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans["watch"] = "no"
loans.loc[loans["days_past_due"] > 30, "watch"] = "yes"     # UPDATE loans SET watch = 'yes' WHERE ...
loans["watch"].value_counts()
```

::: danger Two brackets in a row do not change the table
`loans[loans["days_past_due"] > 90]["stage"] = 3` changes a temporary copy and is
lost (pandas 3 warns with `ChainedAssignmentError`). Always one `loc[mask, column]`.
:::

::: tip Try it
Select the USD and GBP loans of stage 2 or 3 with a mask, then with [`query`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.query.html). Do you
get the same number of rows? What is their total outstanding?
:::

## 2. New columns

### 2.1. From other columns {#from-other-columns}

A formula on columns works on all rows - the derived column of a SAS DATA step:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans["repaid"] = loans["amount"] - loans["outstanding"]
loans["repaid_pct"] = (loans["repaid"] / loans["amount"] * 100).round(1)
loans["yearly_interest"] = loans["outstanding"] * loans["interest_rate"] / 100
loans[["loan_id", "amount", "outstanding", "repaid_pct", "yearly_interest"]].head(3)
```

**A new DataFrame instead.** [`assign`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.assign.html) does the same, but returns a new DataFrame - handy in a chain (and the
original stays as it was):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
small = loans[["loan_id", "amount", "outstanding"]].assign(
    repaid=lambda d: d["amount"] - d["outstanding"],
    in_thousands=lambda d: (d["outstanding"] / 1000).round(1),
)
small.head(3)
```

`lambda d:` gets the DataFrame at that step of the chain ([session 4](./04-functions.md#_10-lambda): a small
function without a name).

`loans` still has its own columns, and no new ones. `columns.size` is the number of
columns - of `loans`, then of `small`:

```python run
loans = pd.read_csv("data/loans.csv")
small = loans[["loan_id", "amount", "outstanding"]].assign(
    repaid=lambda d: d["amount"] - d["outstanding"],
    in_thousands=lambda d: (d["outstanding"] / 1000).round(1),
)
loans.columns.size, small.columns.size
```

### 2.2. `CASE WHEN`: `np.where` and `np.select` {#case-when-np-where-and-np-select}

The tools of [lecture 13](./13-numpy-pandas-intro.md) work on columns too. `np.where`
has two branches - here 1 for a defaulted loan, else 0. The sum is the number of
defaulted loans:

```python run
import numpy as np
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans["is_default"] = np.where(loans["days_past_due"] > 90, 1, 0)
loans["is_default"].sum()
```

`np.select` has many branches, like `CASE WHEN` with several `WHEN`s:

```python run
loans = pd.read_csv("data/loans.csv")
loans["size"] = np.select(
    [loans["outstanding"] >= 1_000_000, loans["outstanding"] >= 100_000],
    ["large", "medium"],
    default="small",
)
loans["size"].value_counts()
```

### 2.3. Bands: `pd.cut` {#bands-pd-cut}

[`pd.cut`](https://pandas.pydata.org/docs/reference/api/pandas.cut.html) puts numbers into intervals - the DPD buckets of homework 2, or a format
with ranges (`PROC FORMAT; VALUE dpd 0='current' 1-30='1-30' ...`):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans["dpd_bucket"] = pd.cut(
    loans["days_past_due"],
    bins=[-1, 0, 30, 60, 90, float("inf")],
    labels=["current", "1-30", "31-60", "61-90", "90+"],
)
loans[["days_past_due", "dpd_bucket"]].head()
```

How many loans are in each band - `sort=False` keeps the order of the labels:

```python run
loans = pd.read_csv("data/loans.csv")
loans["dpd_bucket"] = pd.cut(
    loans["days_past_due"],
    bins=[-1, 0, 30, 60, 90, float("inf")],
    labels=["current", "1-30", "31-60", "61-90", "90+"],
)
loans["dpd_bucket"].value_counts(sort=False)
```

The empty band `61-90` is still listed (with 0): the labels are fixed in advance, like
the values of a format.

**The edges of the bins.** The bins are `(a, b]`: open on the left, closed on the right - `(0, 30]` is 1 - 30.
That is why the first edge is `-1`: `(-1, 0]` holds the 0. `right=False` turns them
into `[a, b)`:

```python run
import pandas as pd

amounts = pd.Series([0, 50_000, 99_999.99, 100_000, 2_500_000])
pd.cut(amounts, bins=[0, 100_000, 1_000_000, float("inf")], right=False,
       labels=["< 100k", "100k - 1m", "1m +"])
```

The result is a **category** column ([lecture 13](./13-numpy-pandas-intro.md)): the labels keep their order (not
alphabetical), which is right for a report.

### 2.4. Codes and descriptions: `map` {#codes-and-descriptions-map}

[`map`](https://pandas.pydata.org/docs/reference/api/pandas.Series.map.html) with a dictionary replaces each value by its description - `PUT(code, $fmt.)`
with a SAS format, or the dictionary lookup of [session 6](./06-dictionaries.md#_5-lookup-tables-and-nomenclatures):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
product_group = {"mortgage": "secured", "investment": "secured", "project_finance": "secured",
                 "consumer": "unsecured", "credit_card": "unsecured", "overdraft": "unsecured"}
loans["group"] = loans["product"].map(product_group)
loans["group"].value_counts(dropna=False)     # working_capital is not in the dict: NaN
```

**A missing code.** A value that is not a key gives `NaN` - check for it, like the "unknown code" of a
nomenclature ([lecture 11](./11-oop-nomenclatures.md), later in the course). The lookup can come from a table: a Series with the codes
as its index:

```python run
import pandas as pd

clients = pd.read_csv("data/clients.csv")
scale = pd.read_csv("data/rating_scale.csv")
grade_of = scale.set_index("rating")["grade"]          # rating -> grade
clients["grade"] = clients["rating"].map(grade_of)
clients[["client_id", "rating", "grade"]].head()
```

### 2.5. Text and dates in a column {#text-and-dates-in-a-column}

The [`.str`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.html) methods of [lecture 7](./07-text-and-regex.md) and the [`.dt`](https://pandas.pydata.org/docs/reference/api/pandas.Series.dt.html) date parts work on a whole column:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv", parse_dates=["start_date", "maturity_date"])
loans["product_name"] = loans["product"].str.replace("_", " ").str.title()
loans["start_year"] = loans["start_date"].dt.year
loans["years"] = ((loans["maturity_date"] - loans["start_date"]).dt.days / 365.25).round(1)
loans[["product_name", "start_year", "years"]].head()
```

### 2.6. `apply`: the last resort {#apply-the-last-resort}

[`apply(func, axis=1)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.apply.html) calls a Python function for every row - easy to write, but it
is a hidden loop:

```python run
import time
import numpy as np
import pandas as pd

loans = pd.read_csv("data/loans.csv")
big = pd.concat([loans] * 100, ignore_index=True)        # 40,000 rows

start = time.perf_counter()
slow = big.apply(lambda row: "late" if row["days_past_due"] > 30 else "ok", axis=1)
middle = time.perf_counter()
fast = np.where(big["days_past_due"] > 30, "late", "ok")
end = time.perf_counter()

print(f"apply: {middle - start:.3f} s, np.where: {end - middle:.4f} s")
```

Both ways give the same column - `all()` is `True` when every row is equal:

```python run
loans = pd.read_csv("data/loans.csv")
big = pd.concat([loans] * 100, ignore_index=True)        # 40,000 rows

slow = big.apply(lambda row: "late" if row["days_past_due"] > 30 else "ok", axis=1)
fast = np.where(big["days_past_due"] > 30, "late", "ok")
(slow == fast).all()
```

Look for a column operation first ([`np.where`](https://numpy.org/doc/stable/reference/generated/numpy.where.html), [`np.select`](https://numpy.org/doc/stable/reference/generated/numpy.select.html), [`pd.cut`](https://pandas.pydata.org/docs/reference/api/pandas.cut.html), [`map`](https://pandas.pydata.org/docs/reference/api/pandas.Series.map.html), [`.str`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.html),
[`.dt`](https://pandas.pydata.org/docs/reference/api/pandas.Series.dt.html)); [`apply`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.apply.html) only when the rule really needs Python code per row.

::: tip Try it
Add a column `pd_band` to `clients.csv` with [`pd.cut`](https://pandas.pydata.org/docs/reference/api/pandas.cut.html) on the rating: 1 - 3 "low",
4 - 6 "medium", 7 - 9 "high", 10 "default". How many clients are in each band?
:::

## 3. Sorting and the top N

[`sort_values`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html) with several columns and directions - SQL `ORDER BY a, b DESC`:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
ordered = loans.sort_values(["stage", "outstanding"], ascending=[False, False])
ordered[["loan_id", "stage", "outstanding"]].head()
```

**Only the largest.** The top N without sorting everything: [`nlargest`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nlargest.html) / [`nsmallest`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nsmallest.html):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans.nlargest(5, "outstanding")[["loan_id", "client_id", "product", "outstanding"]]
```

**The rank.** [`rank`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.rank.html) gives the place of every row - SAS `PROC RANK`, or SQL `RANK() OVER (ORDER BY ...)`:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans["size_rank"] = loans["outstanding"].rank(ascending=False, method="min").astype(int)
loans.sort_values("size_rank")[["loan_id", "outstanding", "size_rank"]].head(3)
```

After a sort, the index keeps the old row numbers. [`reset_index(drop=True)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.reset_index.html) numbers
the rows again from 0 - do it when the old numbers mean nothing.

**Missing values in a sort.** Missing values go **last** in pandas (SAS sorts its `.` first). The
last 3 rows after the sort:

```python run
import pandas as pd

export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
export.sort_values("Outstanding")[["Loan ID", "Outstanding"]].tail(3)
```

`na_position="first"` puts them first, as in SAS:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
export.sort_values("Outstanding", na_position="first")[["Loan ID", "Outstanding"]].head(3)
```

::: details Check yourself: what is the difference between `sort_values("outstanding").head(5)` and `nlargest(5, "outstanding")`?
[`sort_values`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html) sorts ascending by default, so [`.head(5)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html) gives the 5 **smallest**.
[`nlargest(5, ...)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nlargest.html) gives the 5 largest, largest first - the same as
[`sort_values("outstanding", ascending=False).head(5)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html).
:::

## 4. `groupby`: GROUP BY and PROC MEANS

### 4.1. One key, one value {#one-key-one-value}

[`groupby`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html) splits the table into groups, applies a function to each, and combines the
results - split, apply, combine:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans.groupby("stage")["outstanding"].sum()
```

**Totals per stage.** The totals per stage (`110184825.28`, `16884527.04`, `4301356.28`) - in one
line. The result is a Series with the groups as its index. Compare with the sum by
group by hand, with a dictionary:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")

totals = {}                                   # session 6: GROUP BY by hand
for stage, amount in zip(loans["stage"], loans["outstanding"]):
    totals[stage] = totals.get(stage, 0) + amount

{k: round(v, 2) for k, v in sorted(totals.items())}
```

The pandas result as a dictionary (`to_dict()`) - the same numbers:

```python run
loans = pd.read_csv("data/loans.csv")
by_pandas = loans.groupby("stage")["outstanding"].sum()
by_pandas.round(2).to_dict()
```

### 4.2. Several statistics: `agg` {#several-statistics-agg}

A list of functions - SAS `PROC MEANS N SUM MEAN MAX`:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans.groupby("product")["outstanding"].agg(["count", "sum", "mean", "max"]).round(2)
```

**Named aggregation** gives every result column its name - SQL `COUNT(*) AS loans`:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans.groupby("product").agg(
    loans=("loan_id", "count"),
    outstanding=("outstanding", "sum"),
    avg_rate=("interest_rate", "mean"),
    max_dpd=("days_past_due", "max"),
).round(2).sort_values("outstanding", ascending=False)
```

Each item is `new_name=(column, function)`. This is the form to use in reports.

**[`describe`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.describe.html) per group.** The full SAS `PROC MEANS` output for every group - [`describe`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.describe.html) after [`groupby`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans.groupby("stage")["interest_rate"].describe().round(2)
```

### 4.3. Several keys {#several-keys}

A list of columns groups by all of them - SQL `GROUP BY currency, stage`:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
by_two = loans.groupby(["currency", "stage"])["outstanding"].sum().round(2)
by_two
```

`loc` with the two keys in brackets finds one value:

```python run
loans = pd.read_csv("data/loans.csv")
by_two = loans.groupby(["currency", "stage"])["outstanding"].sum().round(2)
by_two.loc[("EUR", 3)]                 # a value by its two keys
```

**A flat table.** The index has two levels now (a [`MultiIndex`](https://pandas.pydata.org/docs/reference/api/pandas.MultiIndex.html)). For a flat table - columns as in SQL -
use `as_index=False`:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
flat = loans.groupby(["currency", "stage"], as_index=False)["outstanding"].sum()
flat.head()
```

[`reset_index()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.reset_index.html) after the grouping gives the same table - `equals` compares two tables:

```python run
loans = pd.read_csv("data/loans.csv")
flat = loans.groupby(["currency", "stage"], as_index=False)["outstanding"].sum()
loans.groupby(["currency", "stage"])["outstanding"].sum().reset_index().equals(flat)
```

**Share in the segment.** The share of each stage **in its segment** - a group total of a group result
([`transform`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.transform.html), below, explains the second line):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")
table = (loans.merge(clients[["client_id", "segment"]], on="client_id")
              .groupby(["segment", "stage"], as_index=False)["outstanding"].sum())
table["share_in_segment"] = (table["outstanding"] / table.groupby("segment")["outstanding"].transform("sum")).round(4)
table
```

(The same table with the stages as columns is a **pivot** - [lecture 15](./15-pandas-reports.md#_1-pivot-tables).)

### 4.4. `size`, `count` and `HAVING` {#size-and-count}

[`size()`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.size.html) counts the rows of each group (SQL `COUNT(*)`); [`count()`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.count.html) counts the values
that are not missing (SQL `COUNT(col)`). The clients of each segment:

```python run
import pandas as pd

clients = pd.read_csv("data/clients.csv")
clients.groupby("segment").size()
```

The clients of each segment that have an industry:

```python run
clients = pd.read_csv("data/clients.csv")
clients.groupby("segment")["industry"].count()     # retail clients have no industry
```

**`HAVING`: filter after the grouping.** A mask on the grouped table - here the clients
with 6 loans or more:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
per_client = loans.groupby("client_id").agg(loans=("loan_id", "count"),
                                             outstanding=("outstanding", "sum"))
per_client[per_client["loans"] >= 6]                         # HAVING COUNT(*) >= 6
```

[`query`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.query.html) works too - the clients with more than 5 million outstanding:

```python run
loans = pd.read_csv("data/loans.csv")
per_client = loans.groupby("client_id").agg(loans=("loan_id", "count"),
                                             outstanding=("outstanding", "sum"))
per_client.query("outstanding > 5_000_000").round(2)         # HAVING SUM(...) > 5m
```

### 4.5. `PROC FREQ` with two variables {#proc-freq-with-two-variables}

[`value_counts`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html) on several columns counts the combinations:

```python run
import pandas as pd

clients = pd.read_csv("data/clients.csv")
clients.value_counts(["segment", "region"]).head(6)
```

After [`groupby`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html), `normalize=True` gives the share of each region inside its segment
instead of the count:

```python run
clients = pd.read_csv("data/clients.csv")
clients.groupby("segment")["region"].value_counts(normalize=True).round(3).head(7)
```

([`pd.crosstab`](https://pandas.pydata.org/docs/reference/api/pandas.crosstab.html) - the two-way table with rows and columns - is [lecture 15](./15-pandas-reports.md#pd-crosstab-counts-and-shares).)

### 4.6. The share inside a group: `transform` {#the-share-inside-a-group-transform}

The share of each loan in its client's total needs the group total **on every row**.
In SQL that is a window function: `SUM(outstanding) OVER (PARTITION BY client_id)`.
In pandas, [`transform`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.transform.html):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans["client_total"] = loans.groupby("client_id")["outstanding"].transform("sum")
loans["share_of_client"] = (loans["outstanding"] / loans["client_total"]).round(4)
loans.loc[loans["client_id"] == "C0080", ["loan_id", "outstanding", "client_total", "share_of_client"]]
```

**[`transform`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.transform.html).** [`agg`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.agg.html) gives one row per group; [`transform`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.transform.html) gives one value per **row** (the group
result repeated) - so it fits as a new column. Other window functions in the same
way:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans["loans_of_client"] = loans.groupby("client_id")["loan_id"].transform("count")
loans["rank_in_client"] = loans.groupby("client_id")["outstanding"].rank(ascending=False).astype(int)
loans.sort_values(["client_id", "rank_in_client"])[["client_id", "loan_id", "outstanding",
                                                    "loans_of_client", "rank_in_client"]].head(6)
```

### 4.7. Groups from bands {#groups-from-bands}

Group by a column made with [`pd.cut`](https://pandas.pydata.org/docs/reference/api/pandas.cut.html). For category columns, `observed=True` shows
only the bands that have rows (the default in pandas 3; pandas 2.2 warns if you do not
say it):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
loans["dpd_bucket"] = pd.cut(loans["days_past_due"], bins=[-1, 0, 30, 90, float("inf")],
                             labels=["current", "1-30", "31-90", "90+"])
loans.groupby("dpd_bucket", observed=True).agg(loans=("loan_id", "count"),
                                               outstanding=("outstanding", "sum")).round(2)
```

::: info `groupby` and SAS
SAS `PROC MEANS DATA=loans; CLASS segment stage; VAR outstanding; OUTPUT OUT=...` is
[`groupby(["segment", "stage"]).agg(...)`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.agg.html). There is no need to sort first (in SAS,
`BY` needs `PROC SORT`; [`groupby`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html) does not), and the groups come out sorted by the keys.
:::

::: tip Try it
By `currency`: the number of loans, the total and the mean outstanding, the
maximum days past due - with named aggregation. Then keep only the currencies with
more than 20 loans.
:::

## 5. `merge` and `concat`: JOIN and SET

### 5.1. The kinds of join {#the-kinds-of-join}

A small example first - two tables, one key. By default `merge` is an `INNER JOIN`: only
the ids that are in both tables:

```python run
import pandas as pd

left = pd.DataFrame({"client_id": ["C1", "C2", "C3"], "segment": ["retail", "sme", "retail"]})
right = pd.DataFrame({"client_id": ["C2", "C3", "C4"], "rating": [5, 3, 7]})

left.merge(right, on="client_id")                  # INNER JOIN (the default)
```

`how="left"` is a `LEFT JOIN`: all rows of `left`:

```python run
left = pd.DataFrame({"client_id": ["C1", "C2", "C3"], "segment": ["retail", "sme", "retail"]})
right = pd.DataFrame({"client_id": ["C2", "C3", "C4"], "rating": [5, 3, 7]})

left.merge(right, on="client_id", how="left")      # LEFT JOIN: all of left, NaN where no match
```

`how="outer"` is a `FULL OUTER JOIN`: all rows of both tables:

```python run
left = pd.DataFrame({"client_id": ["C1", "C2", "C3"], "segment": ["retail", "sme", "retail"]})
right = pd.DataFrame({"client_id": ["C2", "C3", "C4"], "rating": [5, 3, 7]})

left.merge(right, on="client_id", how="outer")     # FULL OUTER JOIN
```

`how="right"` exists too. The rows without a partner get `NaN` - and an int column
with `NaN` becomes float ([lecture 13](./13-numpy-pandas-intro.md#whole-numbers-with-missing-values-int64): `5.0`, `3.0`).

### 5.2. `IN=` of SAS: `indicator=True` {#in-of-sas-indicator-true}

In SAS, the DATA step `MERGE a(in=a) b(in=b); BY id;` tells where each row came from.
`indicator=True` adds the column `_merge` with `both`, `left_only`, `right_only`. How
many rows of each kind:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")

check = clients.merge(loans[["client_id", "loan_id"]], on="client_id", how="left", indicator=True)
check["_merge"].value_counts()
```

The `left_only` rows are the clients without a loan:

```python run
loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")

check = clients.merge(loans[["client_id", "loan_id"]], on="client_id", how="left", indicator=True)
no_loans = check.loc[check["_merge"] == "left_only", "client_id"]
no_loans.tolist()                                  # IF a AND NOT b
```

The 7 clients without loans - the anti-join (in SQL: `WHERE l.client_id IS NULL`). Simpler,
when you need only the ids: `~clients["client_id"].isin(loans["client_id"])`.

### 5.3. The portfolio join and the EL {#the-portfolio-join-and-the-el}

Loans + clients + the rating scale - the join of homework 4 ([session 4](./04-functions.md), with loops;
[session 6](./06-dictionaries.md#a-chain-of-lookups-loan-client-rating-pd), with dicts; [lecture 12](./12-databases.md#a-join-in-sql), later in the course, in SQL). Now in pandas.
The joined table has one row per loan, as `loans`:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")
scale = pd.read_csv("data/rating_scale.csv")

full = (loans
        .merge(clients[["client_id", "segment", "region", "rating"]], on="client_id", how="left")
        .merge(scale[["rating", "grade", "pd_min", "pd_max"]], on="rating", how="left"))
full.shape
```

The PD is the middle of the PD band of the grade, and the EL is PD x LGD (0.45) x
outstanding. The EL of the whole portfolio:

```python run
loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")
scale = pd.read_csv("data/rating_scale.csv")

full = (loans
        .merge(clients[["client_id", "segment", "region", "rating"]], on="client_id", how="left")
        .merge(scale[["rating", "grade", "pd_min", "pd_max"]], on="rating", how="left"))
full["pd"] = (full["pd_min"] + full["pd_max"]) / 2
full["el"] = full["pd"] * 0.45 * full["outstanding"]

round(full["el"].sum(), 2)                          # 1140106.56 - the fifth time
```

And the EL per segment:

```python run
loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")
scale = pd.read_csv("data/rating_scale.csv")

full = (loans
        .merge(clients[["client_id", "segment", "region", "rating"]], on="client_id", how="left")
        .merge(scale[["rating", "grade", "pd_min", "pd_max"]], on="rating", how="left"))
full["pd"] = (full["pd_min"] + full["pd_max"]) / 2
full["el"] = full["pd"] * 0.45 * full["outstanding"]

full.groupby("segment")["el"].sum().round(2)
```

The same number as with loops, dicts and SQL: the tools agree.

### 5.4. Different key names, the same column names {#different-key-names-the-same-column-names}

`left_on` / `right_on` when the key has another name; `suffixes` when both tables have
a column with the same name. The rating of each client in August and September from
`ratings_history.csv` (a self join; in SQL in [lecture 12](./12-databases.md#the-rating-migration-a-self-join), later in the course).
Both months have the columns `month_end` and `rating`, so they get the endings of
`suffixes`:

```python run
import pandas as pd

history = pd.read_csv("data/ratings_history.csv")
aug = history[history["month_end"] == "2026-08-31"]
sep = history[history["month_end"] == "2026-09-30"]

both = aug.merge(sep, on="client_id", suffixes=("_aug", "_sep"))
both.columns.tolist()
```

The number of clients whose rating got worse (a higher number) in September:

```python run
history = pd.read_csv("data/ratings_history.csv")
aug = history[history["month_end"] == "2026-08-31"]
sep = history[history["month_end"] == "2026-09-30"]

both = aug.merge(sep, on="client_id", suffixes=("_aug", "_sep"))
worse = both[both["rating_sep"] > both["rating_aug"]]
len(worse)                                   # clients got a worse rating
```

The first of them:

```python run
history = pd.read_csv("data/ratings_history.csv")
aug = history[history["month_end"] == "2026-08-31"]
sep = history[history["month_end"] == "2026-09-30"]

both = aug.merge(sep, on="client_id", suffixes=("_aug", "_sep"))
worse = both[both["rating_sep"] > both["rating_aug"]]
worse.head()
```

**Different key names.** `left_on` and `right_on` - the `currency` of the loans against the `code` of a small table:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
codes = pd.DataFrame({"code": ["EUR", "USD", "GBP"], "currency_name": ["euro", "US dollar", "pound sterling"]})
loans.merge(codes, left_on="currency", right_on="code", how="left")[["loan_id", "currency", "currency_name"]].head(3)
```

**Loan and month as the key.** A key of **two** columns - `on=[...]`, like `BY loan_id month_end` or `ON a.x = b.x AND
a.y = b.y`. The monthly balance of each loan with the rating of its client in the same
month:

```python run
import pandas as pd

balances = pd.read_csv("data/balances_monthly.csv")
history = pd.read_csv("data/ratings_history.csv")
owner = pd.read_csv("data/loans.csv")[["loan_id", "client_id"]]

monthly = (balances.merge(owner, on="loan_id", validate="many_to_one")
                   .merge(history, on=["client_id", "month_end"], how="left", validate="many_to_one"))
monthly[monthly["loan_id"] == "L000002"].tail(3)
```

The size of the joined table:

```python run
balances = pd.read_csv("data/balances_monthly.csv")
history = pd.read_csv("data/ratings_history.csv")
owner = pd.read_csv("data/loans.csv")[["loan_id", "client_id"]]

monthly = (balances.merge(owner, on="loan_id", validate="many_to_one")
                   .merge(history, on=["client_id", "month_end"], how="left", validate="many_to_one"))
monthly.shape
```

How many rows found no rating (the left join keeps them, with `NaN`):

```python run
balances = pd.read_csv("data/balances_monthly.csv")
history = pd.read_csv("data/ratings_history.csv")
owner = pd.read_csv("data/loans.csv")[["loan_id", "client_id"]]

monthly = (balances.merge(owner, on="loan_id", validate="many_to_one")
                   .merge(history, on=["client_id", "month_end"], how="left", validate="many_to_one"))
monthly["rating"].isna().sum()                     # without a rating
```

### 5.5. The trap: a duplicated key {#the-trap-a-duplicated-key}

If the key is not unique on the "one" side, every match is a row: the table grows and
the totals double - the many-to-many join. Here 3 clients appear twice. The number of
rows before and after the join:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")
clients_twice = pd.concat([clients, clients.head(3)])          # 3 clients appear twice

joined = loans.merge(clients_twice, on="client_id")
len(loans), len(joined)                                         # rows
```

The total outstanding before and after the join - it grew, but there is no new money:

```python run
loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")
clients_twice = pd.concat([clients, clients.head(3)])

joined = loans.merge(clients_twice, on="client_id")
round(loans["outstanding"].sum(), 2), round(joined["outstanding"].sum(), 2)
```

`validate="many_to_one"` stops it with an error: many loans may have the same client,
but each client must be in `clients` only once. `try` / `except` catches the error and
prints it:

```python run
loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")
clients_twice = pd.concat([clients, clients.head(3)])

try:
    loans.merge(clients_twice, on="client_id", validate="many_to_one")
except Exception as error:
    print(f"{type(error).__name__}: {error}")
```

Rule: on a lookup join, write `validate="many_to_one"` (or check
`key.is_unique` first), and compare the row count before and after.

### 5.6. `concat`: one table under another {#concat-one-table-under-another}

[`pd.concat`](https://pandas.pydata.org/docs/reference/api/pandas.concat.html) puts tables under each other - SAS `SET a b;`, SQL `UNION ALL`. The
columns are matched by name. Here three months of ratings, one under another - the size
of the result:

```python run
import pandas as pd

history = pd.read_csv("data/ratings_history.csv")
q3 = [history[history["month_end"] == m] for m in ["2026-07-31", "2026-08-31", "2026-09-30"]]
together = pd.concat(q3, ignore_index=True)
together.shape
```

The rows of each month in the new table:

```python run
history = pd.read_csv("data/ratings_history.csv")
q3 = [history[history["month_end"] == m] for m in ["2026-07-31", "2026-08-31", "2026-09-30"]]
together = pd.concat(q3, ignore_index=True)
together["month_end"].value_counts().sort_index()
```

**Where each part came from.** `keys=` labels where each part came from (like `INDSNAME=` in SAS), and a missing
column is filled with `NaN`:

```python run
import pandas as pd

old = pd.DataFrame({"loan_id": ["L1", "L2"], "outstanding": [100.0, 200.0]})
new = pd.DataFrame({"loan_id": ["L3"], "outstanding": [50.0], "stage": [2]})
pd.concat([old, new], keys=["old_system", "new_system"])
```

(SQL `UNION` without `ALL` = [`concat`](https://pandas.pydata.org/docs/reference/api/pandas.concat.html) + [`drop_duplicates()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop_duplicates.html).)

::: tip Try it
Join `loans.csv` with `client_register.csv` on `client_id` with `how="left"` and
`indicator=True`. Do all loans find their client? (Look at the ids in the register -
[lecture 7](./07-text-and-regex.md#client-ids).) How would you fix the key before the join?
:::

## 6. Missing values

### 6.1. `NaN`, `None`, `pd.NA` {#nan-none-pd-na}

pandas marks a missing value with `NaN` in number columns, and with `NaN` or `None`
in text columns (pandas 3: `NaN` in the `str` type). Nullable types (`Int64`,
[lecture 13](./13-numpy-pandas-intro.md#whole-numbers-with-missing-values-int64)) use `pd.NA`. Do not compare with them - use [`isna()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html) / [`notna()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.notna.html):

```python run
import pandas as pd
import numpy as np

s = pd.Series([1.5, np.nan, None, 4.0])
s
```

`None` became `NaN` too. [`isna()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html) is `True` where a value is missing:

```python run
s = pd.Series([1.5, np.nan, None, 4.0])
s.isna().tolist()
```

[`notna()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.notna.html) is `True` where a value is there - its `sum()` counts them:

```python run
s = pd.Series([1.5, np.nan, None, 4.0])
s.notna().sum()
```

A comparison with `np.nan` finds nothing:

```python run
s = pd.Series([1.5, np.nan, None, 4.0])
s == np.nan                         # all False: NaN is not equal to anything
```

### 6.2. Aggregates skip them {#aggregates-skip-them}

Unlike NumPy ([lecture 13](./13-numpy-pandas-intro.md#missing-values-in-numpy-nan)), pandas skips `NaN` in [`sum`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sum.html), [`mean`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.mean.html), [`min`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.min.html), [`max`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.max.html) - like
SQL and SAS `PROC MEANS`. First the counts: all rows, the values that are there, and
the missing ones - SAS `N` and `NMISS`:

```python run
import pandas as pd

export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
amounts = export["Outstanding"]
len(amounts), amounts.count(), amounts.isna().sum()     # N, N without missing, NMISS
```

The sum and the mean skip the missing values:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
amounts = export["Outstanding"]
round(amounts.sum(), 2), round(amounts.mean(), 2)
```

`skipna=False` does not skip them, so the sum is `NaN`:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
amounts = export["Outstanding"]
round(amounts.sum(skipna=False), 2)                     # NaN: what NumPy would give
```

::: warning A mean that skips is a different mean
[`mean()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.mean.html) divides by the values that are there (398 here), not by all rows. If a
missing amount means 0, fill it first - that changes the mean. Decide what a missing
value means before you aggregate.
:::

### 6.3. Fill: `fillna` {#fill-fillna}

With one value, with a value per column, or from another column - SQL `COALESCE`.
One value for one column - the missing products become `"unknown"`:

```python run
import pandas as pd

export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
export["Product"].fillna("unknown").value_counts().tail(3)
```

A dictionary gives a value per column. After it, these columns have no missing values:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
filled = export.fillna({"Product": "unknown", "Interest rate %": 0.0})
filled[["Product", "Interest rate %"]].isna().sum().to_dict()
```

**From another column.** Fill the gaps of one column with the values of another:

```python run
import pandas as pd

df = pd.DataFrame({"loan_id": ["L1", "L2", "L3"],
                   "rate_new": [5.1, None, None],
                   "rate_old": [4.9, 6.2, None]})
df["rate"] = df["rate_new"].fillna(df["rate_old"]).fillna(0.0)    # COALESCE(rate_new, rate_old, 0)
df
```

### 6.4. Drop: `dropna` {#drop-dropna}

The rows of the export:

```python run
import pandas as pd

export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
len(export)
```

[`dropna()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.dropna.html) without `subset` drops a row with **any** missing value - often too much:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
len(export.dropna())
```

Name the columns that matter with `subset` - here only the rows without an amount go:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
len(export.dropna(subset=["Outstanding"]))
```

**Missing values per column.** How complete is each column? [`isna().mean()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html) is the share of missing values - the
first table of a data quality report:

```python run
import pandas as pd

register = pd.read_csv("data/client_register.csv", dtype={"eik": str})
quality = pd.DataFrame({"missing": register.isna().sum(), "share": register.isna().mean().round(3)})
quality.sort_values("missing", ascending=False)
```

### 6.5. NaN in comparisons, groups and joins {#nan-in-comparisons-groups-and-joins}

**`NaN` traps.** `!=` is `True` for `NaN` (SQL would give `NULL`, and drop the row). So
the rows that are not `credit_card` include the 3 rows without a product:

```python run
import pandas as pd

export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
not_card = export["Product"] != "credit_card"
not_card.sum()                      # rows are not credit_card - including the 3 without a product
```

[`groupby`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html) drops the `NaN` key. The rows in all the groups together:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
export.groupby("Product")["Outstanding"].size().sum()     # rows in the groups (NaN dropped)
```

`dropna=False` keeps the `NaN` key as a group of its own:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
export.groupby("Product", dropna=False)["Outstanding"].size().tail(2)
```

In [`merge`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html), `NaN` keys **match each other** -
unlike SQL, where `NULL = NULL` is not true:

```python run
import pandas as pd

a = pd.DataFrame({"key": ["K1", None], "x": [1, 2]})
b = pd.DataFrame({"key": ["K1", None], "y": [10, 20]})
a.merge(b, on="key")            # the None rows are joined - drop them first if not wanted
```

### 6.6. Repair the export from a trusted source {#repair-the-export-from-a-trusted-source}

The 8 missing amounts of the export are in `loans.csv`. A left join brings the
reference value next to each row, [`fillna`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.fillna.html) takes it where the export has none:

```python run
import pandas as pd

export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
export = export.drop_duplicates()
reference = pd.read_csv("data/loans.csv")[["loan_id", "outstanding"]]

repaired = export.merge(reference, left_on="Loan ID", right_on="loan_id", how="left", validate="one_to_one")
repaired["Outstanding"] = repaired["Outstanding"].fillna(repaired["outstanding"])
repaired["Outstanding"].isna().sum()                    # missing now
```

The total of the repaired export, and the total of `loans.csv`:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
export = export.drop_duplicates()
reference = pd.read_csv("data/loans.csv")[["loan_id", "outstanding"]]

repaired = export.merge(reference, left_on="Loan ID", right_on="loan_id", how="left", validate="one_to_one")
repaired["Outstanding"] = repaired["Outstanding"].fillna(repaired["outstanding"])
round(repaired["Outstanding"].sum(), 2), round(reference["outstanding"].sum(), 2)
```

The totals agree: 131,370,708.60.

::: tip Try it
How many rows of the export have **some** missing value? Fill the missing interest
rates with the mean rate of the same product (hint:
[`groupby("Product")["Interest rate %"].transform("mean")`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.transform.html)).
:::

## 7. From a database into a DataFrame

### 7.1. The result of a query as a DataFrame {#the-result-of-a-query-as-a-dataframe}

In [lecture 12](./12-databases.md) the rows of a query came back as tuples.
[`pd.read_sql(sql, connection)`](https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html) runs the query and returns a **DataFrame**, with the
column names of the query:

```python run
import sqlite3
import pandas as pd

with sqlite3.connect("data/portfolio.db") as con:
    df = pd.read_sql("SELECT loan_id, product, outstanding, stage FROM loans", con)

df.head()
```

It is a normal DataFrame:

```python run
import sqlite3

with sqlite3.connect("data/portfolio.db") as con:
    df = pd.read_sql("SELECT loan_id, product, outstanding, stage FROM loans", con)

type(df)
```

Its `shape`, as for a table read from a file:

```python run
import sqlite3

with sqlite3.connect("data/portfolio.db") as con:
    df = pd.read_sql("SELECT loan_id, product, outstanding, stage FROM loans", con)

df.shape          # rows, columns
```

Its columns are the columns of the `SELECT`:

```python run
import sqlite3

with sqlite3.connect("data/portfolio.db") as con:
    df = pd.read_sql("SELECT loan_id, product, outstanding, stage FROM loans", con)

list(df.columns)
```

**`?` parameters.** Parameters work the same way as in lecture 12 - a `?` in the SQL and the values in
`params`:

```python run
import sqlite3
import pandas as pd

sql = """SELECT c.segment, l.stage, COUNT(*) AS loans, ROUND(SUM(l.outstanding), 2) AS outstanding
         FROM loans l JOIN clients c ON c.client_id = l.client_id
         WHERE l.currency = ?
         GROUP BY c.segment, l.stage"""
with sqlite3.connect("data/portfolio.db") as con:
    df = pd.read_sql(sql, con, params=("EUR",))
df
```

**Real dates.** `parse_dates` turns the text dates of SQLite into real dates - the type
of the two columns is `datetime64`:

```python run
import sqlite3
import pandas as pd

with sqlite3.connect("data/portfolio.db") as con:
    df = pd.read_sql("SELECT loan_id, start_date, maturity_date FROM loans", con,
                     parse_dates=["start_date", "maturity_date"])
df.dtypes
```

So `max()` gives the latest date:

```python run
import sqlite3

with sqlite3.connect("data/portfolio.db") as con:
    df = pd.read_sql("SELECT loan_id, start_date, maturity_date FROM loans", con,
                     parse_dates=["start_date", "maturity_date"])
df["maturity_date"].max()
```

::: details Advanced: a DataFrame back to Python rows
A DataFrame goes back to Python rows when you need them - [`to_dict("records")`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_dict.html) gives
a list of dictionaries ([session 6](./06-dictionaries.md#a-row-as-a-dictionary)):

```python run
import sqlite3
import pandas as pd

with sqlite3.connect("data/portfolio.db") as con:
    df = pd.read_sql("SELECT grade, pd_min, pd_max FROM rating_scale WHERE rating <= 3", con)
df.to_dict("records")
```
:::

### 7.2. SQLAlchemy: one way to connect to every database {#sqlalchemy-one-way-to-connect-to-every-database}

**SQLAlchemy** (in `requirements.txt`) is a library on top of the drivers: one
**engine** object, made from a URL, for any database. pandas works best with it - for
SQLite a plain connection is fine, for other databases pandas expects an engine:

```python run
import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///data/portfolio.db")      # the URL: dialect:///file

df = pd.read_sql(text("SELECT segment, COUNT(*) AS clients FROM clients GROUP BY segment"), engine)
engine.dispose()
df
```

The engine works also without pandas. `engine.connect()` opens a connection,
`con.execute` runs the query, and `scalar()` gives the one value of its result:

```python run
from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///data/portfolio.db")

with engine.connect() as con:                               # also without pandas
    result = con.execute(text("SELECT COUNT(*) FROM loans WHERE stage = :stage"), {"stage": 2})
    loans_in_stage_2 = result.scalar()
engine.dispose()
loans_in_stage_2
```

**Named parameters.** A DataFrame from the engine with **named** parameters - `text()` and a dictionary:

```python run
import pandas as pd
from sqlalchemy import create_engine, text

engine = create_engine("sqlite:///data/portfolio.db")
sql = text("""SELECT loan_id, product, outstanding FROM loans
              WHERE stage = :stage AND outstanding > :min_outstanding ORDER BY outstanding DESC""")
df = pd.read_sql(sql, engine, params={"stage": 3, "min_outstanding": 100000})
engine.dispose()
df
```

- `create_engine(url)` - the URL names the kind of database and where it is:

| Database | SQLAlchemy URL |
|---|---|
| Oracle | `oracle+oracledb://user:pw@host:1521/?service_name=ORCL` |
| MS SQL Server | `mssql+pyodbc://@server/db?driver=ODBC+Driver+18+for+SQL+Server&trusted_connection=yes` |
| PostgreSQL | `postgresql+psycopg://user:pw@host:5432/db` |
| Teradata | `teradatasql://user:pw@host` (with the package `teradatasqlalchemy`) |
| SQLite | `sqlite:///path/to/file.db` |

  Never write a real password into the URL in your code
  ([lecture 12](./12-databases.md#never-a-password-in-the-code)).
- `text(...)` marks a string as SQL; parameters are `:name`.
- `engine.dispose()` closes the connections of the engine when you are done.

::: details Advanced: look into a database; read a whole table
SQLAlchemy can also **look into** a database - the tables and their columns, for any
database kind. `inspect(engine)` gives an inspector. Its `get_table_names()` gives the
tables:

```python run
from sqlalchemy import create_engine, inspect

engine = create_engine("sqlite:///data/portfolio.db")
inspector = inspect(engine)
tables = inspector.get_table_names()
engine.dispose()
tables
```

`get_columns` gives the columns of one table, each as a dictionary - here only their
names:

```python run
from sqlalchemy import create_engine, inspect

engine = create_engine("sqlite:///data/portfolio.db")
inspector = inspect(engine)
columns = [c["name"] for c in inspector.get_columns("ratings_history")]
engine.dispose()
columns
```

`get_pk_constraint` gives the primary key of a table:

```python run
from sqlalchemy import create_engine, inspect

engine = create_engine("sqlite:///data/portfolio.db")
inspector = inspect(engine)
key = inspector.get_pk_constraint("ratings_history")["constrained_columns"]
engine.dispose()
key
```

**A whole table.** With an engine, pandas reads a whole table by its name:

```python run
import pandas as pd
from sqlalchemy import create_engine

engine = create_engine("sqlite:///data/portfolio.db")
scale = pd.read_sql_table("rating_scale", engine)
engine.dispose()
scale.shape
```

Its last rows:

```python run
from sqlalchemy import create_engine

engine = create_engine("sqlite:///data/portfolio.db")
scale = pd.read_sql_table("rating_scale", engine)
engine.dispose()
scale[["grade", "pd_max"]].tail(3)
```
:::

### 7.3. Write a DataFrame to a table: `to_sql` {#write-a-dataframe-to-a-table-to-sql}

`to_sql` writes the rows of a DataFrame into a table. Here into a database in memory,
then a `SELECT` reads them back:

```python run
import sqlite3
import pandas as pd

work = sqlite3.connect(":memory:")
regions = pd.DataFrame({"code": ["SOF", "VAR"], "name_en": ["Sofia", "Varna"]})
regions.to_sql("regions", work, index=False, if_exists="replace")
rows = work.execute("SELECT * FROM regions").fetchall()
work.close()
rows
```

`if_exists="replace"` drops and recreates the table; `"append"` adds rows; `"fail"`
(the default) stops if the table exists.

::: details Advanced: the trap of `"append"`
The trap of `"append"`: run the load twice - the second run of the same month - and
every row is there twice:

```python run
import sqlite3
import pandas as pd

work = sqlite3.connect(":memory:")
month = pd.DataFrame({"month_end": ["2026-09-30"] * 2, "loan_id": ["L1", "L2"], "outstanding": [100.0, 50.0]})

for run in (1, 2):                                       # the script runs twice
    month.to_sql("balances", work, index=False, if_exists="append")
count = work.execute("SELECT COUNT(*) FROM balances").fetchone()       # 4 rows - doubled
work.close()
count
```

Delete the month first (one transaction), then append:

```python run
import sqlite3

work = sqlite3.connect(":memory:")
month = pd.DataFrame({"month_end": ["2026-09-30"] * 2, "loan_id": ["L1", "L2"], "outstanding": [100.0, 50.0]})

for run in (1, 2):                                       # the script runs twice
    month.to_sql("balances", work, index=False, if_exists="append")

with work:
    work.execute("DELETE FROM balances WHERE month_end = ?", ("2026-09-30",))
month.to_sql("balances", work, index=False, if_exists="append")
count = work.execute("SELECT COUNT(*) FROM balances").fetchone()       # 2 rows
work.close()
count
```
:::

::: info pandas 2 and pandas 3
[`pd.read_sql`](https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html) with a `sqlite3` connection works in both. With any **other** DB-API
connection (oracledb, pyodbc), pandas shows a `UserWarning` and asks for an SQLAlchemy
engine - use one.
:::

::: tip Try it
Read `ratings_history` for `2026-09-30` into a DataFrame with a parameter, and print
its `shape`. Then count the clients per rating with [`df["rating"].value_counts()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.value_counts.html).
:::

## 8. The final project

The [final project](../project) is a monthly portfolio report from end to end: load
(files and the database), validate (the nomenclatures of [lecture 11](./11-oop-nomenclatures.md)), clean,
aggregate, report (Excel and a chart - [lecture 15](./15-pandas-reports.md#_6-an-excel-report-with-several-sheets)), and keep it in Git. Read the brief
today; [lecture 15](./15-pandas-reports.md) adds the last tools (pivot tables, dates, Excel output) and the time
to start.

## 9. Summary
| SQL / SAS | pandas |
|-----------|--------|
| `SELECT a, b` / `KEEP=` | `df[["a", "b"]]`; [`df.drop(columns=[...])`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop.html) |
| `WHERE` | `df[mask]`, `df.loc[mask, cols]`, [`df.query("...")`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.query.html); `&`, `\|`, `~` with brackets |
| `IN`, `BETWEEN`, `LIKE 'x%'` | [`isin`](https://pandas.pydata.org/docs/reference/api/pandas.Series.isin.html), [`between`](https://pandas.pydata.org/docs/reference/api/pandas.Series.between.html), [`.str.startswith`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.startswith.html) |
| `UPDATE ... SET ... WHERE` | `df.loc[mask, "col"] = value` (one `loc`, never two brackets) |
| derived column, `CASE WHEN` | `df["new"] = ...`, [`assign`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.assign.html), [`np.where`](https://numpy.org/doc/stable/reference/generated/numpy.where.html), [`np.select`](https://numpy.org/doc/stable/reference/generated/numpy.select.html) |
| `PROC FORMAT` ranges / values | [`pd.cut(bins, labels)`](https://pandas.pydata.org/docs/reference/api/pandas.cut.html); [`map(dict)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.map.html) |
| `ORDER BY`, top N, `RANK` | [`sort_values`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html), [`nlargest`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nlargest.html), [`rank`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.rank.html) |
| `GROUP BY`, `PROC MEANS CLASS` | [`groupby(keys).agg(name=(col, func))`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.agg.html); `as_index=False` |
| `COUNT(*)` / `COUNT(col)` | [`size()`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.size.html) / [`count()`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.count.html) |
| `HAVING` | a mask on the grouped result |
| `SUM() OVER (PARTITION BY)` | [`groupby(...)[col].transform("sum")`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.transform.html) |
| `JOIN`, `MERGE BY` + `IN=` | [`merge(on, how)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html), `indicator=True`; `validate="many_to_one"` |
| `SET a b`, `UNION ALL` | [`pd.concat([a, b])`](https://pandas.pydata.org/docs/reference/api/pandas.concat.html) |
| `NULL`, `.`, `COALESCE`, `NMISS` | `NaN`; [`isna`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.isna.html); aggregates skip it; [`fillna`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.fillna.html), [`dropna(subset=...)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.dropna.html) |
| a query from Python | [`pd.read_sql(sql, con, params=..., parse_dates=...)`](https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html); SQLAlchemy `create_engine(url)`; [`df.to_sql(...)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_sql.html) |

## Practice
Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)).
As in lecture 13, the tasks are **Jupyter notebooks**, in
`14-pandas-select-aggregate-join/practice/`. Open one and choose the kernel: **Select
Kernel** (top right) > **Python Environments** > the `.venv` of the repository.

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
| 1 | `task1-select.ipynb` | Rows and columns: masks, `loc`, `iloc`, [`isin`](https://pandas.pydata.org/docs/reference/api/pandas.Series.isin.html), [`between`](https://pandas.pydata.org/docs/reference/api/pandas.Series.between.html), [`query`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.query.html) |
| 2 | `task2-predict-pandas.ipynb` | Predict masks, groups, joins, missing values: replace each `"?"` with your prediction (`OK` / `WRONG`, never the real value) |
| 3 | `task3-new-columns.ipynb` | New columns with [`np.select`](https://numpy.org/doc/stable/reference/generated/numpy.select.html), [`pd.cut`](https://pandas.pydata.org/docs/reference/api/pandas.cut.html), [`map`](https://pandas.pydata.org/docs/reference/api/pandas.Series.map.html) and [`assign`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.assign.html) |
| 4 | `task4-groupby.ipynb` | Totals by group, named aggregation, `HAVING`, shares with [`transform`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.transform.html) |
| 5 | `task5-merge.ipynb` | Joins with clients and the rating scale, the anti-join, the EL |
| 6 | `task6-missing.ipynb` (Optional) | Missing values in the export: count, fill, repair |
| 7 | `task7-read-sql.ipynb` | [`pd.read_sql`](https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html) with parameters and dates, through `sqlite3` and SQLAlchemy; a DataFrame into a table |

## Homework

1. `14-pandas-select-aggregate-join/homework.ipynb` (in the homework repository):
   **the portfolio report in pandas**, step by step - join the loans with the clients
   and the rating scale, add the PD and the EL, then the tables: exposure and EL by
   segment and stage, the top 10 clients with their region and grade, the
   concentration of the top 10, the loans of defaulted clients, the EL by segment and
   by region. The checks compare with the numbers of lectures 4, 6 and 12. Every check
   must print `OK`.
2. The practice tasks you did not finish in class.
3. Read the [final project](../project) brief and choose your report date and the
   tables you want in your report.

## Self-study

This part is not covered in class. It is for reading at home: how to write in pandas
the SAS DATA step tricks you use every day, and how to write a long transformation as
one readable chain.

### SAS idioms in pandas

**SAS `FIRST.` and `LAST.`** - the first or last row of each `BY` group. Sort, then keep
the first row per key:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
# proc sort; by client_id descending outstanding; data first; set; by client_id; if first.client_id;
largest = (loans.sort_values(["client_id", "outstanding"], ascending=[True, False])
                .drop_duplicates("client_id", keep="first"))
largest[["client_id", "loan_id", "outstanding"]].head()
```

One row is left for each client, so the number of rows is the number of clients:

```python run
loans = pd.read_csv("data/loans.csv")
largest = (loans.sort_values(["client_id", "outstanding"], ascending=[True, False])
                .drop_duplicates("client_id", keep="first"))
len(largest)                                     # clients
```

[`groupby("client_id").head(1)`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.head.html) does the same as the sort and `drop_duplicates`, and [`.head(2)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.head.html) keeps the first two of each
group - not possible with SAS `FIRST.` alone. `keep="last"` is SAS `LAST.`.

**`NODUPKEY`** - [`drop_duplicates(subset=[...])`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.drop_duplicates.html) ([lecture 13](./13-numpy-pandas-intro.md#distinct-values-missing-values-duplicates)); [`duplicated(keep=False)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.duplicated.html)
marks **all** copies. The number of rows whose id is there more than once:

```python run
import pandas as pd

export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
copies = export[export.duplicated("Loan ID", keep=False)]
len(copies)                                      # rows belong to duplicated ids
```

Sorted by the id, the copies are next to each other, to look at them:

```python run
export = pd.read_csv("data/loans_export.csv", sep=";", decimal=",", encoding="utf-8-sig", na_values=["."])
copies = export[export.duplicated("Loan ID", keep=False)]
copies.sort_values("Loan ID").head(4)[["Loan ID", "Product", "Outstanding"]]
```

**SAS `LAG` and `RETAIN` by group** - the value of the previous row of the same client,
and a running total that restarts for each client:

```python run
import pandas as pd

history = pd.read_csv("data/ratings_history.csv").sort_values(["client_id", "month_end"])
history["prev_rating"] = history.groupby("client_id")["rating"].shift(1)       # LAG within BY group
history["change"] = history["rating"] - history["prev_rating"]
history["downgrades"] = (history["change"] > 0).astype(int)
history["downgrades_so_far"] = history.groupby("client_id")["downgrades"].cumsum()   # RETAIN + sum
history.loc[history["client_id"] == "C0002", ["month_end", "rating", "prev_rating", "change", "downgrades_so_far"]]
```

[`shift(1)`](https://pandas.pydata.org/docs/reference/api/pandas.api.typing.DataFrameGroupBy.shift.html) inside the group gives `NaN` on the first row of each client - exactly
what SAS `LAG` with `IF FIRST.client_id THEN prev = .` does, without the trap of
`LAG` in a condition.

**A row counter per group** - `cumcount` (in SAS: `IF FIRST. THEN n = 0; n + 1;`):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv").sort_values(["client_id", "start_date"])
loans["loan_no"] = loans.groupby("client_id").cumcount() + 1
loans[["client_id", "loan_id", "start_date", "loan_no"]].head(6)
```

**Exercises**

1. For every client, the month (`month_end`) of the worst rating of the last 12 months
   (the highest number). If there are several, take the last one.
2. For every client, the number of months in which the rating changed (up or down).
   Which client changed the most?

::: details Answer
```python
import pandas as pd

history = pd.read_csv("data/ratings_history.csv")

# 1. sort so that the wanted row is LAST in each group, then keep="last"
worst = (history.sort_values(["client_id", "rating", "month_end"])
                .drop_duplicates("client_id", keep="last"))
worst.head()
```

```python
import pandas as pd

history = pd.read_csv("data/ratings_history.csv")

# 2. LAG by group, then count the changes
history = history.sort_values(["client_id", "month_end"])
history["changed"] = history.groupby("client_id")["rating"].diff().fillna(0) != 0
changes = history.groupby("client_id")["changed"].sum()
changes.sort_values(ascending=False).head(3)
```
:::

### Method chaining

Many steps with temporary names (`df1`, `df2`, `df3`) are hard to read and easy to mix
up. A chain reads top to bottom, like a SQL query or a SAS DATA step - each line one
step, in brackets so that it can span lines:

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")

report = (
    loans
    .query("stage >= 2")
    .merge(clients[["client_id", "segment", "region"]], on="client_id", how="left", validate="many_to_one")
    .assign(late=lambda d: d["days_past_due"] > 30)
    .groupby(["segment", "region"], as_index=False)
    .agg(loans=("loan_id", "count"), outstanding=("outstanding", "sum"), late=("late", "sum"))
    .sort_values("outstanding", ascending=False)
    .round(2)
)
report.head(8)
```

To look inside a chain while you build it, stop it after any line and look at the
result. Do not chain 30 steps: a chain per idea (load, clean, aggregate) is easier to
test.

**Exercise**

Write one chain: the loans of stage 1 in EUR, with the client's rating ([`merge`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html)), a
column `rating_band` with [`pd.cut`](https://pandas.pydata.org/docs/reference/api/pandas.cut.html) (1 - 3, 4 - 6, 7 - 10), and per band the number of
loans and the mean interest rate, sorted by the band.

::: details Answer
```python
import pandas as pd

loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")

(loans
 .query("stage == 1 and currency == 'EUR'")
 .merge(clients[["client_id", "rating"]], on="client_id", validate="many_to_one")
 .assign(rating_band=lambda d: pd.cut(d["rating"], bins=[0, 3, 6, 10], labels=["1-3", "4-6", "7-10"]))
 .groupby("rating_band", observed=True)
 .agg(loans=("loan_id", "count"), avg_rate=("interest_rate", "mean"))
 .round(2))
```

[`groupby`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html) on a category column sorts by the order of the labels, so no [`sort_values`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.sort_values.html)
is needed.
:::

## Read more

- pandas: [Indexing and selecting data](https://pandas.pydata.org/docs/user_guide/indexing.html),
  [Group by: split-apply-combine](https://pandas.pydata.org/docs/user_guide/groupby.html),
  [Merge, join, concatenate](https://pandas.pydata.org/docs/user_guide/merging.html),
  [Working with missing data](https://pandas.pydata.org/docs/user_guide/missing_data.html),
  [Copy-on-write](https://pandas.pydata.org/docs/user_guide/copy_on_write.html)
- [Comparison with SAS](https://pandas.pydata.org/docs/getting_started/comparison/comparison_with_sas.html)
  and [with SQL](https://pandas.pydata.org/docs/getting_started/comparison/comparison_with_sql.html)
  (the official tables)

**Next lecture:** pandas for reports - pivot tables (SAS `PROC TABULATE` /
`TRANSPOSE`), [`melt`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.melt.html), dates and month ends, a rating migration matrix, an Excel file
with several sheets, charts - and the start of the final project.
