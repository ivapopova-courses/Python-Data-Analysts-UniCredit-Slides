---
title: 16. Final case
---

# 16. Final case

<div class="lecture-meta">
  <span>Session 16</span><span>practice: <code>16-final-case/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- go through a whole monthly process alone: from the database and two messy
  files to a report in Excel;
- choose the tool for each step - SQL or pandas, a function with `apply` or a
  `.str` method - and say why;
- check your own work at each step, so that no loan and no euro is lost on the
  way;
- write the process so that it runs again next month with only a new
  parameters cell.

Today there is **no demo**: everything was taught in sessions 11 - 15. You do
the whole process alone, in two notebooks, and after each one we compare the
different solutions:

- **Part 1:** [Practice 1](#practice-1) (case 1, from the sources to one
  table), then a discussion.
- **Part 2:** [Practice 2](#practice-2) (case 2, from the table to the
  report), then a discussion.

This is the end of the road from SQL and SAS. The first sheet of today's
report - the portfolio by segment in EUR, with the expected loss (EL) - in
SAS:

```sas
%let usd_per_eur = 1.1620;
%let lgd = 0.45;
proc sql;
  create table loans as
  select l.*, c.segment, s.pd_min, s.pd_max
  from risk.loans l
       join risk.clients c on l.client_id = c.client_id
       join risk.rating_scale s on c.rating = s.rating;
quit;
data loans;
  set loans;
  if currency = "USD" then outstanding_eur = round(outstanding / &usd_per_eur, 0.01);
  else outstanding_eur = outstanding;
  el_eur = (pd_min + pd_max) / 2 * &lgd * outstanding_eur;
run;
proc means data=loans n sum;
  class segment;
  var outstanding_eur el_eur;
run;
```

The same in Python, with the tools of sessions 11 - 15:

```python run
import sqlite3
import numpy as np

USD_PER_EUR = 1.1620                     # the parameters cell (session 15)
LGD = 0.45

con = sqlite3.connect("data/portfolio.db")
loans = pd.read_sql("""
    SELECT l.*, c.segment, s.pd_min, s.pd_max
    FROM loans l
    JOIN clients c ON l.client_id = c.client_id
    JOIN rating_scale s ON c.rating = s.rating
""", con)                                # the JOIN in SQL (session 15)
con.close()

usd = loans["currency"] == "USD"         # EUR and USD (session 11)
loans["outstanding_eur"] = np.where(usd, loans["outstanding"] / USD_PER_EUR, loans["outstanding"]).round(2)
loans["el_eur"] = (loans["pd_min"] + loans["pd_max"]) / 2 * LGD * loans["outstanding_eur"]
loans.groupby("segment", as_index=False).agg(          # GROUP BY (session 13)
    loans=("loan_id", "size"),
    outstanding_eur=("outstanding_eur", "sum"),
    el_eur=("el_eur", "sum"),
).round(2)
```

This is one sheet of five. Today you make all five, and before that you
bring in the individual clients and the payments of the month, which are not
in the database and are not clean.

