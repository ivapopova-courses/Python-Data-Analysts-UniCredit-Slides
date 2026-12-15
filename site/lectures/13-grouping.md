---
title: 13. Grouping
---

# 13. Grouping

<div class="lecture-meta">
  <span>Session 13</span><span>practice: <code>13-grouping/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- group the rows by one or more columns and calculate a sum, a count or an average for each group (SQL `GROUP BY`, SAS `PROC MEANS` with `CLASS`);
- give the results your own names, and get a flat table that is ready for Excel;
- avoid the traps of the empty values: `size` or `count`, and the empty key;
- keep only some of the groups (SQL `HAVING`), and calculate a weighted average;
- put the total of the group on every row with `transform`, to calculate shares;
- make report tables with `pivot_table`, with totals (SAS `PROC TABULATE`, a two-way `PROC FREQ`).

Today is a **workshop** in two parts. Each part is a short demo on this page,
then a case you solve alone in a notebook, then a discussion:

- **Part 1:** [Demo 1](#demo-1) (`groupby` and `agg`), then
  [Practice 1](#practice-1) (case 1, the portfolio by product).
- **Part 2:** [Demo 2](#demo-2) (`transform` and `pivot_table`), then
  [Practice 2](#practice-2) (case 2, the monthly DPD report).

From SQL and SAS to pandas - for each product, the number of loans and the
outstanding in EUR, the largest product first:

```sql
SELECT product,
       COUNT(loan_id) AS n_loans,
       SUM(outstanding_eur) AS total
FROM loans
GROUP BY product
ORDER BY total DESC;
```

```sas
proc means data=loans noprint nway;
  class product;
  var outstanding_eur;
  output out=by_product n=n_loans sum=total;
run;
proc sort data=by_product; by descending total; run;
```

The same in pandas:

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)

by_product = loans.groupby("product").agg(n_loans=("loan_id", "count"), total=("outstanding_eur", "sum"))
by_product.sort_values("total", ascending=False)
```

The first three lines are the amounts in EUR from session 11. Then
`groupby` is the `GROUP BY` (SAS `CLASS`), `agg` gives the names of the results
(SQL `AS`), and `sort_values` is the `ORDER BY`. Today we take them one by one.

::: info The examples are notebook cells
As in [lecture 9](./09-numpy-pandas-intro.md#work-with-pandas-in-a-jupyter-notebook),
each example is written like a cell of a Jupyter notebook: it shows the value of its
last line, and it reads its file again because it starts from zero.
:::

## 1. Demo 1: `groupby` and `agg` {#demo-1}

**Part 1 of the session.** A short demo (about 25 min), then you solve
[case 1](#practice-1) alone.

### 1.1. One key, one value: `groupby` {#one-key-one-value-groupby}

::: tip Already done in sessions 9 - 11
`value_counts()` counts the rows of each value - a one-way `PROC FREQ`:
[lecture 10, section 3.2](./10-reading-and-exploring-data.md#value-counts-proc-freq).
The amounts in EUR with `np.where`:
[lecture 11, section 2.2](./11-select-and-calculate.md#two-currencies-np-where).
`sort_values`: [lecture 11, section 2.6](./11-select-and-calculate.md#sorting-sort-values-and-the-top-n).
:::

`value_counts()` gives the **number** of loans of each product. A report
often needs the **sum** of each product instead: how much the loans of each
product owe. In SQL this is `GROUP BY`; in pandas it is
[`groupby`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html).
The column that makes the groups is the **key** (here `product`).

A small example first: five loans of three products.

| loan_id | product | outstanding |
|---|---|---|
| L1 | mortgage | 5000 |
| L2 | consumer | 300 |
| L3 | mortgage | 7000 |
| L4 | consumer | 200 |
| L5 | overdraft | 100 |

`groupby("product")["outstanding"].sum()` works in three steps:

| Step | What happens | On the five loans |
|---|---|---|
| 1. Split | the rows are put into groups: one group for each product | consumer: L2, L4; mortgage: L1, L3; overdraft: L5 |
| 2. Apply | `sum` runs on `outstanding`, in each group alone | 300 + 200 = 500; 5000 + 7000 = 12000; 100 |
| 3. Combine | the results go into one Series: the product is the label | consumer 500, mortgage 12000, overdraft 100 |

![groupby in three steps: the five loans are split into the groups consumer, mortgage and overdraft; sum runs in each group; the results are combined into one Series with the product as the label](/diagrams/pandas-groupby.svg){.diagram width=820 height=420}

The code, with a comment on each line:

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4", "L5"],
                      "product": ["mortgage", "consumer", "mortgage", "consumer", "overdraft"],
                      "outstanding": [5000, 300, 7000, 200, 100]})
groups = small.groupby("product")           # step 1: the groups, one for each product
groups["outstanding"].sum()                 # steps 2 and 3: the sum of each group, in one Series
```

The result has one row for each product, and it is **sorted by the key**
(consumer, mortgage, overdraft), not in the order of the file. Usually the two
lines are written as one: `small.groupby("product")["outstanding"].sum()`.

Now the same on the loan portfolio. The amounts are first converted to EUR, as
in session 11: a sum of EUR and USD would be wrong.

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)

loans.groupby("product")["outstanding_eur"].sum()
```

SQL: `SELECT product, SUM(outstanding_eur) FROM loans GROUP BY product`. SAS:
`PROC MEANS` (or `PROC SUMMARY`) with `CLASS product; VAR outstanding_eur;`.
In place of `sum`, you can use `mean`, `min`, `max`, `count` - the functions of
[lecture 11, section 2.4](./11-select-and-calculate.md#totals-on-a-column), now
for each group.

### 1.2. Several results with names: `agg` {#several-results-with-names-agg}

A report table has several columns: the number of loans, the total, the
average rate. In SQL you write several aggregates, each with its name after
`AS`. In pandas, [`agg`](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.agg.html)
("aggregate") does the same. Each result is written as
`new_name=("column", "function")`: the name of the new column, then a pair of
the column to use and the function to run on it.

On the five loans: the number of loans, the total and the largest loan of each
product:

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4", "L5"],
                      "product": ["mortgage", "consumer", "mortgage", "consumer", "overdraft"],
                      "outstanding": [5000, 300, 7000, 200, 100]})
small.groupby("product").agg(
    n_loans=("loan_id", "count"),            # COUNT(loan_id) AS n_loans
    total=("outstanding", "sum"),            # SUM(outstanding) AS total
    largest=("outstanding", "max"),          # MAX(outstanding) AS largest
)
```

The result is a DataFrame: one row for each product, one column for each name.
On the loan portfolio, with the average interest rate too. `round(2)` rounds
every column of the table:

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)

loans.groupby("product").agg(
    n_loans=("loan_id", "count"),
    total=("outstanding_eur", "sum"),
    avg_rate=("interest_rate", "mean"),
).round(2)
```

SAS: `output out=by_product n=n_loans sum=total mean=avg_rate;` in `PROC MEANS`.

### 1.3. Several keys; a flat table: `as_index=False` {#several-keys-as-index-false}

To group by two columns, give a list: `groupby(["product", "stage"])`. There is
one group for each pair of product and stage that is **in the data**. A pair
that has no rows gets no group. On the five loans, now with a stage:

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4", "L5"],
                      "product": ["mortgage", "consumer", "mortgage", "consumer", "overdraft"],
                      "stage": [1, 1, 2, 2, 1],
                      "outstanding": [5000, 300, 7000, 200, 100]})
small.groupby(["product", "stage"])["outstanding"].sum()
```

The label of each row now has **two parts**, the product and the stage. pandas
writes the product only once for its rows, so the table is easy to read, but it
is not a flat table as in SQL. Overdraft has only stage 1: there is no row
"overdraft, 2".

For a flat table, with the keys as normal columns, add `as_index=False`: the
keys do not become the row labels ("index"), and the rows are numbered 0, 1, 2,
... This is the form you copy into Excel, or join with another table. On the
loan portfolio:

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)

