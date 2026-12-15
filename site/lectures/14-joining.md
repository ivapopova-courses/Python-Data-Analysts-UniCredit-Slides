---
title: 14. Joining
---

# 14. Joining

<div class="lecture-meta">
  <span>Session 14</span><span>practice: <code>14-joining/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- join two tables on a key with `merge` (SQL `JOIN`, SAS `MERGE ... BY`), and choose which rows stay;
- see which rows found a match, as with SAS `IN=`, and find the records without a match;
- join on keys with different names, and keep two columns with the same name apart;
- avoid the trap of a duplicated key, which adds rows and makes every sum too high;
- put tables one under the other with `concat` (SQL `UNION ALL`, SAS `SET a b c`);
- read an error message, catch an error you expect with `try` / `except`, and stop with your own clear message with `raise`.

Today is a **workshop** in two parts. Each part is a short demo on this page,
then a case you solve alone in a notebook, then a discussion:

- **Part 1:** [Demo 1](#demo-1) (`merge`), then
  [Practice 1](#practice-1) (case 1, the expected loss by segment).
- **Part 2:** [Demo 2](#demo-2) (`concat`, `try` / `except`, `raise`), then
  [Practice 2](#practice-2) (case 2, the September payments).

From SQL and SAS to pandas - each loan with the segment and the rating of its
client:

```sql
SELECT l.loan_id, l.outstanding, c.segment, c.rating
FROM loans l
LEFT JOIN clients c ON l.client_id = c.client_id;
```

```sas
proc sort data=loans; by client_id; run;
proc sort data=clients; by client_id; run;
data joined;
  merge loans(in=a) clients(in=b);
  by client_id;
  if a;
run;
```

The same in pandas:

```python run
loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")

joined = loans.merge(clients, on="client_id", how="left", validate="many_to_one")
joined[["loan_id", "outstanding", "segment", "rating"]].head()
```

`merge` is the `JOIN`, `on` is the `ON` (SAS `BY`), `how="left"` is the
`LEFT` (SAS `if a;`), and `validate` checks the key, which neither SQL nor SAS
does for you. Today we take them one by one.

::: info The examples are notebook cells
As in [lecture 9](./09-numpy-pandas-intro.md#work-with-pandas-in-a-jupyter-notebook),
each example is written like a cell of a Jupyter notebook: it shows the value of its
last line, and it reads its file again because it starts from zero.
:::

## 1. Demo 1: `merge` {#demo-1}

**Part 1 of the session.** A short demo (about 25 min), then you solve
[case 1](#practice-1) alone.

### 1.1. Two tables, one key: `merge` {#two-tables-one-key-merge}

The data of a bank is in many tables: the loans in one, the clients in
another. A report needs both on one row: the loan, and the segment of its
client. The column that links the two tables is the **key**: here
`client_id`, which is in both. In SQL you write a `JOIN`; in pandas it is
[`merge`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html):

```python
left_table.merge(right_table, on="client_id", how="left")
```

- the table before the point is the **left** table, the one in the brackets
  is the **right** table;
- `on` is the name of the key column;
- `how` says which rows stay (section 1.2); `"left"` keeps every row of the
  left table.

A small example first: four loans and three clients.

| loan_id | client_id | outstanding |
|---|---|---|
| L1 | C1 | 5000 |
| L2 | C2 | 300 |
| L3 | C1 | 7000 |
| L4 | C9 | 200 |

| client_id | segment |
|---|---|
| C1 | retail |
| C2 | sme |
| C3 | corporate |

For each loan, `merge` looks for its `client_id` in the clients, and puts the
columns of that client next to the loan. L1 and L3 both get C1. L4 has the
client C9, which is not in the clients: with `how="left"` the loan stays, and
its `segment` is empty (`NaN`).

```python run
small_loans = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4"],
                            "client_id": ["C1", "C2", "C1", "C9"],
                            "outstanding": [5000, 300, 7000, 200]})
small_clients = pd.DataFrame({"client_id": ["C1", "C2", "C3"],
                              "segment": ["retail", "sme", "corporate"]})
small_loans.merge(small_clients, on="client_id", how="left")
```

Now the same on the loan portfolio: the 400 loans with their clients. A left
join keeps one row for each loan, so the result has 400 rows again:

```python run
loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")

joined = loans.merge(clients, on="client_id", how="left")
print(len(joined))                          # 400: one row for each loan
joined[["loan_id", "client_id", "outstanding", "segment", "rating"]].head(3)
```

SQL: `SELECT * FROM loans l LEFT JOIN clients c ON l.client_id = c.client_id`.
SAS: a `DATA` step with `MERGE loans clients; BY client_id;` - but SAS needs
both tables sorted by the key first (`PROC SORT`). `merge` does not: the order
of the rows does not matter.

### 1.2. Which rows stay: `how` {#which-rows-stay-how}

`how` decides what happens to the rows that find no match. There are four
kinds, the same as in SQL:

| `how` | SQL | Which rows stay | On the small tables |
|---|---|---|---|
| `"inner"` (the default) | `INNER JOIN` | only the rows with a match on both sides | 3 rows: L1, L2, L3 |
| `"left"` | `LEFT JOIN` | every row of the left table | 4 rows: L4 without a segment |
| `"right"` | `RIGHT JOIN` | every row of the right table | 4 rows: C3 without a loan |
| `"outer"` | `FULL OUTER JOIN` | every row of both tables | 5 rows: L4 and C3 too |

Be careful: without `how`, `merge` makes an **inner** join, and the rows
without a match are lost without a word. The outer join of the small tables
shows all of them:

```python run
small_loans = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4"],
                            "client_id": ["C1", "C2", "C1", "C9"],
                            "outstanding": [5000, 300, 7000, 200]})
small_clients = pd.DataFrame({"client_id": ["C1", "C2", "C3"],
                              "segment": ["retail", "sme", "corporate"]})
small_loans.merge(small_clients, on="client_id", how="outer")
```

The side you start from matters too. Start from the **clients** and join the
loans: a left join keeps every client, also the clients without a loan. So the
result has 407 rows: 400 loans, plus one row for each of the 7 clients who have
no loan.

```python run
loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")

from_clients = clients.merge(loans, on="client_id", how="left")
len(from_clients)                           # 400 loans + 7 clients without a loan
```

### 1.3. Did the row find a match? `indicator=True` {#indicator-true}

In SAS you write `merge loans(in=a) clients(in=b);` and then `if a and not b;`:
the variables `a` and `b` say from which table each row comes. In pandas,
`indicator=True` adds a column `_merge` with the same information:

| `_merge` | The row comes from | SAS |
|---|---|---|
| `both` | both tables: the key was found | `a and b` |
| `left_only` | only the left table | `a and not b` |
| `right_only` | only the right table | `b and not a` |

On the small tables, with an outer join:

```python run
small_loans = pd.DataFrame({"loan_id": ["L1", "L2", "L3", "L4"],
                            "client_id": ["C1", "C2", "C1", "C9"],
                            "outstanding": [5000, 300, 7000, 200]})
small_clients = pd.DataFrame({"client_id": ["C1", "C2", "C3"],
                              "segment": ["retail", "sme", "corporate"]})
small_loans.merge(small_clients, on="client_id", how="outer", indicator=True)
```

With `_merge`, a mask finds the rows without a match. "The clients without a
loan" is a left join from the clients and the rows with `left_only`. This is
called an **anti-join**. SQL: `LEFT JOIN ... WHERE l.loan_id IS NULL`; SAS:
`if a and not b;`. In our data there are 7:

```python run
loans = pd.read_csv("data/loans.csv")
clients = pd.read_csv("data/clients.csv")

found = clients.merge(loans[["loan_id", "client_id"]], on="client_id", how="left", indicator=True)
print(found["_merge"].value_counts())
found.loc[found["_merge"] == "left_only", ["client_id", "segment", "region", "_merge"]]
```

Only two columns of `loans` are joined, so the result stays small. Before a
report, look at `value_counts()` of `_merge`: it shows at once if rows found
no match.

::: details Check yourself: inner and outer
How many rows does `loans.merge(clients, on="client_id", how="inner")` have?
And with `how="outer"`?

Answer: inner 400 - every loan finds its client, and the 7 clients without a
loan are dropped. Outer 407 - the 400 loans plus one row for each of the 7
clients without a loan (`right_only`).
:::

### 1.4. Keys with different names: `left_on`, `right_on` {#left-on-right-on}

::: tip Already done in session 10
A file in the Cyrillic Windows encoding is read with `encoding="cp1251"`:
[lecture 10, section 1.6](./10-reading-and-exploring-data.md#cyrillic-text-the-files-encoding).
:::

Often the key has another name in each table. `clients.csv` has the city of
each client in the column `region` (in Latin letters); the table
`regions_bg.csv` has the same cities in the column `name_en`, with their
Bulgarian name `name_bg`. `left_on` gives the key of the left table,
`right_on` the key of the right table. SQL: `ON c.region = r.name_en`.

```python run
clients = pd.read_csv("data/clients.csv")
regions = pd.read_csv("data/regions_bg.csv", encoding="cp1251")

with_bg = clients.merge(regions, left_on="region", right_on="name_en", how="left", indicator=True)
print(with_bg["_merge"].value_counts())     # all 150 found
with_bg[["client_id", "region", "name_en", "name_bg"]].head(3)
```

Both key columns stay in the result (`region` and `name_en`), with the same
values. Drop one with `drop(columns="name_en")` if you do not need it.

### 1.5. The same column on both sides: `suffixes` {#suffixes}

When both tables have a column with the same name that is **not** the key,
pandas keeps both and adds `_x` (from the left) and `_y` (from the right) to
the names. A payment has a currency, and its loan has a currency too.
`suffixes` gives the two columns clear names:

```python run
payments = pd.DataFrame({"payment_id": ["P1", "P2", "P3"],
                         "loan_id": ["L1", "L2", "L2"],
                         "currency": ["EUR", "USD", "EUR"]})
small_loans = pd.DataFrame({"loan_id": ["L1", "L2"], "currency": ["EUR", "USD"]})

print(payments.merge(small_loans, on="loan_id").columns.tolist())   # currency_x, currency_y
payments.merge(small_loans, on="loan_id", suffixes=("_pay", "_loan"))
```

Now the two currencies can be compared row by row: P3 pays in EUR a loan in
USD. Case 2 looks for these payments.

### 1.6. The trap: a duplicated key multiplies the rows {#a-duplicated-key-multiplies-the-rows}

`merge` makes a row for **each pair** of rows with the same key. If a client
is twice in the clients table, each of its loans is joined twice: the loan is
counted twice, and its amount too. A small example: C1 applied twice, so it
is twice in the table of the people.

```python run
small_loans = pd.DataFrame({"loan_id": ["L1", "L2"], "client_id": ["C1", "C2"],
                            "outstanding": [5000, 300]})
people = pd.DataFrame({"client_id": ["C1", "C1", "C2"],
                       "phone": ["0888 111 222", "0888 111 222", "0877 333 444"]})
joined = small_loans.merge(people, on="client_id", how="left")
print(joined["outstanding"].sum())          # 10300, not 5300: L1 is counted twice
joined
```

The same happens on the loan portfolio. `individuals.csv`, the file of the
individual clients, has three clients twice (two exact copies, and one second
application). Joined to the loans, it gives 405 rows instead of 400, and the
outstanding is 13,519.06 EUR too high:

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)
individuals = pd.read_csv("data/individuals.csv", dtype=str)

joined = loans.merge(individuals, on="client_id", how="left")
print(len(loans), "->", len(joined))        # 400 -> 405
round(float(joined["outstanding_eur"].sum() - loans["outstanding_eur"].sum()), 2)
```

Nothing warns you. SQL gives the extra rows without a word, and SAS `MERGE`
writes at most a NOTE in the log. In a report this is a wrong number that
looks right.

### 1.7. Check the key: `validate` {#check-the-key-validate}

`validate` tells `merge` what the key must look like on each side. If the
data does not fit, `merge` **stops with an error** instead of adding rows:

| `validate` | The left table | The right table | Example |
|---|---|---|---|
| `"one_to_one"` | each key once | each key once | a loan and its total payment |
| `"many_to_one"` | a key may repeat | each key once | the loans and their clients |
| `"one_to_many"` | each key once | a key may repeat | the clients and their loans |

For the loans and the people, the right side must have each client once, so
it is `"many_to_one"`. The same join as in section 1.6 now stops with a
`MergeError` (this example stops on purpose):

```python run
loans = pd.read_csv("data/loans.csv")
individuals = pd.read_csv("data/individuals.csv", dtype=str)

loans.merge(individuals, on="client_id", how="left", validate="many_to_one")
```

Read the message from the line `MergeError`: the right table has a key that
is not unique. pandas 3 (this site) also lists the first duplicated ids;
pandas 2.2 does not. To see all of them, with their rows, use `duplicated`
([lecture 10, section 3.3](./10-reading-and-exploring-data.md#distinct-values-missing-values-duplicates)).
With `keep=False` it marks **all** the copies, not only the second one:

```python run
individuals = pd.read_csv("data/individuals.csv", dtype=str)

twice = individuals["client_id"].duplicated(keep=False)
individuals.loc[twice, ["client_id", "phone", "application_date"]].sort_values("client_id")
```

C0056 and C0064 are exact copies; C0039 applied twice. Keep one row for each
client with `drop_duplicates(subset="client_id", keep="last")` (the last
application), and the join gives 400 rows again (case 1, step 6). Write
`validate` in every join you put in a report: it costs one argument.

### 1.8. A chain of joins: the expected loss {#a-chain-of-joins}

A report often needs three or more tables. The expected loss (EL) of a loan
is `PD x LGD x outstanding`: the PD (the probability of default) comes from
the rating of the client, and the LGD (the loss given default) is 45 % here.
So the chain is: loans -> clients (the rating) -> the rating scale (the PD).

| Step | What it does | Rows |
|---|---|---|
| 1 | the PD of each rating: the middle of its band, `(pd_min + pd_max) / 2` | 10 ratings |
| 2 | the loans + the clients, on `client_id` | 400 |
| 3 | + the rating scale, on `rating` | 400 |
| 4 | `el_eur = pd x 0.45 x outstanding_eur` on every row | 400 |
| 5 | the sum of `el_eur` for each segment (`groupby`, session 13) | 3 segments |

The code, with a comment on each line:

```python run
loans = pd.read_csv("data/loans.csv")
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)
clients = pd.read_csv("data/clients.csv")
scale = pd.read_csv("data/rating_scale.csv")

scale["pd"] = (scale["pd_min"] + scale["pd_max"]) / 2           # step 1: the PD of each rating
step2 = loans.merge(clients, on="client_id", how="left", validate="many_to_one")   # step 2
step3 = step2.merge(scale, on="rating", how="left", validate="many_to_one")         # step 3
step3["el_eur"] = step3["pd"] * 0.45 * step3["outstanding_eur"]  # step 4: the EL of each loan
print(len(loans), len(step2), len(step3))                        # 400 400 400: no row lost or added
step3.groupby("segment")["el_eur"].sum().round(2)                # step 5: the EL by segment
```

The `print` line is the habit to keep: count the rows after every join. The
same chain in SQL is two `LEFT JOIN`s in one `SELECT`; in SAS, two `DATA`
steps with `MERGE`, each with its `PROC SORT` before.

### 1.9. Two other ways: `join` and `map` {#join-and-map}

You may see two other ways in code on the internet. `df.join(other)` is
`merge` on the row labels (the index) instead of a column; `merge` does all
we need. And `map` with a dictionary ([lecture 6](./06-dictionaries.md))
looks up one column: `clients["region"].map({"Varna": "VAR", "Ruse": "RSE"})` - fine for
a few values, but a table and `merge` are easier to check.

## Practice 1: case 1, the expected loss by segment {#practice-1}

Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)).
The cases are **Jupyter notebooks** in `14-joining/practice/`. Choose
the kernel: **Select Kernel** (top right) > **Python Environments** > the `.venv` of
the repository, and run the **Setup** cell first.

**Case 1** - `case1-el-by-segment.ipynb`, **40 min**: the expected loss of the
portfolio by client segment. The amounts in EUR (the code of session 11 is
given); the loans with their clients (`validate`, `indicator`); the PD and the
expected loss of each loan; the EL by segment; the clients without a loan
(the anti-join); the retail loans with the phone and the city of the client,
first with the trap of the duplicated clients, then without it; and the
reconciliation of the joins with the portfolio (7 steps).

Then we discuss the errors and the different solutions (about 7 min).

## 2. Demo 2: `concat`, `try` / `except`, `raise` {#demo-2}

**Part 2 of the session.** A short demo (about 28 min), then you solve
[case 2](#practice-2) alone.

### 2.1. One table under the other: `concat` {#one-table-under-the-other-concat}

`merge` puts tables **side by side**: it adds columns. Monthly files need the
other way: the same columns, and the rows of each month **under** the rows of
the month before. In SQL this is `UNION ALL`; in SAS, `SET a b c;` in a `DATA`
step. In pandas it is
[`pd.concat`](https://pandas.pydata.org/docs/reference/api/pandas.concat.html),
which takes a **list** of tables. Two small months of payments:

```python run
july = pd.DataFrame({"loan_id": ["L1", "L2"], "amount": [100.0, 50.0]})
august = pd.DataFrame({"loan_id": ["L1", "L3"], "amount": [100.0, 75.0]})

pd.concat([july, august], ignore_index=True)
```

Each table keeps its own row labels, so without `ignore_index=True` the
labels would be `0, 1, 0, 1`. With it, the rows are numbered again: `0, 1, 2,
3`. On the course data: `fx_rates.xlsx` has one sheet for each month, with the
exchange rates of the working days. Three `read_excel` and one `concat`:

```python run
july = pd.read_excel("data/fx_rates.xlsx", sheet_name="2026-07")
august = pd.read_excel("data/fx_rates.xlsx", sheet_name="2026-08")
september = pd.read_excel("data/fx_rates.xlsx", sheet_name="2026-09")

rates = pd.concat([july, august, september], ignore_index=True)
print(len(july), len(august), len(september), "->", len(rates))   # 23 + 21 + 22 = 66
rates.head(3)
```

### 2.2. A list of names and a loop {#a-list-of-names-and-a-loop}

::: tip Already done
The `for` loop: [lecture 2, section 12](./02-conditions-and-loops.md#syntax-3).
`append` adds an element to a list:
[lecture 3, section 5.3](./03-lists-tuples-sets.md#collect-values-in-a-loop-append).
`sheet_name=None` reads all the sheets into a dictionary:
[lecture 10, section 2.1](./10-reading-and-exploring-data.md#read-excel).
:::

With a new month every month, one variable for each month is too much work.
Put the names of the sheets into a list, read them in a loop, and collect the
tables in another list. After the loop, you can no longer see from which sheet
a row comes: so give each table a column `month` first.
[`assign(month=name)`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.assign.html)
returns a copy of the table with a new column `month`, with the same value
`name` on every row. In SAS, the option `INDSNAME=` of `SET` does this.

```python run
names = ["2026-07", "2026-08", "2026-09"]  # next month: add "2026-10" here
parts = []
for name in names:
    sheet = pd.read_excel("data/fx_rates.xlsx", sheet_name=name)
    parts.append(sheet.assign(month=name))  # each row knows its sheet

rates = pd.concat(parts, ignore_index=True)
print(rates["month"].value_counts().sort_index())
rates.groupby("month")["USD"].mean().round(4)
```

For a new month you change only the list, not the code.

### 2.3. The trap: `concat` matches the columns by name {#concat-matches-the-columns-by-name}

`concat` puts the values of a column under the column with the **same name**.
If one month writes `Amount` and the other `amount`, there is no error: the
result has both columns, and each is empty where the other month has the
values.

```python run
july = pd.DataFrame({"loan_id": ["L1", "L2"], "amount": [100.0, 50.0]})
august = pd.DataFrame({"loan_id": ["L1", "L3"], "Amount": [100.0, 75.0]})

both = pd.concat([july, august], ignore_index=True)
print(both.columns.tolist())                # 3 columns, not 2
both
```

So after a `concat`, check the columns (`columns.tolist()`) and the empty
values (`isna().sum()`). And `concat` keeps every row, also two rows that are
the same - it is `UNION ALL`. For SQL `UNION` (without the copies), add
`drop_duplicates()` after it.

::: details Check yourself: how many empty values?
In the block above, how many values of `both` are empty (`NaN`)?

Answer: 4. The column `amount` is empty in the 2 rows of August, and the
column `Amount` is empty in the 2 rows of July.
:::

### 2.4. An error stops the program {#an-error-stops-the-program}

You have seen many errors since lecture 1. Now a closer look, because today we
catch them and make our own. When Python cannot do what a line asks - the file
is not there, the column does not exist - it cannot go on: it **stops** and
prints a message, the **traceback**. The lines after the error do not run. In
SAS, an `ERROR` in the log stops the step; Python stops the whole cell or
script.

The traceback lists the lines that led to the error, from the first call to
the last. Read it **from the bottom**: the last line has the **type** of the
error, a colon, and the **message**. The types you meet most often:

| Type | When | Example |
|---|---|---|
| `FileNotFoundError` | the file is not there (a wrong name or folder) | `pd.read_csv("data/loan.csv")` |
| `KeyError` | a column or a key that does not exist | `loans["Outstanding"]` |
| `ValueError` | a value that is wrong for the function | `int("12O")` |

A file that does not exist yet - the payments of October (this example stops
on purpose):

```python run
payments = pd.read_csv("data/payments_2026-10.csv")
print("this line does not run")
```

The last line says `FileNotFoundError` and names the file. The `print` did
not run: the error stopped the block.

### 2.5. Catch an error you expect: `try` / `except` {#try-except}

Sometimes you **expect** an error and know what to do: if the file of a month
is missing, say which one and go on with the others. `try` / `except` does
this:

```python
try:
    ...              # the lines that may fail
except FileNotFoundError:
    ...              # what to do if they fail with this type of error
```

Python runs the lines under `try`. If one of them fails with a
`FileNotFoundError`, it does not stop: it jumps to the lines under `except`,
and then goes on after the whole block. If nothing fails, the `except` lines
are skipped. `as error` gives the error a name, so you can print its
message:

```python run
try:
    payments = pd.read_csv("data/payments_2026-10.csv")
    print("read", len(payments), "rows")
except FileNotFoundError as error:
    print("Missing file:", error)
print("the program goes on")
```

On the course data: a list of the files to read, where one name is wrong
(the file of the rating history is `ratings_history.csv`, not `ratings.csv`).
The loop reports the missing file and reads the others:

```python run
names = ["loans", "clients", "ratings", "rating_scale"]
tables = {}
for name in names:
    try:
        tables[name] = pd.read_csv(f"data/{name}.csv")
    except FileNotFoundError:
        print("Missing:", name, "- skipped")

for name, table in tables.items():
    print(name, table.shape)
```

Catch **only the type you expect**. An `except:` without a type catches every
error, also your own mistakes: a typo in a variable name (`NameError`) would
look like "the file is missing", and you would look for the problem in the
wrong place.

### 2.6. A bad line in a file: `ParserError` {#a-bad-line-in-a-file}

`read_csv` stops with a `ParserError` when a line of the file has more
fields than the header. The payment file of September has one such line. The
type of this error belongs to pandas, so it is written `pd.errors.ParserError`:

```python run
try:
    payments = pd.read_csv("data/payments_2026-09.csv")
except pd.errors.ParserError as error:
    print("Bad line:", error)
```

The message names the line: 152 (the header is line 1). One bad line should
not stop a monthly job. `on_bad_lines="warn"` reads the file, skips the bad
lines, and prints a warning for each one, so you know what was skipped
(`"skip"` skips them without a word - not a good idea):

```python run
payments = pd.read_csv("data/payments_2026-09.csv", on_bad_lines="warn")
len(payments)                               # 278 payments; line 152 is skipped
```

The warning is printed like an error, but the block goes on: 278 rows.

### 2.7. Your own check: `raise` {#your-own-check-raise}

Section 1.6 showed a join that adds rows without any error. You can make the
error yourself: check the result, and if it is wrong, **stop** with a clear
message. `raise ValueError("...")` stops the program exactly like an error of
Python, with your type and your message. In SAS you write
`PUT "ERROR: ..."` and then `ABORT`.

A small example: an amount must not be negative (this example stops on
purpose):

```python run
amount = -50.0
if amount < 0:
    raise ValueError(f"the amount is negative: {amount}")
print("the amount is fine")
```

With `amount = 50.0` the `if` is false, nothing is raised, and the `print`
runs. On the loan portfolio, a check after the join of section 1.6 (this
example stops on purpose):

```python run
loans = pd.read_csv("data/loans.csv")
individuals = pd.read_csv("data/individuals.csv", dtype=str)

joined = loans.merge(individuals, on="client_id", how="left")
if len(joined) != len(loans):
    raise ValueError(f"the join changed the rows: {len(loans)} -> {len(joined)}")
print("the join kept the rows")
```

In your own work, put such a check after each join and before each total you
send: two lines that stop a wrong report.

### 2.8. `validate` with `try` / `except`: say which keys {#validate-with-try-except}

The `MergeError` of `validate` (section 1.7) says that a key repeats. In
pandas 2.2 it does not say which one; pandas 3 lists only the first ones. With
`try` / `except` you can print all the duplicated ids, in your own words,
before the program stops. `raise` alone, without anything after it, inside an `except`
block, raises the same error again: the program still stops (this example
stops on purpose):

```python run
loans = pd.read_csv("data/loans.csv")
individuals = pd.read_csv("data/individuals.csv", dtype=str)

try:
    joined = loans.merge(individuals, on="client_id", how="left", validate="many_to_one")
except pd.errors.MergeError:
    ids = individuals.loc[individuals["client_id"].duplicated(), "client_id"]
    print("individuals.csv has these clients twice:", ids.tolist())
    raise                                   # stop with the same MergeError
```

The output first shows the three ids, then the `MergeError`. Whoever reads the
log sees at once what to fix in the file.

## Practice 2: case 2, the September payments {#practice-2}

**Case 2** - `case2-september-payments.ipynb` (in the same folder as case 1),
**40 min**: which payments of September can be booked, which go back, and
which loans did not pay. The file with its bad line (`try` / `except`,
`on_bad_lines`); the amounts and the dates (`errors="coerce"`, session 12);
the payments with their loans (`suffixes`, `indicator`, `validate`); the reason
of each bad payment (`np.select`); the good payments in EUR; the loans without
a payment (the anti-join); and the payments back onto the loans, with checks
that stop with `raise` (7 steps).

Then we discuss the errors and the different solutions (about 5 min).

## 3. Summary

| Topic | Remember |
|-------|----------|
| `merge` | [`left.merge(right, on="key", how="left")`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.merge.html) = `LEFT JOIN ... ON`; SAS `MERGE ... BY` without `PROC SORT` |
| `how` | `"inner"` (the default: the rows without a match are lost), `"left"`, `"right"`, `"outer"` |
| `indicator=True` | the column `_merge`: `both`, `left_only`, `right_only` = SAS `IN=`; the anti-join: `left_only` |
| Other key names | `left_on="region", right_on="name_en"`; both columns stay |
| Same column name | `_x` / `_y`, or `suffixes=("_pay", "_loan")` |
| Duplicated key | multiplies the rows and the sums, without a warning; count the rows after every join |
| `validate` | `"many_to_one"`, `"one_to_one"`, `"one_to_many"`: stops with a `MergeError` if the key repeats |
| `concat` | [`pd.concat([a, b, c], ignore_index=True)`](https://pandas.pydata.org/docs/reference/api/pandas.concat.html) = `UNION ALL`, SAS `SET a b c`; the columns are matched by name; `assign(month=name)` = `INDSNAME=` |
| Errors | read the last line of the traceback: the type and the message |
| `try` / `except` | `except FileNotFoundError as error:` - only the type you expect, never a bare `except:` |
| Bad lines | `pd.errors.ParserError`; `on_bad_lines="warn"` skips them and says which |
| `raise` | `raise ValueError("message")`: your own check stops the program (SAS `ABORT`); `raise` alone in `except` raises the same error again |

## Homework

1. `14-joining/homework.ipynb` (in the homework repository): **the exchange
   rates by month, and the cities in Latin** - the sheets of `fx_rates.xlsx`
   from a list of names, one of them missing (`try` / `except`, `concat`); the
   average USD rate of each month; the USD payments of case 2 with the average
   rate of their month (`merge` on the month), against the fixed rate; why a
   join on the date does not work; and the cities of homework 12 in Latin, with
   a join to `regions_bg.csv`. Every check must print `OK`.
2. The steps of the cases you did not finish in class.