::: info The example is a notebook cell
As in [lecture 9](./09-numpy-pandas-intro.md#work-with-pandas-in-a-jupyter-notebook),
the example is written like a cell of a Jupyter notebook: it shows the value of its
last line.
:::

## 1. The task: the report of the month {#the-task}

It is the end of September 2026. The risk committee gets the report of the
portfolio on 30.09.2026: one Excel file, `portfolio_2026-09-30.xlsx`, with
five sheets. Each sheet is for someone who needs it:

| Sheet | What is in it | Who needs it |
|---|---|---|
| `by segment` | for each segment: the loans, the outstanding in EUR, the EL, the amount paid in September | the risk committee |
| `DPD` | segment x days past due (`0`, `1-30`, `31-90`, `90+`), the outstanding in EUR, with totals | the risk committee |
| `retail by age` | the retail loans by the age of the client (under 30, 30 - 49, 50+, unknown), and how many clients have a mobile phone | the retail team |
| `watch list` | the loans in stage 2 or 3 that paid nothing in September, the largest first, the EGN masked | the collection team |
| `rejected payments` | the payments of September that could not be booked, with the reason | the back office |

The parameters of the report are the date `2026-09-30`, the exchange rate
`1.1620` USD for one EUR, and the LGD `0.45`.

## 2. The process: from the sources to the report {#the-process}

The data comes from three sources, and two of them are messy, as at the bank:

| Source | What is in it | What is wrong with it |
|---|---|---|
| `data/portfolio.db` (the database) | the tables `loans`, `clients`, `rating_scale` | nothing: the database checks its own data |
| `data/individuals.csv` | the individual clients: EGN, phone, application date | copies, a client who applied twice, EGNs and phones in several formats |
| `data/payments_2026-09.csv` | the payments of September | a bad line, amounts and dates that are not numbers or dates, payments that cannot be booked |

The whole process is a chain of steps, the same chain as in your daily work:
read -> clean -> join -> check -> calculate -> group -> report. Today it is
split into two notebooks. Case 1 ends with one table, one row per loan, with
everything the report needs. Case 2 starts from that table and ends with the
Excel file.

```text
portfolio.db ---------+
individuals.csv ------+--> case 1: one table (400 loans) --> case 2: five tables --> portfolio_2026-09-30.xlsx
payments_2026-09.csv -+
```

The steps, and where each one was taught:

| Case | Step | What you do | Session |
|---|---|---|---|
| 1 | 1 | the parameters cell; the loans with their client and rating, in one SQL `JOIN` | 15 |
| 1 | 2 | the individuals: copies out, the EGN clean and checked, the age, the mobile phone, one row per client | 12, 14 |
| 1 | 3 | the payments: the bad line, the amounts and dates, the reason of each rejected payment, the paid amount of each loan in EUR | 14 |
| 1 | 4 | the paid amounts on the loans (`merge` with `validate`) | 14 |
| 1 | 5 | the individuals on the loans (`indicator`): which loans found their client | 14 |
| 1 | 6 | the checks that stop (`raise`); save the table | 14 |
| 2 | 1 | the amounts in EUR, the EL, the DPD band | 11, 14 |
| 2 | 2 | the table by segment | 13 |
| 2 | 3 | segment x DPD band, with totals and counts (`pivot_table`) | 13 |
| 2 | 4 | the retail loans by age band (`np.select`) | 11, 13 |
| 2 | 5 | the watch list, sorted, the EGN masked | 11, 12 |
| 2 | 6 | the Excel file with five sheets; read it back, every table adds up | 15 |

::: tip Already taught - the links are in each step
Each step of the notebooks names the section where its tools were taught,
with a link: `read_sql` with parameters, the `JOIN` in SQL, `to_excel` with
several sheets ([lecture 15](./15-database-to-report.md)); `merge`,
`validate`, `indicator`, `try` / `except`, `raise` ([lecture 14](./14-joining.md));
`groupby`, `pivot_table` ([lecture 13](./13-grouping.md)); the EGN, the
phones, the dates, `errors="coerce"` ([lecture 12](./12-cleaning-columns.md));
`np.where`, `np.select`, `sort_values` ([lecture 11](./11-select-and-calculate.md)).
:::

## 3. How to work today {#how-to-work}

You work alone, as you will at work after the course. A few rules make it
easier:

- **Read the whole step first,** then write the code. The description says
  which variables to make; the check cell after it finds the rest itself.
- **Look at the result after every line you are not sure of:** the shape, the
  first rows, a sum. The checks tell you only *that* something is wrong; a
  look at the data tells you *what*.
- **Stuck for more than 5 minutes?** Open the link of the step, or ask. It is
  better to finish the chain than to make one step perfect.
- **Write each value once.** The date, the rate and the LGD are in the
  parameters cell; everything else is calculated from them or from the data.
  A number typed twice is a number you forget to change next month.
- **At the end of each case, Restart and Run All.** A notebook that runs only
  in the order you clicked is not a process.

While you work, think about the questions below. After each case we compare
the answers of the group: there is often more than one right solution.

- **Case 1:** do you join and filter in SQL or in pandas, and why? Do you
  check the EGN with a function and `apply`, or with `.str` and `np.where`?
  Which application of the client C0039 do you keep? A payment dated
  `30.09.2026` is a real date in the wrong format: do you reject it or repair
  it - and who should decide?
- **Case 2:** where do you round, and does the EL rounded for each loan add up
  to the EL of the total? What do you change to make the report of October?

## Practice 1: case 1, from the sources to one table {#practice-1}

Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)).
The cases are **Jupyter notebooks** in `16-final-case/practice/`. Choose the
kernel: **Select Kernel** (top right) > **Python Environments** > the `.venv` of
the repository, and run the **Setup** cell first.