by_stage = loans.groupby(["product", "stage"], as_index=False).agg(
    n_loans=("loan_id", "count"),
    total=("outstanding_eur", "sum"),
)
print(len(by_stage))                        # 20 groups, not 7 x 3 = 21
by_stage.head(9)
```

There are 7 products and 3 stages, but only 20 groups: no overdraft is in stage
3. The same result comes from a normal `groupby` with
[`reset_index()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.reset_index.html)
at the end ([lecture 11, section 1.4](./11-select-and-calculate.md#the-labels-stay-after-a-filter)):
it moves the row labels into columns.

### 1.4. The trap: `size` or `count` {#size-or-count}

Two functions count, and they do not count the same thing:

- [`size()`](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.size.html) counts the **rows** of each group - SQL `COUNT(*)`;
- `count()` counts the values of a column that are **not empty** - SQL
  `COUNT(industry)`.

It is the same rule as in SQL. Five clients, two of them without an industry
code:

```python run
small = pd.DataFrame({"client_id": ["C1", "C2", "C3", "C4", "C5"],
                      "segment": ["retail", "sme", "retail", "corporate", "sme"],
                      "industry": [None, "M", None, "C", "L"]})
print(small.groupby("segment").size())                  # the rows: retail 2
small.groupby("segment")["industry"].count()            # the values: retail 0
```

In our `clients.csv`, the retail clients (individuals) have no industry code.
If you count the clients with `count()` on `industry`, retail has 0 clients:

```python run
clients = pd.read_csv("data/clients.csv")
counts = clients.groupby("segment").agg(
    n_rows=("client_id", "size"),           # every row
    n_industry=("industry", "count"),       # only the rows with an industry
)
counts
```

So to count the rows of a group, use `size`, or `count` on a column that is
never empty, such as an id.

### 1.5. The trap: the empty key is dropped {#the-empty-key-is-dropped}

The key itself can be empty too. By default, `groupby` **drops** the rows whose
key is empty: they are in no group, and pandas gives no warning. On the five
clients, grouped by industry:

```python run
small = pd.DataFrame({"client_id": ["C1", "C2", "C3", "C4", "C5"],
                      "segment": ["retail", "sme", "retail", "corporate", "sme"],
                      "industry": [None, "M", None, "C", "L"]})
print(small.groupby("industry").size())                 # C1 and C3 are missing
small.groupby("industry", dropna=False).size()          # NaN: the 2 without industry
```

`dropna=False` keeps the empty key as a group of its own, shown as `NaN`. It is
SAS `PROC FREQ` with the option `MISSING` (SQL `GROUP BY` keeps the `NULL` group).
In `clients.csv`, the groups by industry have 59 clients; the other 91 are lost
without a word:

```python run
clients = pd.read_csv("data/clients.csv")
by_industry = clients.groupby("industry", dropna=False).size()
print(by_industry.sum())                    # 150: all the clients
by_industry
```

Before you send a grouped table, check that its total is the total of the file.

::: details Check yourself: how many groups does retail get?
`clients.groupby(["segment", "industry"]).size()` - how many rows of the result
are retail? And with `dropna=False`?

Answer: none. Every retail client has an empty industry, so all 91 rows are
dropped, and the segment retail is not in the result at all. With
`dropna=False`, retail has one row: retail, `NaN`, 91.
:::

### 1.6. Keep some groups: SQL `HAVING` {#keep-some-groups-having}

`HAVING` filters the groups **after** the grouping: "only the products with more
than 60 loans". In pandas there is no new word for it: the grouped result is a
Series or a DataFrame, and a mask keeps some of its rows
([lecture 10, section 5.2](./10-reading-and-exploring-data.md#rows-a-mask-is-the-where)).
On the five loans, the products with at least 2 loans:

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4", "L5"],
                      "product": ["mortgage", "consumer", "mortgage", "consumer", "overdraft"],
                      "outstanding": [5000, 300, 7000, 200, 100]})
n = small.groupby("product").size()         # GROUP BY product
n[n >= 2]                                   # HAVING COUNT(*) >= 2
```

On the loan portfolio, the products with more than 60 loans:

```python run
loans = pd.read_csv("data/loans.csv")
n = loans.groupby("product").size()
n[n > 60]
```

The same works on a table from `agg`: `by_product[by_product["n_loans"] > 60]`.
A mask **before** the `groupby` is the `WHERE` (it removes rows); a mask
**after** it is the `HAVING` (it removes groups).

### 1.7. The weighted average by group {#the-weighted-average-by-group}

The plain average of the interest rate counts every loan the same: a loan of
1,000 EUR weighs as much as a loan of 9 million. The bank earns its interest on
the money, so the rate of a portfolio is the average **weighted** by the
outstanding: the sum of `rate x outstanding`, divided by the sum of
`outstanding`. Two loans show the difference:

| loan | outstanding | interest_rate | rate x outstanding |
|---|---|---|---|
| L1 | 1,000 | 10.0 | 10,000 |
| L2 | 9,000 | 5.0 | 45,000 |
| sum | 10,000 | | 55,000 |

The plain average is (10 + 5) / 2 = 7.5. The weighted average is 55,000 / 10,000
= 5.5: closer to 5, the rate of the big loan.

There is no `agg` function for it, so it takes two steps: first a helper column
`rate_x_out` on every row, then, in each group, its sum divided by the sum of
the outstanding. SQL: `SUM(interest_rate * outstanding) / SUM(outstanding)`.

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2"], "product": ["investment", "investment"],
                      "outstanding": [1000, 9000], "interest_rate": [10.0, 5.0]})
small["rate_x_out"] = small["interest_rate"] * small["outstanding"]    # the helper column
sums = small.groupby("product")[["rate_x_out", "outstanding"]].sum()   # two sums per group
sums["rate_x_out"] / sums["outstanding"]                               # 55000 / 10000 = 5.5
```

On the loan portfolio, the plain and the weighted rate of each product, side by
side:

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)

loans["rate_x_out"] = loans["interest_rate"] * loans["outstanding_eur"]
rates = loans.groupby("product").agg(
    avg_rate=("interest_rate", "mean"),
    sum_rate_x_out=("rate_x_out", "sum"),
    total=("outstanding_eur", "sum"),
)
rates["weighted_rate"] = rates["sum_rate_x_out"] / rates["total"]
rates[["avg_rate", "weighted_rate"]].round(2)
```

In project finance the plain average is 7.57 %, but the money earns 7.21 %: the
large loans of this product have lower rates.

### 1.8. Sort the result {#sort-the-result}

A grouped table is sorted by its key. For a report, sort it by a result with
`sort_values` (session 11), and take the top N with `head(n)`. The 3 largest
groups of product x stage:

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)

by_stage = loans.groupby(["product", "stage"], as_index=False).agg(total=("outstanding_eur", "sum"))
by_stage.sort_values("total", ascending=False).head(3)
```

SQL: `ORDER BY total DESC FETCH FIRST 3 ROWS ONLY`. (pandas also has
[`nlargest`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.nlargest.html):
`by_stage.nlargest(3, "total")` gives the same rows. We do not need it:
`sort_values` with `head` does the same.)

## Practice 1: case 1, the portfolio by product {#practice-1}

Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)).
The cases are **Jupyter notebooks** in `13-grouping/practice/`. Choose
the kernel: **Select Kernel** (top right) > **Python Environments** > the `.venv` of
the repository, and run the **Setup** cell first.

