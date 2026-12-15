---
title: 15. From the database to the report
---

# 15. From the database to the report

<div class="lecture-meta">
  <span>Session 15</span><span>practice: <code>15-database-to-report/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- connect to a database from Python and get the answer of an SQL query as a DataFrame;
- give the values of a query as parameters (`:name`, as in Oracle), never written into the SQL;
- decide what to do in SQL and what in pandas, and not add up EUR and USD;
- keep the values that change every month in one parameters cell (SAS `%LET`);
- round in the right place, and show numbers in a format without changing them;
- write one or several tables to an Excel file, and read the file back to check it.

Today is a **workshop** in two parts. Each part is a short demo on this page,
then a case you solve alone in a notebook, then a discussion:

- **Part 1:** [Demo 1](#demo-1) (SQL from Python), then
  [Practice 1](#practice-1) (case 1, from the database).
- **Part 2:** [Demo 2](#demo-2) (numbers and Excel), then
  [Practice 2](#practice-2) (case 2, the monthly report in Excel).

Your real process at work is: a query -> a table -> some processing -> an
Excel file. From SQL and SAS to pandas - the loans to watch (stage 2 or 3) in
EUR, by segment, into Excel:

```sas
%let cur = EUR;
%let min_stage = 2;
proc sql;
  create table watch as
  select c.segment, count(*) as loans, sum(l.outstanding) as outstanding
  from risk.loans l join risk.clients c on l.client_id = c.client_id
  where l.currency = "&cur" and l.stage >= &min_stage
  group by c.segment;
quit;
proc export data=watch outfile="watch.xlsx" dbms=xlsx replace; run;
```

The same in Python:

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
watch = pd.read_sql("""
    SELECT c.segment, COUNT(*) AS loans, SUM(l.outstanding) AS outstanding
    FROM loans l JOIN clients c ON l.client_id = c.client_id
    WHERE l.currency = :cur AND l.stage >= :min_stage
    GROUP BY c.segment
""", con, params={"cur": "EUR", "min_stage": 2})
con.close()
watch.to_excel("watch.xlsx", index=False)
watch
```

The SQL is the one you know. Python only opens the connection (`connect`),
sends the query and gets the answer as a DataFrame (`read_sql`), and writes
the Excel file (`to_excel`). Today we take these steps one by one.

::: info The examples are notebook cells
As in [lecture 9](./09-numpy-pandas-intro.md#work-with-pandas-in-a-jupyter-notebook),
each example is written like a cell of a Jupyter notebook: it shows the value of its
last line. Each one starts from zero, so it opens its own connection to the database.
:::

## 1. Demo 1: SQL from Python {#demo-1}

**Part 1 of the session.** A short demo (about 27 min), then you solve
[case 1](#practice-1) alone.

### 1.1. Python, a driver, the database {#python-a-driver-the-database}

Until now the data came from CSV and Excel files. At the bank it is in a
database, and you get it with SQL. Python does not talk to a database by
itself: it needs a **driver**, a module that knows the language of one kind of
database. Each kind of database has its own driver:

```text
your notebook  ->  the driver  ->  the database
  (pandas)          sqlite3        data/portfolio.db  (SQLite: a database in one file)
                    oracledb       the Oracle server of the bank
```

- **SQLite** is a small database that is a single file. Its driver,
  `sqlite3`, comes with Python: nothing to install. We use it in class:
  `data/portfolio.db` has the same loans, clients and rating scale as the CSV
  files, and one more table, `ratings_history` (the rating of each client at
  the end of each month).
- **Oracle**, the database of the bank, has the driver `oracledb`. The SQL is
  almost the same; only the connection is different
  ([section 1.9](#oracle)).

A **connection** is your session with the database: what you get when you
log in with SQL Developer, or with a SAS `LIBNAME risk ORACLE ...;`. You open
it once, send many queries through it, and close it at the end.

### 1.2. Connect: `sqlite3.connect` {#connect}

`import sqlite3` loads the driver. `sqlite3.connect(file)` opens a connection
to the database in that file, and gives an object that stands for the
connection: we call it `con`. Every query goes through `con`.

The first question is: which tables does the database have? SQLite keeps the
list of its tables in a table of its own, `sqlite_master` (in Oracle: the
view `USER_TABLES`). Working with a database is always the same three steps:

| Step | What it does | In SQL Developer |
|---|---|---|
| 1. `sqlite3.connect(file)` | opens the connection: `con` | you log in |
| 2. `pd.read_sql(query, con)` | sends the query, gets the answer as a DataFrame | you run a query, the grid shows the answer |
| 3. `con.close()` | closes the connection | you log out |

[`pd.read_sql`](https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html)
is the function of pandas that runs a query (more in section 1.3). The three
steps in code:

```python run
import sqlite3                                   # the driver of SQLite (it comes with Python)

con = sqlite3.connect("data/portfolio.db")       # 1. open the connection (log in)
tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type = 'table'", con)   # 2. the query
con.close()                                      # 3. close the connection (log out)
tables                                           # the answer: a DataFrame
```

Four tables. `con.close()` closes the connection: after it, a query on `con`
stops with an error. In a notebook you open the connection at the start, run
all your queries, and close it when you have no more.

::: warning A wrong file name gives an empty database
If the file does not exist, `sqlite3.connect` does not stop: it makes a new,
empty database with that name. The error comes only with the first query:
`no such table: loans`. Then check the name and the folder of the file.
:::

### 1.3. A query into a DataFrame: `pd.read_sql` {#read-sql}

`pd.read_sql(query, con)` takes two things: the SQL as a string, and the
connection. It sends the query, waits for the answer, and puts it into a
DataFrame, with the names of the columns of the `SELECT`. A small table
first, the rating scale (10 rows):

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
scale = pd.read_sql("SELECT rating, grade, pd_min, pd_max FROM rating_scale", con)
con.close()
scale
```

The same for the whole table `loans`. A query of several lines goes into a
string with three quotes, `"""..."""`: you can write it as you write it in
SQL Developer.

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
loans = pd.read_sql("""
    SELECT loan_id, client_id, product, currency, outstanding, stage
    FROM loans
""", con)
con.close()
print(loans.shape)                               # 400 rows, 6 columns
loans.head(3)
```

SAS: `PROC SQL` with `CREATE TABLE loans AS SELECT ...`. There is no cursor and
no loop over the rows: the whole answer comes at once, as a table.

### 1.4. Values as parameters: `:name` {#parameters}

The values in a query change from one report to the next: the stage, the
currency, the month. You do not write them into the SQL. You write a
**parameter**: a name with a colon in front, such as `:cur`. The values come
in `params=`, a dictionary ([lecture 6](./06-dictionaries.md#a-key-and-a-value)):
its keys are the names without the colon. The database puts each value in
its place.

A small example first: the ratings from 8 on.

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
weak = pd.read_sql("SELECT rating, grade, description FROM rating_scale WHERE rating >= :min_rating",
                   con, params={"min_rating": 8})
con.close()
weak
```

Now the loans the risk team watches: stage 2 or 3, in EUR. The query has two
parameters:

```python run
import sqlite3

query = """
    SELECT loan_id, product, currency, outstanding, stage
    FROM loans
    WHERE stage >= :min_stage AND currency = :cur
"""
con = sqlite3.connect("data/portfolio.db")
eur_watch = pd.read_sql(query, con, params={"min_stage": 2, "cur": "EUR"})
usd_watch = pd.read_sql(query, con, params={"min_stage": 2, "cur": "USD"})
con.close()
print(len(eur_watch), "EUR loans,", round(eur_watch["outstanding"].sum(), 2), "EUR")
print(len(usd_watch), "USD loans")
```

The query is written once; only the dictionary changes: 72 EUR loans
(20,568,122.35 EUR) and 5 USD loans. This is the macro variable of SAS:
`%let cur = EUR;` and `where currency = "&cur"` in `PROC SQL`. The names with a
colon, `:cur`, work the same way in Oracle (SQL Developer asks you for their
values when you run such a query).

### 1.5. The trap: a value in an f-string {#a-value-in-an-f-string}

::: tip Already done in lecture 1
An f-string puts values into a text: `f"Hello, {name}"`
([lecture 1, section 13.1](./01-intro-syntax-types.md#joining-is-hard-to-read)).
:::

It looks easier to put the value into the SQL with an f-string. It even works
for a simple value:

```python run
import sqlite3

region = "Sofia"
query = f"SELECT client_id, segment, region FROM clients WHERE region = '{region}'"
print(query)                                     # the SQL that goes to the database
con = sqlite3.connect("data/portfolio.db")
found = pd.read_sql(query, con)
con.close()
len(found)
```

But a value can have a quote in it: a name like O'Brien, a text from a file.
It is not a region here: the point is the quote. The quote closes the text
of the SQL too early, and the query breaks:

```python run
import sqlite3

region = "O'Brien"
query = f"SELECT client_id, segment, region FROM clients WHERE region = '{region}'"
print(query)
con = sqlite3.connect("data/portfolio.db")
pd.read_sql(query, con)
```

The error of the database comes first, `sqlite3.OperationalError: near
"Brien": syntax error`: it read `'O'` as the text, and then did not know what
`Brien'` is. pandas then stops with its own `DatabaseError`, with the same
message and the SQL that failed.

Worse, a value can change the query itself. With the value `x' OR '1'='1`
the SQL becomes:

```sql
SELECT client_id, segment, region FROM clients WHERE region = 'x' OR '1'='1'
```

`'1'='1'` is always true, so this query gives all 150 clients. This is
**SQL injection**: a value that is read as SQL. With a value from a user or a
file, someone could read data they must not see.

A parameter is never read as SQL: the database gets the text of the query and
the value apart. The same two values, as parameters:

```python run
import sqlite3

query = "SELECT client_id, segment, region FROM clients WHERE region = :region"
con = sqlite3.connect("data/portfolio.db")
for region in ["O'Brien", "x' OR '1'='1"]:
    found = pd.read_sql(query, con, params={"region": region})
    print(region, "->", len(found), "clients")   # no such region: 0 clients, no error
con.close()
```

So: **values always as parameters.** The f-string stays for what is not a
value of the query: a file name, a title. One limit: a parameter can only be a
value. The name of a table or of a column cannot be one (`SELECT * FROM :table`
does not work).

::: details Check yourself: what can be a parameter?
In which of these places can you write a parameter such as `:x`?
`WHERE month_end = ...`, `FROM ...`, `WHERE stage IN (2, ...)`,
`ORDER BY ...`.

**Answer:** only where a value goes: the month end and the stage in the `IN`
list. `FROM` needs a table name and `ORDER BY` a column name; these must be
in the text of the query.
:::

### 1.6. The types: dates come as text: `parse_dates` {#parse-dates}

A CSV file has no types, and `read_csv` guesses them. A database has types,
but SQLite has no type for a date: it keeps the dates as text, such as
`'2026-03-15'`. So the dates come into pandas as text too:

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
loans = pd.read_sql("SELECT loan_id, start_date, outstanding FROM loans", con)
con.close()
loans.dtypes
```

`parse_dates=["start_date"]` turns the listed columns into dates, as
[`pd.to_datetime`](./12-cleaning-columns.md#text-to-a-date-to-datetime-with-a-format)
does (session 12). Then `dt.year` works, and so do the comparisons of dates:

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
loans = pd.read_sql("SELECT loan_id, start_date, outstanding FROM loans", con,
                    parse_dates=["start_date"])
con.close()
print(loans["start_date"].dtype)
print((loans["start_date"].dt.year == 2026).sum(), "loans started in 2026")
```

111 loans started in 2026. Oracle has a `DATE` type: such a column comes into
pandas as a date already. Look at `dtypes` after every new query anyway. A
number kept as text in the database comes as text too: `pd.to_numeric`
([lecture 10, section 4.3](./10-reading-and-exploring-data.md#text-to-numbers-to-numeric)).

### 1.7. A `JOIN` in SQL {#a-join-in-sql}

::: tip Already done in session 14
`merge` joins two DataFrames, `validate` checks the key, and a duplicated key
multiplies the rows:
[lecture 14, section 1.8](./14-joining.md#a-chain-of-joins).
:::

When the tables are in the database, the database can do the join, and only
the result comes to Python. A small example first: three loans with the
segment and the region of their client.

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
three = pd.read_sql("""
    SELECT l.loan_id, l.client_id, c.segment, c.region
    FROM loans l
    JOIN clients c ON l.client_id = c.client_id
    WHERE l.loan_id IN ('L000001', 'L000002', 'L000003')
""", con)
con.close()
three
```

Now the table of session 14, in one query: every loan with the segment, the
region and the rating of its client, and the PD band of the rating:

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
joined = pd.read_sql("""
    SELECT l.*, c.segment, c.region, c.rating, s.pd_min, s.pd_max
    FROM loans l
    JOIN clients c ON l.client_id = c.client_id
    JOIN rating_scale s ON c.rating = s.rating
""", con)
con.close()
print(joined.shape)                              # 400 loans: no loan lost or doubled
joined.columns.tolist()
```

400 rows: as many as loans. SQL has no `validate`: count the rows after
every join, in SQL as in pandas. `l.*` means all the columns of `loans`.

### 1.8. What in SQL, what in pandas {#what-in-sql-what-in-pandas}

You can do much of the work in either place. A simple rule:

| In SQL (the database) | In pandas (your notebook) |
|---|---|
| filter the rows (`WHERE`) | clean the columns: EGN, phones, dates (session 12) |
| join the big tables (`JOIN`) | the checks, the bands, `np.where` / `np.select` |
| add up the big tables (`GROUP BY`) | the cross tables (`pivot_table`) |
| | the Excel file |

The reason: a bank table can have millions of rows. When the database
filters and adds up, only the small result goes over the network to your
computer. What SQL does badly, or what you check step by step, you do in
pandas.

**The trap, in both:** the outstanding is in EUR and in USD. A small example:
two loans, 100 EUR and 116.20 USD:

```python run
two = pd.DataFrame({"currency": ["EUR", "USD"], "outstanding": [100.00, 116.20]})
print(two["outstanding"].sum())                  # 216.2 - EUR and USD added up: wrong
usd = two["currency"] == "USD"
print(np.where(usd, two["outstanding"] / 1.1620, two["outstanding"]).sum())   # 200.0 EUR
```

A plain `SUM(outstanding)` in SQL makes the same mistake. `CASE WHEN` converts
the USD loans first, with the rate as a parameter (`:rate`):

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
sums = pd.read_sql("""
    SELECT SUM(outstanding) AS mixed,
           SUM(CASE WHEN currency = 'USD' THEN outstanding / :rate
                    ELSE outstanding END) AS in_eur
    FROM loans
""", con, params={"rate": 1.1620})
loans = pd.read_sql("SELECT currency, outstanding FROM loans", con)
con.close()
usd = loans["currency"] == "USD"
in_eur = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)
print(f"SQL, plain SUM:  {sums.loc[0, 'mixed']:,.2f}")    # EUR + USD: wrong
print(f"SQL, CASE WHEN:  {sums.loc[0, 'in_eur']:,.2f}")
print(f"pandas, in EUR:  {in_eur.sum():,.2f}")            # each loan rounded first
```

The plain sum, 131,370,708.60, adds EUR and USD. With `CASE WHEN` it is
130,704,092.80, and pandas gives 130,704,092.83: 3 cents more, because pandas
rounded each loan to 2 decimals first (the rounding: section 2.3).

### 1.9. Oracle: the connection at the bank {#oracle}

::: info Oracle: only to read, not in class
At the bank the data is in Oracle. **Ask your IT first whether you may
connect to it from Python**, and with which account (one that may only read).
The connection needs two packages: `oracledb` (the driver; not in the
`requirements.txt` of the course) and SQLAlchemy (it makes one object, the
**engine**, that pandas uses for all the connections). The rest is what you
learned today: the same `read_sql`, the same `:name` parameters.

```python
import os

import pandas as pd
from sqlalchemy import URL, create_engine

url = URL.create(
    "oracle+oracledb",                           # Oracle, with the driver oracledb
    username=os.environ["ORACLE_USER"],          # the user and the password come from
    password=os.environ["ORACLE_PASSWORD"],      # environment variables, not from the code
    host="db.bank.local", port=1521,             # the server: ask your IT
    query={"service_name": "RISK"},
)
engine = create_engine(url)
loans = pd.read_sql("SELECT * FROM loans WHERE currency = :cur", engine, params={"cur": "EUR"})
```

**The password is never in the code.** A notebook is copied, sent and saved
in Git, and a password in it goes with it. An **environment variable** is a
value that your computer keeps outside the code: you set it once (Windows:
"Edit environment variables for your account"), and `os.environ["NAME"]`
reads it.
:::

## Practice 1: case 1, from the database {#practice-1}

Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)).
The cases are **Jupyter notebooks** in `15-database-to-report/practice/`. Choose
the kernel: **Select Kernel** (top right) > **Python Environments** > the `.venv` of
the repository, and run the **Setup** cell first.

**Case 1** - `case1-from-the-database.ipynb`, **40 min**: your daily SQL,
from Python. Connect to `portfolio.db` and list its tables; the loans to
watch in EUR and in USD, with parameters; the loans with their client and
rating, joined in SQL; the totals by product, once with `GROUP BY` and once
with `groupby`; the ratings of one month, with the month as a parameter; and
the reconciliation of the DataFrame with the database, before you close the
connection (6 steps).

Then we discuss the errors and the different solutions (about 5 min).

## 2. Demo 2: numbers and Excel {#demo-2}

**Part 2 of the session.** A short demo (about 25 min), then you solve
[case 2](#practice-2) alone.

### 2.1. The parameters cell {#the-parameters-cell}

A monthly report is the same code every month, with a few other values: the
date, the exchange rate, the LGD. Put these values into one cell at the top
of the notebook, the **parameters cell**. Next month you change only this
cell and run the notebook again. It is the `%LET` of SAS:
`%let report_date = 2026-09-30;`.

The names are in capital letters: in Python this says "a value that is set
once and does not change in the code". The values of the course report are
in `data/report_config.json` (a settings file): you type them in.

```python run
import sqlite3

# ---- the parameters: change only this cell next month ----
REPORT_DATE = "2026-09-30"
USD_PER_EUR = 1.1620
LGD = 0.45

file_name = f"portfolio_{REPORT_DATE}.xlsx"      # an f-string: fine for a file name
con = sqlite3.connect("data/portfolio.db")
ratings = pd.read_sql("SELECT * FROM ratings_history WHERE month_end = :month_end",
                      con, params={"month_end": REPORT_DATE})   # a value in SQL: a parameter
con.close()
print(file_name)
print(len(ratings), "ratings at", REPORT_DATE)
```

The same `REPORT_DATE` is used twice: in an f-string for the name of the
file, and as a parameter in the SQL. Never the other way around.

### 2.2. How numbers are shown: `float_format` {#float-format}

::: tip Already done in session 11
`pd.options.display.float_format = "{:,.2f}".format` shows all floats with a
thousands separator and 2 decimals, without `1.3e+08`
([lecture 11, section 2.4](./11-select-and-calculate.md#totals-on-a-column)).
:::

It changes only how the numbers are **shown**. The numbers themselves keep all
their decimals:

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
by_currency = pd.read_sql("SELECT currency, SUM(outstanding) AS outstanding FROM loans GROUP BY currency", con)
con.close()
pd.options.display.float_format = "{:,.2f}".format   # only the display
display(by_currency)                             # shown with 2 decimals
print(by_currency.loc[0, "outstanding"])         # the value itself: all its decimals
```

`display(x)` shows a table in the middle of a cell, the way the last line of a
cell is shown (Jupyter has it without an import). The value itself ends in
`...47999991`: this is how a computer keeps 126,589,180.48, with a tiny error
far after the cent
([lecture 1, section 14.1](./01-intro-syntax-types.md#why-0-1-0-2-is-not-0-3)).

### 2.3. `round` changes the data; where to round {#where-to-round}

`round(2)` is different: it changes the values. A number rounded to 2
decimals has lost its other decimals for good. This matters for the totals:
**the sum of rounded values is not the rounded sum.** A small example: three
amounts.

```python run
amounts = pd.Series([1.004, 2.004, 3.004])
print(round(amounts.sum(), 2))                   # add up, then round: 6.01
print(amounts.round(2).sum())                    # round each, then add up: 6.0
```

Each rounding lost 0.004; together, more than a cent. On the portfolio, the
expected loss (EL) of each loan is `PD x LGD x outstanding_eur`
([lecture 14, section 1.8](./14-joining.md#a-chain-of-joins)):

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
loans = pd.read_sql("""
    SELECT l.loan_id, l.currency, l.outstanding, s.pd_min, s.pd_max
    FROM loans l
    JOIN clients c ON l.client_id = c.client_id
    JOIN rating_scale s ON c.rating = s.rating
""", con)
con.close()
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)
loans["el_eur"] = (loans["pd_min"] + loans["pd_max"]) / 2 * 0.45 * loans["outstanding_eur"]

print(round(loans["el_eur"].sum(), 2))           # round at the end:   1,133,440.29
print(round(loans["el_eur"].round(2).sum(), 2))  # round each loan:    1,133,440.19
```

10 cents apart, from the same data. Neither is wrong: you must decide where to
round, and do it the same way every month. If your Python report replaces a SAS
report, round where the SAS program rounds, or the two reports will not
match. In the cases: the amount in EUR of each loan is rounded (the bank keeps
the amounts in cents); the EL is rounded only in the totals.

::: details Check yourself: one cent too much
A report shows the EL by segment, each rounded to 2: 592,052.74, 80,108.29
and 461,279.26. Their sum is 1,133,440.29, the same as the total. The same
report by product, rounded the same way, may add up to one cent more or less
than the total. Why?

**Answer:** each segment or product total is rounded on its own, so each one
may lose or gain up to half a cent. With 3 segments the errors happen to
cancel out; with 7 products they may not. Round the total from the data,
not from the rounded parts.
:::

### 2.4. Format a table in the notebook: `style.format` {#style-format}

`float_format` is one format for all the floats. A report table often needs a
format for each column: the amounts with 2 decimals, the shares as percents.
[`df.style.format`](https://pandas.pydata.org/docs/reference/api/pandas.io.formats.style.Styler.format.html)
takes a dictionary: a column name -> its format. `"{:,.2f}"` is the format of
an f-string: a thousands separator, 2 decimals; `"{:.1%}"` shows `0.711` as
`71.1%`.

```python run varies
import sqlite3

con = sqlite3.connect("data/portfolio.db")
loans = pd.read_sql("""
    SELECT c.segment, l.currency, l.outstanding
    FROM loans l JOIN clients c ON l.client_id = c.client_id
""", con)
con.close()
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)
by_segment = loans.groupby("segment", as_index=False)["outstanding_eur"].sum()
by_segment["share"] = by_segment["outstanding_eur"] / by_segment["outstanding_eur"].sum()
by_segment.style.format({"outstanding_eur": "{:,.2f}", "share": "{:.1%}"})
```

This is SAS `FORMAT` with `PROC REPORT`. The format is only for the notebook:
`by_segment` keeps its numbers, and an Excel file gets the numbers, not the
format.

### 2.5. A table to Excel: `to_excel` {#to-excel}

[`to_excel`](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_excel.html)
writes a DataFrame to an Excel file (SAS `PROC EXPORT ... DBMS=XLSX`). Excel
files need the package `openpyxl`; it is in the `requirements.txt` of the
course. A small table first, written and read back:

```python run
small = pd.DataFrame({"segment": ["corporate", "retail", "sme"], "loans": [54, 242, 104]})
small.to_excel("small.xlsx", sheet_name="by segment")
pd.read_excel("small.xlsx")                      # what Excel shows
```

**The trap:** the file has one more column, `Unnamed: 0`, with `0, 1, 2`. By
default `to_excel` writes the row labels (the index) too, as column A. For a
table whose row labels are only `0, 1, 2`, write `index=False`:

```python run
small = pd.DataFrame({"segment": ["corporate", "retail", "sme"], "loans": [54, 242, 104]})
small.to_excel("small.xlsx", sheet_name="by segment", index=False)
pd.read_excel("small.xlsx")
```

Keep the index only when it has meaning: the product names of a pivot table
(case 2, step 6).

### 2.6. Several sheets: `pd.ExcelWriter` {#several-sheets}

A report has several tables, one sheet each. `to_excel("file.xlsx")` would
write a new file each time, with only the last table. To write several sheets
into one file, open the file once with `pd.ExcelWriter`, and give each
`to_excel` the open file (`writer`) and its own sheet name. SAS: `ODS EXCEL`
with `OPTIONS(SHEET_NAME=...)` before each table.

```python run
import sqlite3

con = sqlite3.connect("data/portfolio.db")
loans = pd.read_sql("""
    SELECT c.segment, c.region, l.currency, l.outstanding
    FROM loans l JOIN clients c ON l.client_id = c.client_id
""", con)
con.close()
usd = loans["currency"] == "USD"
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / 1.1620, loans["outstanding"]).round(2)
by_segment = loans.groupby("segment", as_index=False)["outstanding_eur"].sum()
by_region = loans.groupby("region", as_index=False)["outstanding_eur"].sum()

with pd.ExcelWriter("portfolio.xlsx") as writer:
    by_segment.to_excel(writer, sheet_name="by segment", index=False)
    by_region.to_excel(writer, sheet_name="by region", index=False)
print("written")
```

`with ... as writer:` opens the file and calls it `writer`; the indented lines
write into it; at the end of the `with` block the file is saved and closed.

### 2.7. Read the file back: the check {#read-the-file-back}

::: tip Already done in session 10
`pd.read_excel(file, sheet_name=None)` reads all the sheets into a dictionary:
the name of a sheet -> its table
([lecture 10, section 2.1](./10-reading-and-exploring-data.md#read-excel)).
:::

Never send a file you have not opened. Read it back with Python: are all the
sheets there, and does each one add up to the total of the data? A small file
with two sheets of the same 600 EUR, written and read back:

```python run
by_segment = pd.DataFrame({"segment": ["corporate", "retail", "sme"], "outstanding_eur": [300.0, 100.0, 200.0]})
by_product = pd.DataFrame({"product": ["mortgage", "overdraft"], "outstanding_eur": [450.0, 150.0]})
with pd.ExcelWriter("check.xlsx") as writer:
    by_segment.to_excel(writer, sheet_name="by segment", index=False)
    by_product.to_excel(writer, sheet_name="by product", index=False)

book = pd.read_excel("check.xlsx", sheet_name=None)
print(list(book))                                # the names of the sheets
for name, table in book.items():                 # each sheet: its total
    print(name, table["outstanding_eur"].sum())
```

Both sheets add up to 600, the total of the data. In case 2 the same check
must give 130,704,092.83 for every sheet. If a sheet gives another number, a
table lost or doubled some loans.

### 2.8. The trap: the file is open in Excel {#the-file-is-open-in-excel}

You look at the report in Excel, find a mistake, fix the code and run it
again. On Windows, Python cannot write a file that is open in Excel:

```text
PermissionError: [Errno 13] Permission denied: 'portfolio_2026-09-30.xlsx'
```

Close the file in Excel and run the cell again. In a report that others run,
catch the error with `try` / `except`
([lecture 14, section 2.5](./14-joining.md#try-except)) and say what to do:

```python run
small = pd.DataFrame({"segment": ["corporate", "retail", "sme"], "loans": [54, 242, 104]})
file_name = "portfolio_2026-09-30.xlsx"
try:
    small.to_excel(file_name, index=False)
    print("Saved:", file_name)
except PermissionError:
    print("Cannot write", file_name, "- is it open in Excel? Close it and run this cell again.")
```

Here the file is not open, so it is saved. On the site there is no Excel; on
your computer, try it: open the file in Excel and run the cell.

## Practice 2: case 2, the monthly report in Excel {#practice-2}

**Case 2** - `case2-report-in-excel.ipynb` (in the same folder as case 1),
**40 min**: the monthly report of the portfolio, from the database to the
Excel file. The parameters cell; the loans from the database, in EUR, with the
EL; the tables by segment and by region; the cross table of product and stage
with totals (`pivot_table`, session 13); the Excel file with three sheets; and
the reconciliation: the file read back, each sheet against the total (7
steps).

Then we discuss the errors and the different solutions (about 8 min).

## 3. Summary

| Topic | Remember |
|-------|----------|
| Driver | `sqlite3` (in Python) for SQLite, `oracledb` for Oracle |
| Connection | `con = sqlite3.connect("data/portfolio.db")`; many queries; `con.close()` at the end |
| A query | [`pd.read_sql(query, con)`](https://pandas.pydata.org/docs/reference/api/pandas.read_sql.html) gives a DataFrame; `"""..."""` for SQL of several lines |
| Parameters | `WHERE currency = :cur`, `params={"cur": "EUR"}` - the same `:name` as in Oracle; SAS `&cur` |
| f-string in SQL | never for a value: a quote breaks it, SQL injection; only values can be parameters, not table or column names |
| Dates from SQLite | text; `parse_dates=["start_date"]`; check `dtypes` |
| SQL or pandas | filter, join and add up the big tables in SQL; clean, check, pivot and write Excel in pandas; never `SUM` EUR and USD together |
| Oracle | `oracledb` + SQLAlchemy `create_engine`; the password in an environment variable, never in the code; ask your IT |
| Parameters cell | the values of the month at the top, in capitals (SAS `%LET`); an f-string for a file name |
| Format or round | `float_format`, `style.format` change only the display; `round` changes the data; the sum of rounded values is not the rounded sum |
| Excel | `to_excel(file, sheet_name=..., index=False)`; several sheets: `with pd.ExcelWriter(file) as writer:`; read it back with `sheet_name=None` |
| File open in Excel | `PermissionError` on Windows: close it, or catch it with `try` / `except` |

## Homework

1. `15-database-to-report/homework.ipynb` (in the homework repository): **the
   report of one region** - the region is a parameter of the query
   (`:region`); the loans of Sofia in EUR, with the EL; the tables by segment
   and by product; an Excel file with two sheets, its name with the region and
   the date, read back to check it; then the same report for Varna, by
   changing only the parameters cell. Every check must print `OK`.
2. The steps of the cases you did not finish in class.