**Case 1** - `case1-sources-to-table.ipynb`, **65 min**: the parameters cell
and the loans from the database, in one SQL `JOIN`; the individual clients,
clean, with the age and the mobile phone, one row per client; the payments of
September, the rejected ones with their reason and the paid amount of each
loan; the two joins to the loans, with `validate`; and the checks that stop
the notebook if a join lost or doubled anything, before you save the table
(6 steps).

Then we compare the different solutions (about 8 min).

## Practice 2: case 2, from the table to the report {#practice-2}

**Case 2** - `case2-table-to-report.ipynb` (in the same folder as case 1),
**65 min**: it starts from the table of case 1 (a file in
`16-final-case/practice/steps/`, the same for everyone). The amounts in EUR,
the EL and the DPD band; the tables by segment, by segment and DPD band, and
the retail loans by age; the watch list; and the Excel file with five sheets,
read back to check that every table adds up (6 steps).

Then we compare the solutions, and talk about what comes next (about 7 min).

## 4. Summary

The process of today, and the tools of each step:

| Step | Tools | Session |
|------|-------|---------|
| Parameters | one cell at the top, names in capitals (SAS `%LET`); an f-string for a file name, `params` for a value in SQL | 15 |
| Read | `pd.read_sql` with a `JOIN`; `read_csv` with `dtype=str` for codes, `on_bad_lines="skip"` or `try` / `except` | 10, 14, 15 |
| Clean | `.str.replace`, `zfill`, `str.fullmatch`, `apply` with your own function; `to_numeric` / `to_datetime` with `errors="coerce"` | 12 |
| Deduplicate | `drop_duplicates()`, `drop_duplicates(subset=..., keep="last")` | 10, 14 |
| Join | `merge` with `how`, `validate`, `indicator`, `suffixes` | 14 |
| Check | `if ...: raise ValueError(...)`: the rows and the totals before and after | 14 |
| Calculate | `np.where`, `np.select`, columns from columns; round each loan, sum, round the total | 11, 15 |
| Group | `groupby(..., as_index=False).agg(...)`, `pivot_table(..., margins=True)` | 13 |
| Report | `sort_values`, a masked EGN; `pd.ExcelWriter` + `to_excel`; read the file back | 11, 12, 15 |

**After the course.** Take one report you make every month with SQL, SAS or
Excel, and write it as a notebook in the same steps: a parameters cell, the
query, the cleaning, the checks that stop, the tables, the Excel file. Run it
next to the old process for a month or two, until the numbers are the same.
The [pandas user guide](https://pandas.pydata.org/docs/user_guide/index.html)
and the pages of this course stay online.

## Homework

1. `16-final-case/homework.ipynb` (in the homework repository), **optional**:
   **the report of one segment** - the segment is a parameter of the query
   (`:segment`); the SME loans with their payments of September, in EUR, with
   the EL and the DPD band; the table by DPD band and the watch list; an Excel
   file with two sheets, its name with the segment and the date, read back to
   check it; then the same report for the corporate segment, by changing only
   the parameters cell. Every check must print `OK`.
2. The steps of the two cases you did not finish in class.