**Case 1** - `case1-portfolio-by-product.ipynb`, **40 min**: the table "the
portfolio by product" of the monthly report. The amounts in EUR (the code of
session 11 is given); the number of loans, the total and the average rate of
each product; the weighted average rate; product x stage as a flat table; the
products with more than 5 % in stage 3 (`HAVING`); the reconciliation with the
whole portfolio; and, optional, the same table by currency (7 steps).

Then we discuss the errors and the different solutions (about 8 min).

## 2. Demo 2: `transform` and `pivot_table` {#demo-2}

**Part 2 of the session.** A short demo (about 25 min), then you solve
[case 2](#practice-2) alone.

### 2.1. The group total on every row: `transform` {#the-group-total-on-every-row-transform}

The share of each loan in its product - "this loan is 5 % of all the mortgages" -
needs two numbers on the same row: the outstanding of the loan, and the total
of its product. `agg` gives the totals, but one row for each product, not for
each loan.
[`transform("sum")`](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.transform.html)
calculates the same sum of each group, then writes it on **every row** of that
group. The result has as many rows as the table, in the same order, so it can
be a new column.

On the five loans:

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4", "L5"],
                      "product": ["mortgage", "consumer", "mortgage", "consumer", "overdraft"],
                      "outstanding": [5000, 300, 7000, 200, 100]})
small["product_total"] = small.groupby("product")["outstanding"].transform("sum")
small["share"] = small["outstanding"] / small["product_total"]
small
```

L1 and L3 both get 12000, the total of the mortgages; L1 is 5000 / 12000 =
0.42 of it. SQL: `SUM(outstanding) OVER (PARTITION BY product)`, a window
function. SAS: `PROC SQL` with a `GROUP BY` and a column that is not grouped
(SAS "remerges" the total to every row), or `PROC MEANS` and then a `MERGE`
back.

On the loan portfolio, the share of each loan in its product. The shares of
each product add up to 1:

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)

loans["product_total"] = loans.groupby("product")["outstanding_eur"].transform("sum")
loans["share"] = loans["outstanding_eur"] / loans["product_total"]
print(loans.groupby("product")["share"].sum().round(6).unique())   # [1.]: each product adds up to 1
loans[["loan_id", "product", "outstanding_eur", "product_total", "share"]].head()
```

### 2.2. The trap: `agg` is not a new column {#agg-is-not-a-new-column}

`agg` gives **one row for each group**; `transform` gives **one row for each
row**. Only the second can be a new column:

```python run
loans = pd.read_csv("data/loans.csv")
print(len(loans.groupby("product")["outstanding"].sum()))               # 7: one per product
print(len(loans.groupby("product")["outstanding"].transform("sum")))    # 400: one per loan
```

If you put the result of `sum` into a column, there is **no error**. pandas
matches the rows by their labels ([lecture 9, section 3.2](./09-numpy-pandas-intro.md#a-trap-operations-match-the-labels)):
the labels of the sums are the product names, the labels of `loans` are 0 - 399.
No label matches, so every value of the new column is empty:

```python run
loans = pd.read_csv("data/loans.csv")
loans["product_total"] = loans.groupby("product")["outstanding"].sum()   # wrong: agg, not transform
int(loans["product_total"].isna().sum())                                # 400 empty values
```

When a new column comes out all `NaN`, look for this mistake first.

### 2.3. A report table: `pivot_table` {#a-report-table-pivot-table}

A grouped result with two keys is long: one row for each pair (section 1.3). A
report shows it as a **table**: one key down the rows, the other across the
columns. [`pivot_table`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.pivot_table.html)
makes it in one step. Its four main arguments:

| Argument | What it is | SAS `PROC TABULATE` |
|---|---|---|
| `index` | the column whose values become the rows | the row dimension of `TABLE` |
| `columns` | the column whose values become the columns | the column dimension |
| `values` | the column that is calculated in each cell | `VAR` |
| `aggfunc` | the function: `"sum"`, `"mean"`, `"count"`, ... | `SUM`, `MEAN`, `N` |

On the five loans, the outstanding by product and stage:

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4", "L5"],
                      "product": ["mortgage", "consumer", "mortgage", "consumer", "overdraft"],
                      "stage": [1, 1, 2, 2, 1],
                      "outstanding": [5000, 300, 7000, 200, 100]})
small.pivot_table(index="product", columns="stage", values="outstanding", aggfunc="sum")
```

Each cell is one group of section 1.3. Overdraft has no loan in stage 2, so its
cell is **empty** (`NaN`); because of it, the numbers are shown as `300.0`: a
column with a `NaN` is a float column. In a report, an empty cell means "0":
`fill_value=0` writes 0 there. On the loan portfolio:

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)

loans.pivot_table(index="product", columns="stage", values="outstanding_eur",
                  aggfunc="sum", fill_value=0).round(2)
```

Overdraft, stage 3 is 0, not `NaN`. In Excel this is a pivot table; in SQL you
would need a `CASE WHEN` for each stage.

### 2.4. Totals: `margins=True` {#totals-margins-true}

A report table often has a totals row and a totals column. `margins=True` adds
both; `margins_name="Total"` gives them their name (the default name is
`All`). On the five loans:

```python run
small = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4", "L5"],
                      "product": ["mortgage", "consumer", "mortgage", "consumer", "overdraft"],
                      "stage": [1, 1, 2, 2, 1],
                      "outstanding": [5000, 300, 7000, 200, 100]})
small.pivot_table(index="product", columns="stage", values="outstanding", aggfunc="sum",
                  fill_value=0, margins=True, margins_name="Total")
```

The corner, Total x Total, is 12600: all five loans. On the loan portfolio:

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)

pd.options.display.float_format = "{:,.2f}".format   # no 1.3e+08 (lecture 11, 2.4)
loans.pivot_table(index="product", columns="stage", values="outstanding_eur", aggfunc="sum",
                  fill_value=0, margins=True, margins_name="Total")
```

The corner is 130,704,092.83, the whole portfolio in EUR: the totals row and
the totals column check each other. SAS: `ALL` in `PROC TABULATE`.

The first line of the block only changes how the numbers are shown: without it,
the large totals come out as `1.307041e+08` (the tip of
[lecture 11, section 2.4](./11-select-and-calculate.md#totals-on-a-column)).

### 2.5. Counts: `aggfunc="count"` {#counts-aggfunc-count}

With `aggfunc="count"`, each cell is the number of loans: a two-way `PROC FREQ`
(`tables product * stage`). `count` counts the values of the column in
`values`, so take a column that is never empty, such as `loan_id`
([section 1.4](#size-or-count)):

```python run
loans = pd.read_csv("data/loans.csv")
loans.pivot_table(index="product", columns="stage", values="loan_id", aggfunc="count",
                  fill_value=0, margins=True, margins_name="Total")
```

The corner is 400: all the loans. (pandas also has
[`crosstab`](https://pandas.pydata.org/docs/reference/api/pandas.crosstab.html),
which makes the same count table. We do not need it: `pivot_table` does it.)

### 2.6. By month: `balances_monthly.csv` {#by-month}

A report over time groups by the date. `data/balances_monthly.csv` has the
outstanding and the days past due of each loan at 12 month ends. It has no
currency column, so the USD loans come from `loans.csv` with `isin`, as in the
homework of session 11. Then one `groupby` on `month_end` gives one row for each
month:

```python run
loans = pd.read_csv("data/loans.csv")
usd_ids = loans.loc[loans["currency"] == "USD", "loan_id"]
balances = pd.read_csv("data/balances_monthly.csv")
usd = balances["loan_id"].isin(usd_ids)
balances["outstanding_eur"] = np.where(usd, balances["outstanding"] / 1.1620, balances["outstanding"]).round(2)

pd.options.display.float_format = "{:,.2f}".format   # no 1.3e+08 (lecture 11, 2.4)
balances.groupby("month_end").agg(n_loans=("loan_id", "count"), total=("outstanding_eur", "sum"))
```

The month ends are text in the form `YYYY-MM-DD`, so the order of the text is
the order of the dates. The last month, 2026-09-30, is the date of `loans.csv`:
the same 400 loans and the same total, from another file.

### 2.7. The trap: a total over months {#a-total-over-months}

A balance is a picture of one day. The balance of September plus the balance of
August is not a real amount: the same loans are counted twice. So the totals
**row** of a table by month is meaningless. The DPD bands of session 11, by
month, with `margins=True`:

```python run
loans = pd.read_csv("data/loans.csv")
usd_ids = loans.loc[loans["currency"] == "USD", "loan_id"]
balances = pd.read_csv("data/balances_monthly.csv")
usd = balances["loan_id"].isin(usd_ids)
balances["outstanding_eur"] = np.where(usd, balances["outstanding"] / 1.1620, balances["outstanding"]).round(2)
dpd = balances["days_past_due"]
balances["dpd_band"] = np.select([dpd == 0, dpd <= 30, dpd <= 90], ["0", "1-30", "31-90"], default="90+")

report = balances.pivot_table(index="month_end", columns="dpd_band", values="outstanding_eur",
                              aggfunc="sum", fill_value=0, margins=True, margins_name="Total")
round(float(report.loc["Total", "Total"]), 2)   # about 1.48 billion: 12 month ends added up
```

The portfolio is about 131 million, not 1.48 billion. The totals **column** is
right: in each month it adds up the bands of the same day. So keep the column
and remove the row, with `drop` and `index=` (the row labels to remove):

```python run
loans = pd.read_csv("data/loans.csv")
usd_ids = loans.loc[loans["currency"] == "USD", "loan_id"]
balances = pd.read_csv("data/balances_monthly.csv")
usd = balances["loan_id"].isin(usd_ids)
balances["outstanding_eur"] = np.where(usd, balances["outstanding"] / 1.1620, balances["outstanding"]).round(2)
dpd = balances["days_past_due"]
balances["dpd_band"] = np.select([dpd == 0, dpd <= 30, dpd <= 90], ["0", "1-30", "31-90"], default="90+")

report = balances.pivot_table(index="month_end", columns="dpd_band", values="outstanding_eur",
                              aggfunc="sum", fill_value=0, margins=True, margins_name="Total")
pd.options.display.float_format = "{:,.2f}".format   # no 1.3e+08 (lecture 11, 2.4)
report.drop(index="Total")
```

The same in another way: no `margins`, and the totals column with
`report.sum(axis=1)` ([lecture 11, section 2.5](./11-select-and-calculate.md#across-a-row-axis-1)).

### 2.8. The trap: two levels of column names {#two-levels-of-column-names}

`values` and `aggfunc` can also take a list. Then each column of the result has
a name in **two parts**, for example (`sum`, `1`): the function and the stage.

```python run
loans = pd.read_csv("data/loans.csv")
table = loans.pivot_table(index="product", columns="stage", values="outstanding",
                          aggfunc=["count", "sum"], fill_value=0)
print(table.columns.tolist()[:4])           # each name is a pair
table.round(2)
```

These names are hard to use: `table["sum"][1]` and not `table["sum_1"]`, and
the table is hard to write to Excel. Keep **one value and one function** in each
pivot table; for two figures, make two tables (as in case 2).

::: details Advanced: flatten the column names
If you really need one table, join the two parts of each name into one text:

```python
table.columns = [f"{func}_{stage}" for func, stage in table.columns]
```

The columns are then `count_1`, `count_2`, ..., `sum_3`.
:::

## Practice 2: case 2, the monthly DPD report {#practice-2}

**Case 2** - `case2-monthly-dpd-report.ipynb` (in the same folder as case 1),
**40 min**: the monthly report of the loans that are paid late. The amounts in
EUR and the DPD bands (the code of session 11 is given); the loans and the total
of each month; the share of each loan in its month (`transform`); the report
table month x DPD band with a total column (`pivot_table`); the same with the
number of loans; the 90+ share of each month; and the reconciliation of the
report with the totals of the months (7 steps).

Then we discuss the errors and the different solutions (about 7 min).

## 3. Summary

| Topic | Remember |
|-------|----------|
| `groupby` | [`df.groupby("key")["col"].sum()`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.groupby.html) = `GROUP BY`; split, apply, combine; the result is sorted by the key |
| `agg` | [`agg(n=("loan_id", "count"), total=("outstanding_eur", "sum"))`](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.agg.html) = several aggregates with `AS` |
| Several keys | `groupby(["product", "stage"])`: only the pairs that are in the data; `as_index=False` (or `reset_index()`) for a flat table |
| Counting | `size()` = `COUNT(*)`, every row; `count()` = `COUNT(col)`, only the values that are not empty |
| Empty key | dropped without a warning; `dropna=False` keeps it (SAS `MISSING`); check the total |
| `HAVING` | a mask on the grouped result: `n[n > 60]` |
| Weighted average | a helper column `rate x outstanding`, then `sum / sum` in each group |
| `transform` | [`transform("sum")`](https://pandas.pydata.org/docs/reference/api/pandas.core.groupby.DataFrameGroupBy.transform.html): the group total on every row = `SUM() OVER (PARTITION BY ...)`; `agg` is one row per group - never a new column |
| `pivot_table` | [`pivot_table(index=, columns=, values=, aggfunc=, fill_value=0)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.pivot_table.html) = `PROC TABULATE`; `aggfunc="count"` = a two-way `PROC FREQ` |
| Totals | `margins=True, margins_name="Total"`; over months the totals row is meaningless: `drop(index="Total")` |
| One figure per table | a list in `values` or `aggfunc` gives two-level column names |

## Homework

1. `13-grouping/homework.ipynb` (in the homework repository): **the ratings by
   month** - on `data/ratings_history.csv`: the number of clients of each month;
   the clients by month and rating (`pivot_table`); the average rating of each
   month; the share of the weak ratings (8 - 10) of each month; and the
   reconciliation of the last month with `clients.csv`. Every check must print
   `OK`.
2. The steps of the cases you did not finish in class.
