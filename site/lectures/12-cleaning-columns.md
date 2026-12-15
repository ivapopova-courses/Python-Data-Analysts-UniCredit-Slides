---
title: 12. Cleaning columns
---

# 12. Cleaning columns

<div class="lecture-meta">
  <span>Session 12</span><span>practice: <code>12-cleaning-columns/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- read codes such as the EGN and the phone as text, and put back a lost leading zero;
- clean a whole text column at once with `.str` and a regex;
- check each EGN with your own function and `apply`, and find the sex and the birth date in it;
- bring phone numbers to one format and tell a mobile from a landline with `np.select`;
- read dates written in several formats, remove the time, and write a date as text;
- add a period to a date, find the month end, and calculate the age in full years.

Today is a **workshop** in two parts. Each part is a short demo on this page,
then a case you solve alone in a notebook, then a discussion:

- **Part 1:** [Demo 1](#demo-1) (text columns: the EGN and the phones), then
  [Practice 1](#practice-1) (case 1, EGN and phones).
- **Part 2:** [Demo 2](#demo-2) (dates and missing values), then
  [Practice 2](#practice-2) (case 2, application dates and ages).

Our data today is `data/individuals.csv`: the application forms of our individual
clients, with the EGN (the Bulgarian personal number), the phone, the birth date
that the client wrote, and the date of the application. It is messy on purpose,
as such data often is.

From SQL and SAS to pandas - the EGN without spaces and dashes, with 10 digits,
and the declared birth date as a real date:

```sql
SELECT client_id,
       LPAD(REGEXP_REPLACE(egn, '[ -]', ''), 10, '0') AS egn_clean,
       TO_DATE(birth_date_declared, 'DD.MM.YYYY') AS birth_date
FROM individuals;
```

```sas
data clean;
  set individuals;
  egn_clean = put(input(compress(egn, ' -'), 10.), z10.);
  birth_date = input(birth_date_declared, ddmmyy10.);
  format birth_date ddmmyyp10.;
run;
```

The same in pandas:

```python run
import pandas as pd

people = pd.read_csv("data/individuals.csv", dtype={"egn": str, "phone": str})
people["egn_clean"] = people["egn"].str.replace(r"[ -]", "", regex=True).str.zfill(10)
people["birth_date"] = pd.to_datetime(people["birth_date_declared"], format="%d.%m.%Y")
people[["client_id", "egn", "egn_clean", "birth_date"]].head()
```

Each line has one job: `dtype` keeps the codes as text, `str.replace` is the
`REGEXP_REPLACE` (SAS `COMPRESS`), `str.zfill` is the `LPAD` with zeros (SAS
`Z10.`), and `to_datetime` with a `format` is the `TO_DATE` (SAS `INPUT` with
an informat). Today we take them one by one.

::: info The examples are notebook cells
As in [lecture 9](./09-numpy-pandas-intro.md#work-with-pandas-in-a-jupyter-notebook),
each example is written like a cell of a Jupyter notebook: it shows the value of its
last line, and it reads its file again because it starts from zero.
:::

## 1. Demo 1: text columns - the EGN and the phones {#demo-1}

**Part 1 of the session.** A short demo (about 25 min), then you solve
[case 1](#practice-1) alone.

### 1.1. Codes are text: `dtype=str` and `zfill` {#codes-are-text}

::: tip Already done in session 10
Ids and codes are read as text with `dtype={"col": str}`:
[lecture 10, section 1.4](./10-reading-and-exploring-data.md#ids-are-text).
:::

An EGN is not a number: nobody adds two EGNs. It is a **code** of 10 digits, and
it can start with `0` (a client born in the 2000s, or in a year such as 1904). If
a program reads it as a number, the leading zero is lost, because the number
`0449072094` is the same as `449072094`. A small file with two EGNs shows it:

```python run
import io

text = """client_id,egn
C1,0449072094
C2,8102242315
"""
print("egn as a number:")
print(pd.read_csv(io.StringIO(text)))
print()
print("egn as text:")
print(pd.read_csv(io.StringIO(text), dtype={"egn": str}))
```

In our file this already happened before we got it: the system that made the
file read some EGNs as numbers. Three EGNs have only 9 digits, for example the
one of `C0052`:

```python run
people = pd.read_csv("data/individuals.csv", dtype={"egn": str, "phone": str})
people.loc[people["client_id"] == "C0052", ["client_id", "egn"]]
```

The zero cannot come back by reading the file again: it must be added. Python
has a string method for this, [`zfill`](https://docs.python.org/3/library/stdtypes.html#str.zfill)
("fill with zeros"): `s.zfill(n)` adds zeros **on the left** until the text has
`n` characters. A text that is already long enough stays as it is. It is SAS
`PUT(INPUT(x, 10.), Z10.)` (`Z10.` is a format for numbers, so the text is first
read as a number), and SQL `LPAD(x, 10, '0')`:

```python run
print("4 characters:", "17".zfill(4))
print("the lost zero is back:", "449072094".zfill(10))
print("already 10, no change:", "8102242315".zfill(10))
```

On a whole column it is `str.zfill(10)` - the next section shows what `.str` is.

### 1.2. `.str`: a string method on every value {#str-a-string-method-on-every-value}

::: tip Already done in sessions 7 and 10
The string methods `strip`, `upper`, `lower`, `replace` and slicing `s[:2]`:
[lecture 7, section 2](./07-text-processing.md#upper-lower-title) and
[section 4](./07-text-processing.md#replace). `.str` on the column names:
[lecture 10, section 1.3](./10-reading-and-exploring-data.md#clean-column-names).
:::

A string method such as `strip` works on **one** text. A column has many.
[`.str`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.html) in
front of the method runs it on **every** value of the column and gives a new
column with the results. An empty value (`NaN`) stays empty; there is no error.
Three phones as a small example:

```python run
phones = pd.Series([" 0888 123 456 ", "02 981 2345", None])
print("strip on each value:")
print(phones.str.strip())
print()
print("the length of each value (SQL LENGTH):")
print(phones.str.len())
print()
print("the first 2 characters (SQL SUBSTR(x, 1, 2)):")
print(phones.str.strip().str[:2])
```

The result of `phones.str.strip()` is again a column, so the next string method
needs its own `.str` in front. Without it, `phones.str.strip()[:2]` gives the
first 2 **rows** of the column, not the first 2 characters of each value.

| pandas | SQL | SAS |
|---|---|---|
| `col.str.strip()` | `TRIM(col)` | `STRIP(col)` |
| `col.str.len()` | `LENGTH(col)` | `LENGTH(col)` |
| `col.str[:2]` | `SUBSTR(col, 1, 2)` | `SUBSTR(col, 1, 2)` |
| `col.str.zfill(10)` | `LPAD(col, 10, '0')` | `PUT(INPUT(col, 10.), Z10.)` |

On our file: how long are the EGNs? `value_counts(dropna=False)` counts the
empty values too:

```python run
people = pd.read_csv("data/individuals.csv", dtype={"egn": str, "phone": str})
people["egn"].str.len().astype("Int8").value_counts(dropna=False)
```

`Int8` is a small whole-number type that allows missing values, like `Int64`
from [lecture 10, 4.5](./10-reading-and-exploring-data.md#whole-numbers-with-missing-values-int64),
but for numbers from -128 to 127. Without it, the lengths are shown as `10.0`.

Only 10 is right. 9 is a lost zero. 11 and 13 are EGNs with spaces or a dash
inside (`810224 2315` and `810224-2315` have 11 characters, `89 07 14 1800` has
13), and `<NA>` is an empty EGN.

### 1.3. `str.replace` with a regex {#str-replace-with-a-regex}

::: tip Already done in session 8
The regex grammar: `[ -]` (one of these characters), `\d`, `{n}`, `^`, `|`, and
`re.sub`: [lecture 8, section 2](./08-regular-expressions.md#one-character) and
[section 3.3](./08-regular-expressions.md#sub-replace).
:::

[`str.replace(pattern, new, regex=True)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.replace.html)
is `re.sub` on every value: it replaces each match of `pattern` with the text
`new`. For the EGN we write `str.replace(r"[ -]", "", regex=True)`: the pattern
`r"[ -]"` means "a space or a dash", and `new` is `""`, so each space and dash is
removed. With `"/"` as `new`, `"810224 2315"` would become `"810224/2315"`. It is
Oracle `REGEXP_REPLACE`, and SAS `COMPRESS(egn, ' -')` (or `PRXCHANGE`).

**The trap: `regex=True`.** Without it, the pattern is **plain text**: pandas
looks for the 4 characters `[ -]`, finds them nowhere, and changes nothing - with
no error. (This is the default since pandas 2; before, it was the other way.)

```python run
egns = pd.Series(["810224 2315", "810224-2315", "8102242315"])
print("a pattern, regex=True: works:")
print(egns.str.replace(r"[ -]", "", regex=True))
print()
print("plain text: no change:")
print(egns.str.replace(r"[ -]", ""))
```

Now the whole cleaning of the EGN: remove the spaces and dashes, then add the
lost zero. After it, the only length left is 10 (and the empty values):

```python run
people = pd.read_csv("data/individuals.csv", dtype={"egn": str, "phone": str})
people["egn_clean"] = people["egn"].str.replace(r"[ -]", "", regex=True).str.zfill(10)
people["egn_clean"].str.len().value_counts(dropna=False)
```

The order matters: first remove, then fill. A 9-digit EGN written with a dash,
`44907-2094`, already has 10 characters, so `zfill(10)` first would add nothing.

### 1.4. The shape of a value: `str.fullmatch` {#the-shape-of-a-value-str-fullmatch}

10 characters are not yet 10 **digits**. [`str.fullmatch(pattern)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.fullmatch.html)
gives `True` when the **whole** value fits the pattern (`re.fullmatch` of
[lecture 8, section 3.1](./08-regular-expressions.md#search-match-fullmatch-where-must-the-pattern-fit)).
`r"\d{10}"` is "exactly 10 digits".

**The trap: an empty value.** In pandas 2.2 a text column has the type
`object`, and for an empty value `str.fullmatch` gives not `False` but an empty
value (`None` or `NaN`): we do not know. Such a mask stops `loc` and `np.select`
with an error. pandas 3 (this site) has a real text type and gives `False`.
`na=False` says "an empty value does not fit", and gives `False` in both
versions. Below, `dtype=object` makes the column of the type of pandas 2.2, so
that you see the trap here too:

```python run
egns = pd.Series(["8102242315", "810224231X", None], dtype=object)   # as in pandas 2.2
print("without na: the empty one gives None:")
print(egns.str.fullmatch(r"\d{10}"))
print()
print("na=False: the empty one gives False:")
print(egns.str.fullmatch(r"\d{10}", na=False))
```

On our file, before and after the cleaning of 1.3:

```python run
people = pd.read_csv("data/individuals.csv", dtype={"egn": str, "phone": str})
people["egn_clean"] = people["egn"].str.replace(r"[ -]", "", regex=True).str.zfill(10)
print("10 digits, as given:", people["egn"].str.fullmatch(r"\d{10}", na=False).sum())
print("10 digits, cleaned:", people["egn_clean"].str.fullmatch(r"\d{10}", na=False).sum())
```

SQL: `REGEXP_LIKE(egn, '^\d{10}$')`; SAS: `PRXMATCH('/^\d{10}$/', egn)`.

### 1.5. Your own function on a column: `apply` {#your-own-function-on-a-column-apply}

::: tip Already done in session 4
Functions with `def` and `return`: [lecture 4, section 2](./04-functions.md#syntax).
:::

The right shape is not enough either: a digit may be typed wrong. The last digit
of an EGN is a **check digit**, calculated from the first 9. No `.str` method
knows this rule, so we write it as our own function, then run it on the column.

The rule, in three steps, on the EGN `8102242315`:

| Step | What | On `8102242315` |
|---|---|---|
| 1 | multiply each of the first 9 digits by its weight 2, 4, 8, 5, 10, 9, 7, 3, 6 | 16, 4, 0, 10, 20, 18, 21, 9, 6 |
| 2 | add the products up and take the remainder of the division by 11 | 104 % 11 = 5 |
| 3 | a remainder of 10 becomes 0; the EGN is valid if the result is its 10th digit | 5 = 5: valid |

The function, with a comment on each line:

```python run
WEIGHTS = [2, 4, 8, 5, 10, 9, 7, 3, 6]

def egn_ok(egn):
    if pd.isna(egn):                         # an empty EGN: not valid
        return False
    if len(egn) != 10 or not egn.isdigit():  # not 10 digits: not valid
        return False
    total = 0
    for i in range(9):                       # step 1: the first 9 digits
        total += int(egn[i]) * WEIGHTS[i]    #   the digit times its weight
    remainder = total % 11                   # step 2: the remainder of the division by 11
    if remainder == 10:                      # step 3: 10 becomes 0
        remainder = 0
    return remainder == int(egn[9])          # the same as the 10th digit?

print("a valid EGN:", egn_ok("8102242315"))
print("the last digit is wrong:", egn_ok("8102242316"))
print("empty:", egn_ok(None))
```

`pd.isna(x)` is `True` when **one** value is empty (`None` or `NaN`). It is the
same test as `col.isna()`, but for a single value, as here inside the function,
where `egn` is one text and not a column.

[`apply(func)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.apply.html)
calls the function **once for each value** of the column and gives a new column
with the results. Note: `apply(egn_ok)`, not `apply(egn_ok())` - we give the function
itself, pandas calls it.

```python run
WEIGHTS = [2, 4, 8, 5, 10, 9, 7, 3, 6]

def egn_ok(egn):
    if pd.isna(egn) or len(egn) != 10 or not egn.isdigit():
        return False
    total = 0
    for i in range(9):
        total += int(egn[i]) * WEIGHTS[i]
    remainder = total % 11
    if remainder == 10:
        remainder = 0
    return remainder == int(egn[9])

people = pd.read_csv("data/individuals.csv", dtype={"egn": str, "phone": str})
people["egn_clean"] = people["egn"].str.replace(r"[ -]", "", regex=True).str.zfill(10)
people["egn_valid"] = people["egn_clean"].apply(egn_ok)
people["egn_valid"].value_counts()
```

`apply(func)` calls `func` once per row in Python. That per-row handoff between pandas and Python adds overhead on every single item. It is fine for thousands of rows, but slow for millions. Use it
only when no `.str` method, `np.where` or `np.select` does the job.

### 1.6. The sex from the EGN {#the-sex-from-the-egn}

The 9th digit of an EGN tells the sex: **even** for a man, odd for a woman.
`astype(int)` makes it a number, and `% 2` is `0` for an even number. Then
[`np.where`](https://numpy.org/doc/stable/reference/generated/numpy.where.html)
chooses the text (tip: [lecture 9, section 2.8](./09-numpy-pandas-intro.md#np-where-case-when-with-two-branches)):

```python run
import numpy as np

egns = pd.DataFrame(["8102242315", "8909181289", "0449072094"], columns=["EGN"])

egns["digit9"] = egns["EGN"].str[8].astype(int)  # the 9th digit
egns["sex"] = np.where(egns["digit9"] % 2 == 0, "male", "female")

egns
```

Only a **valid** EGN gives a sure answer. Also, `astype(int)` stops with an
error on an empty EGN (an empty value is not a number). In case 1 you calculate
the sex only on the rows with a valid EGN, with one `loc` ([lecture 11, section 1.6](./11-select-and-calculate.md#change-a-filtered-table)); the other rows stay
empty.

### 1.7. Masking for a report {#masking-for-a-report}

A list that goes out of the bank must not show the full EGN. The first 6 digits
(the birth date) and four stars are enough to tell the clients apart:
`str[:6]` plus a text. `+` on two text columns, or on a column and a text, joins
the texts, like SQL `||`:

```python run
egns = pd.Series(["8102242315", "0449072094", None])
egns.str[:6] + "****"                         # SQL: SUBSTR(egn, 1, 6) || '****'
```

### 1.8. Phones: one format {#phones-one-format}

The same phone can be written as `0888 123 456`, `088-812-3456`,
`+359888123456` or `00359888123456`. To compare them, or to call, we need one
format: digits only, starting with `0`. Two replaces do it:

1. remove the spaces and the dashes, as for the EGN;
2. replace the country code `+359` or `00359` **at the start** by `0`.

`^` in the pattern means "only at the start", and `|` means "or". The `+` needs
a `\` in front, because `+` alone means "one or more" in a regex. The brackets
`(...)` keep the two codes together, so that `^` is for both of them. Without
them, `^\+359|00359` means "`+359` at the start, or `00359` anywhere". And
without `^`, a `00359` in the **middle** of a number would be replaced too:

```python run
phones = pd.Series(["0888 123 456", "088-812-3456", "+359 88 812 3456", "00359888123456", "0880035912"])
digits = phones.str.replace(r"[ -]", "", regex=True)
digits.str.replace(r"^(\+359|00359)", "0", regex=True)   # the last one: 00359 inside, not changed
```

On our file, the clean phones of the first rows:

```python run
people = pd.read_csv("data/individuals.csv", dtype={"egn": str, "phone": str})
digits = people["phone"].str.replace(r"[ -]", "", regex=True)
people["phone_clean"] = digits.str.replace(r"^(\+359|00359)", "0", regex=True)
people[["client_id", "phone", "phone_clean"]].head(6)
```

### 1.9. Mobile or landline: `np.select` {#mobile-or-landline-np-select}

A clean phone can be:

- **empty** - there is no phone;
- **mobile** - `0`, then `87`, `88`, `89` or `98`, then 7 digits: 10 digits;
- **landline** - `0`, a city code and the number: 9 digits;
- **invalid** - anything else, for example a letter instead of a digit
  (`0872 17O 953`), or a mobile number with a digit missing.

This is SQL `CASE WHEN` with several `WHEN`s.
[`np.select(conditions, choices, default=...)`](https://numpy.org/doc/stable/reference/generated/numpy.select.html)
does it on a column (shown in [lecture 9, section 2.8](./09-numpy-pandas-intro.md#np-where-case-when-with-two-branches)
and [lecture 11, section 2.3](./11-select-and-calculate.md#bands-np-select); here we write it step by step). It takes:

- `conditions` - a list of masks, one for each `WHEN`;
- `choices` - a list of results, one for each mask, in the same order;
- `default` - the result where no mask is `True` (SQL `ELSE`).

For each row, the **first** mask that is `True` wins, as in SQL. Four phones:

```sql
CASE WHEN phone IS NULL                      THEN 'empty'
     WHEN REGEXP_LIKE(phone, '^0(87|88|89|98)\d{7}$') THEN 'mobile'
     WHEN REGEXP_LIKE(phone, '^0(87|88|89|98)')       THEN 'invalid'
     WHEN REGEXP_LIKE(phone, '^0\d{8}$')     THEN 'landline'
     ELSE 'invalid' END
```

The third `WHEN` is there because a mobile number with one digit missing,
`098116550`, also has 9 digits: without it, it would become a landline. The
order does the work: a full mobile number is caught by the second `WHEN` before
it gets to the third.

```python run
import numpy as np

phone = pd.Series(["0888123456", "098116550", "052634693", None, "087217O953"])
conditions = [
    phone.isna(),                                              # 1. no phone
    phone.str.fullmatch(r"0(87|88|89|98)\d{7}", na=False),     # 2. a full mobile number
    phone.str.match(r"0(87|88|89|98)", na=False),              # 3. a mobile code, but not full
    phone.str.fullmatch(r"0\d{8}", na=False),                  # 4. 9 digits
]
choices = ["empty", "mobile", "invalid", "landline"]
pd.DataFrame({"phone": phone, "type": np.select(conditions, choices, default="invalid")})
```

[`str.match`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.match.html)
checks only the **start** of the value (`re.match`); `str.fullmatch` checks the
whole value. Now on our file:

```python run
import numpy as np

people = pd.read_csv("data/individuals.csv", dtype={"egn": str, "phone": str})
digits = people["phone"].str.replace(r"[ -]", "", regex=True)
phone = digits.str.replace(r"^(\+359|00359)", "0", regex=True)
people["phone_type"] = np.select(
    [phone.isna(),
     phone.str.fullmatch(r"0(87|88|89|98)\d{7}", na=False),
     phone.str.match(r"0(87|88|89|98)", na=False),
     phone.str.fullmatch(r"0\d{8}", na=False)],
    ["empty", "mobile", "invalid", "landline"],
    default="invalid",
)
people["phone_type"].value_counts()
```

::: details Check yourself: what if the `isna()` condition is not first?
Move `phone.isna()` to the end of the list (and `"empty"` to the end of the
choices). Does anything change?

Answer: no. With `na=False`, an empty phone gives `False` in the other three
masks, so it still gets to the `isna()` mask. In pandas 2.2, without `na=False`,
the masks would have empty values in them and `np.select` would stop with an
error. Putting `isna()` first is the safe habit.
:::

## Practice 1: case 1, EGN and phones {#practice-1}

Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)).
The cases are **Jupyter notebooks** in `12-cleaning-columns/practice/`. Choose
the kernel: **Select Kernel** (top right) > **Python Environments** > the `.venv` of
the repository, and run the **Setup** cell first.

**Case 1** - `case1-egn-and-phones.ipynb`, **40 min**: the list for a phone
campaign. Read the file and drop the exact copies; clean the EGN; check it with
your own `egn_ok` and `apply`; the sex from the EGN; the phones in one format and
their type; the masked EGN; the reconciliation and the campaign list (7 steps).

Then we discuss the errors and the different solutions (about 8 min).

## 2. Demo 2: dates and missing values {#demo-2}

**Part 2 of the session.** A short demo (about 25 min), then you solve
[case 2](#practice-2) alone.

### 2.1. Text to a date: `to_datetime` with a `format` {#text-to-a-date-to-datetime-with-a-format}

::: tip Already done in session 10
`parse_dates` in `read_csv`, and `.dt.year`, `.dt.month` on a date column:
[lecture 10, section 3.3](./10-reading-and-exploring-data.md#distinct-values-missing-values-duplicates).
:::

In a CSV file a date is only text. [`pd.to_datetime`](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html)
turns a text column into a date column, so that you can calculate with it. The
argument `format` tells it how the text is written, with **format codes**: a
`%` and one letter for each part of the date. Everything else in the format (a
point, a dash, a space) must be in the text exactly as written.

| Code | Means | Example |
|---|---|---|
| `%d` | the day, 2 digits | `07` |
| `%m` | the month, 2 digits | `11` |
| `%Y` | the year, 4 digits | `2024` |
| `%H` | the hour, 00 - 23 | `16` |
| `%M` | the minutes | `22` |
| `%b` | the month as a short English name | `Nov` |

So `07.11.2024` is `"%d.%m.%Y"`, `2024-11-07` is `"%Y-%m-%d"`, and
`07.11.2024 16:22` is `"%d.%m.%Y %H:%M"`. It is the same idea as a SAS informat
(`DDMMYY10.`, `YYMMDD10.`) and the Oracle format of `TO_DATE(x, 'DD.MM.YYYY')`.
Mind the capitals: `%M` is the minutes, `%m` the month; `%Y` is `2024`, `%y`
would be `24`.

Two dates, as a small example:

```python run
texts = pd.Series(["07.11.2024", "24.02.1981"])
pd.to_datetime(texts, format="%d.%m.%Y")
```

On our file, the birth date that the client wrote on the form is always
`dd.mm.yyyy`. As a date, it has a `min` and a `max`:

```python run
people = pd.read_csv("data/individuals.csv")
declared = pd.to_datetime(people["birth_date_declared"], format="%d.%m.%Y")
print("the earliest:", declared.min())
print("the latest:", declared.max())
print()
print("the first 3:")
print(declared.head(3))
```

### 2.2. The trap: a column with several formats {#a-column-with-several-formats}

The application dates come from several systems, so they are written in five
formats: `2024-11-07`, `07.11.2024`, `07/11/2024`, `07.11.2024 16:22` and
`20241107`. What does `to_datetime` do without a `format`? It guesses the format
from the **first** value, and stops with an error at the first value that does
not fit:

```python run
people = pd.read_csv("data/individuals.csv")
pd.to_datetime(people["application_date"])
```

The error message suggests `format="mixed"`: then pandas guesses the format of
**each** value on its own, and `dayfirst=True` says that `07.11.2024` is the 7th
of November. It does not stop - but look at the first value:

```python run
texts = pd.Series(["2024-11-07", "07.11.2024"])
pd.to_datetime(texts, format="mixed", dayfirst=True)
```

`2024-11-07` came out as **11 July**: `dayfirst=True` was used on it too. In our
file, 24 of the 104 application dates come out wrong this way, and no error
tells you. Guessing is not safe: know your formats, and give each one.

### 2.3. Several formats: one by one, joined with `fillna` {#several-formats-one-by-one}

The safe way: read the column once for each format. With `errors="coerce"`, a
value that does not fit the format does not stop the reading: it becomes
`NaT` ("not a time", the `NaN` of dates). Then
[`fillna`](https://pandas.pydata.org/docs/reference/api/pandas.Series.fillna.html)
joins the results: `first.fillna(second)` keeps `first`, and takes the value of
`second` only where `first` is `NaT`. This is SQL `COALESCE(first, second)`.

Three dates in two formats, step by step:

```python run
texts = pd.Series(["2024-11-07", "07.11.2024", "2025-01-31"])
iso = pd.to_datetime(texts, format="%Y-%m-%d", errors="coerce")
dotted = pd.to_datetime(texts, format="%d.%m.%Y", errors="coerce")
print("read as yyyy-mm-dd:")
print(iso)
print()
print("read as dd.mm.yyyy:")
print(dotted)
print()
print("together, SQL COALESCE(iso, dotted):")
print(iso.fillna(dotted))
```

On our file, with a loop over the five formats. The check at the end: no `NaT`
is left, so every value fitted one of the formats:

```python run
FORMATS = ["%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%d.%m.%Y %H:%M", "%Y%m%d"]

people = pd.read_csv("data/individuals.csv")
text = people["application_date"]
dates = pd.to_datetime(text, format=FORMATS[0], errors="coerce")
for fmt in FORMATS[1:]:
    dates = dates.fillna(pd.to_datetime(text, format=fmt, errors="coerce"))
print("not read (NaT):", dates.isna().sum())
print("the earliest:", dates.min())
print("the latest:", dates.max())
```

If the check is not 0, `text[dates.isna()]` shows the values of a format you did
not expect.

### 2.4. `errors="coerce"` and missing values {#errors-coerce-and-missing-values}

::: tip Already done in session 10
`pd.to_numeric(errors="coerce")`, `isna`, and the texts that are not numbers:
[lecture 10, section 4.3](./10-reading-and-exploring-data.md#text-to-numbers-to-numeric).
:::

`errors="coerce"` works the same for dates and for numbers: what cannot be read
becomes missing (`NaT` for a date, `NaN` for a number). Then you **count** the
missing values with `isna().sum()`, and look at them:

```python run
dates = pd.to_datetime(pd.Series(["07.11.2024", "31.02.2024", "", "n/a"]), format="%d.%m.%Y", errors="coerce")
amounts = pd.to_numeric(pd.Series(["120.50", "12O.50", "", "n/a"]), errors="coerce")
print("dates:")
print(dates)
print()
print("amounts:")
print(amounts)
print()
print("missing dates:", dates.isna().sum())
print("missing amounts:", amounts.isna().sum())
```

`31.02.2024` has the right format, but there is no 31 February: it is `NaT` too.

Fill a missing value with `fillna` only where a default really makes sense. A
missing amount filled with `0` is a **decision**, not a fix: it changes the
average and the count of the clients with an amount.

### 2.5. Remove the time: `dt.normalize` {#remove-the-time-dt-normalize}

Some application dates have a time (`07.11.2024 16:22`). A report counts days,
and two dates of the same day with different times are not equal. [`dt.normalize()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.dt.normalize.html)
sets the time of each date to `00:00`. It is SAS `DATEPART`, and Oracle `TRUNC`:

```python run
moments = pd.to_datetime(pd.Series(["07.11.2024 16:22", "07.11.2024 09:05"]), format="%d.%m.%Y %H:%M")
print("with the time:")
print(moments)
print()
days = moments.dt.normalize()
print("the time removed:")
print(days)
print()
print("the same day now:", days.iloc[0] == days.iloc[1])
```

### 2.6. A date as text: `dt.strftime` {#a-date-as-text-dt-strftime}

For a report, a date is often written in the Bulgarian way, `dd.mm.yyyy`.
[`dt.strftime(format)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.dt.strftime.html)
("string from time") writes each date as text, with the same format codes as
`to_datetime`. It is SAS `PUT(d, DDMMYYP10.)` and Oracle `TO_CHAR(d, 'DD.MM.YYYY')`:

```python run
days = pd.to_datetime(pd.Series(["2024-11-07", "2025-01-31"]), format="%Y-%m-%d")
text = days.dt.strftime("%d.%m.%Y")
print("as text:")
print(text)
print()
print("the type before:", days.dtype)
print("the type after:", text.dtype)
```

**The trap:** the result is **text**. You cannot add days to it, compare it as a
date, or take its month with `.dt`: and `"07.11.2024" < "31.01.2024"` is `True`
for text. Format only at the end, in the copy of the column for the report.

### 2.7. The parts of a date: year and month {#the-parts-of-a-date}

`dt.year`, `dt.month` and `dt.day` give the parts of each date (lecture 10). The
applications by year, after the time is removed:

```python run
FORMATS = ["%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%d.%m.%Y %H:%M", "%Y%m%d"]

people = pd.read_csv("data/individuals.csv")
dates = pd.to_datetime(people["application_date"], format=FORMATS[0], errors="coerce")
for fmt in FORMATS[1:]:
    dates = dates.fillna(pd.to_datetime(people["application_date"], format=fmt, errors="coerce"))
people["application_day"] = dates.dt.normalize()
people["application_day"].dt.year.value_counts().sort_index()
```

### 2.8. Plus or minus a period: `Timedelta` and `DateOffset` {#plus-or-minus-a-period}

To add a period to a date column, add an object that describes the period:

- [`pd.Timedelta(days=30)`](https://pandas.pydata.org/docs/reference/api/pandas.Timedelta.html) - an exact number of days (or hours);
- [`pd.DateOffset(months=1)`](https://pandas.pydata.org/docs/reference/api/pandas.DateOffset.html) - a number of months (or years), as in a calendar.

One month is not 30 days. `DateOffset(months=1)` keeps the day of the month, and
when the next month is shorter it gives its **last** day: 31.01.2025 + 1 month =
28.02.2025. It is SAS `INTNX('month', d, 1, 'same')` and Oracle `ADD_MONTHS(d, 1)`.
`-` subtracts in the same way.

```python run
days = pd.to_datetime(pd.Series(["2025-01-15", "2025-01-31"]), format="%Y-%m-%d")
pd.DataFrame({
    "day": days,
    "plus_30_days": days + pd.Timedelta(days=30),
    "plus_1_month": days + pd.DateOffset(months=1),
})
```

### 2.9. The month end: `MonthEnd(0)` {#the-month-end-monthend-0}

Reports work with month ends. [`pd.offsets.MonthEnd(n)`](https://pandas.pydata.org/docs/reference/api/pandas.tseries.offsets.MonthEnd.html)
moves a date to a month end: `d + pd.offsets.MonthEnd(0)` is the end of the
month of `d`. It is SAS `INTNX('month', d, 0, 'end')` and Oracle `LAST_DAY(d)`.

**The trap: `MonthEnd(1)`.** It moves to the **next** month end that is after
the date. For 15.01 that is 31.01 too - so it looks right - but a date that is
already a month end (31.01) jumps to 28.02. Five of our application dates are
month ends.

```python run
days = pd.to_datetime(pd.Series(["2025-01-15", "2025-01-31"]), format="%Y-%m-%d")
pd.DataFrame({
    "day": days,
    "MonthEnd(0)": days + pd.offsets.MonthEnd(0),     # the end of the same month
    "MonthEnd(1)": days + pd.offsets.MonthEnd(1),     # 31.01 jumps to 28.02
})
```

### 2.10. The difference of two dates in days {#the-difference-of-two-dates}

The difference of two dates is a period (a `Timedelta`);
[`dt.days`](https://pandas.pydata.org/docs/reference/api/pandas.Series.dt.days.html)
gives it as a whole number of days. It is SAS `INTCK('day', d1, d2)` (or just
`d2 - d1`), and Oracle `d2 - d1`. How many days ago was each application, on the
report date 30.09.2026?

The report date is **one** date, not a column. [`pd.Timestamp("2026-09-30")`](https://pandas.pydata.org/docs/reference/api/pandas.Timestamp.html)
makes one date, as `pd.to_datetime` makes a column of dates (SAS `'30SEP2026'd`,
Oracle `DATE '2026-09-30'`). A date minus a column of dates gives a column:

```python run
REF_DATE = pd.Timestamp("2026-09-30")          # one date, the report date
applied = pd.to_datetime(pd.Series(["2026-09-01", "2025-09-30"]), format="%Y-%m-%d")
(REF_DATE - applied).dt.days
```

### 2.11. The birth date and the age from the EGN {#the-birth-date-and-the-age-from-the-egn}

The first 6 digits of an EGN are the birth date, `YYMMDD`. For a client born in
2000 or later, **40 is added to the month**: `0449072094` is 7 September 2004
(month 49 = 9 + 40). The steps, on two EGNs:

| Step | What | `8102242315` | `0449072094` |
|---|---|---|---|
| 1 | the parts as numbers: `str[0:2]`, `str[2:4]`, `str[4:6]` | 81, 02, 24 | 04, 49, 07 |
| 2 | month > 40: year 2000 + YY and month - 40; otherwise 1900 + YY | 1981, 2, 24 | 2004, 9, 7 |
| 3 | one date from the columns `year`, `month`, `day` | 1981-02-24 | 2004-09-07 |

`pd.to_datetime` of a DataFrame with the columns `year`, `month` and `day` (exactly
these English names) makes one date from each row (SAS `MDY(month, day, year)`):

```python run
import numpy as np

egns = pd.Series(["8102242315", "0449072094", "5705087306"])
yy = egns.str[0:2].astype(int)                         # step 1: the year, 2 digits
mm = egns.str[2:4].astype(int)                         #         the month (+ 40?)
dd = egns.str[4:6].astype(int)                         #         the day
parts = pd.DataFrame({
    "year": np.where(mm > 40, 2000 + yy, 1900 + yy),   # step 2: the century
    "month": np.where(mm > 40, mm - 40, mm),           #         the real month
    "day": dd,
})
print("steps 1 - 2, the parts:")
print(parts)
print()
print("step 3, one date per row:")
print(pd.to_datetime(parts))
```

**The age in full years** is the difference of the years, minus 1 if the
birthday of that year has not come yet. To compare two birthdays, write each one
as one number, `month * 100 + day`: 24 February is `224`, 30 September is `930`.

| Born | Years: 2026 - year | Birthday | Not yet on 30.09 (`930`)? | Age |
|---|---|---|---|---|
| 24.02.1981 | 45 | `224` | no | 45 |
| 07.11.2004 | 22 | `1107` | yes: - 1 | 21 |

**The trap: `days // 365`.** A year has 365 or 366 days, so the days divided by
365 give one year too many when the birthday is only a few days away. SAS
`INTCK('year', b, d, 'C')` and Oracle `TRUNC(MONTHS_BETWEEN(d, b) / 12)` count
full years correctly; in pandas we compare the birthdays:

```python run
REF_DATE = pd.Timestamp("2026-09-30")
birth = pd.to_datetime(pd.Series(["1981-02-24", "2004-11-07", "1985-10-02"]), format="%Y-%m-%d")
birthday = birth.dt.month * 100 + birth.dt.day                 # 224, 1107, 1002
not_yet = birthday > REF_DATE.month * 100 + REF_DATE.day       # after 930?
pd.DataFrame({
    "birth": birth,
    "age": REF_DATE.year - birth.dt.year - not_yet.astype(int),  # True counts as 1
    "days // 365": (REF_DATE - birth).dt.days // 365,            # the last one is wrong
})
```

`1985-10-02` is still 40 on 30.09.2026 (the 41st birthday is on 2 October), but
`days // 365` gives 41, because of the 10 leap days since 1985. Among the clients of
our file, `days // 365` gives three ages that are one year too high.

::: details Check yourself: the age on the day of the application
In case 2 you also need the age at the application: the reference date is then a
column, `application_day`, not one date. What changes in the code above?

Answer: `REF_DATE.year`, `REF_DATE.month` and `REF_DATE.day` become
`application_day.dt.year`, `.dt.month` and `.dt.day`. The rest stays the same,
because the operations work row by row.
:::

## Practice 2: case 2, application dates and ages {#practice-2}

**Case 2** - `case2-application-dates.ipynb` (in the same folder as case 1),
**40 min**: it starts from the result of case 1 (a file in
`12-cleaning-columns/practice/steps/`, so you can do it even if case 1 is not
finished). The application dates from five formats; the time removed and the
applications by year; the birth date from the EGN; the list for the back office,
where the declared birth date is different; the age today and at the
application; the first due date, the month end and the dates as text, with the
reconciliation (7 steps).

Then we discuss the errors and the different solutions (about 7 min).

## 3. Summary

| Topic | Remember |
|-------|----------|
| Codes | `dtype={"egn": str}`: an EGN or a phone is text; [`zfill(10)`](https://docs.python.org/3/library/stdtypes.html#str.zfill) puts back a lost leading zero |
| `.str` | a string method on every value: `str.strip()`, `str.len()`, `str[:6]`, `str.zfill(10)`; an empty value stays empty |
| Regex | [`str.replace(r"[ -]", "", regex=True)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.replace.html) - without `regex=True` the pattern is plain text; [`str.fullmatch(r"\d{10}", na=False)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.fullmatch.html); `^` = only at the start |
| Own function | [`col.apply(egn_ok)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.apply.html) - once per value; a Python loop, so only when nothing else does it |
| `np.select` | [`np.select(conditions, choices, default=...)`](https://numpy.org/doc/stable/reference/generated/numpy.select.html) = `CASE WHEN`: the first true wins; `isna()` first |
| Text to date | [`pd.to_datetime(col, format="%d.%m.%Y")`](https://pandas.pydata.org/docs/reference/api/pandas.to_datetime.html); several formats: one per format with `errors="coerce"`, joined with `fillna`; check `isna().sum() == 0` |
| Never guess | no `format`: an error; `format="mixed", dayfirst=True`: wrong dates without an error |
| Missing | `errors="coerce"` -> `NaT` / `NaN`; count with `isna().sum()`; fill only when a default makes sense |
| Dates | `dt.normalize()` removes the time; `dt.strftime("%d.%m.%Y")` gives text - only at the end; `dt.year`, `dt.month` |
| Periods | `+ pd.DateOffset(months=1)` (31.01 -> 28.02), `+ pd.Timedelta(days=30)`; `+ pd.offsets.MonthEnd(0)` - not `MonthEnd(1)`; `(d2 - d1).dt.days` |
| Age | the difference of the years, minus 1 if `month * 100 + day` of the birthday is still to come; never `days // 365` |

## Homework

1. `12-cleaning-columns/homework.ipynb` (in the homework repository): **the
   client register** - the dates of case 2 and the text cleaning of case 1,
   alone, on `data/client_register.csv`: the date of registration from five
   formats, checked against `clients.csv`; the years as a client; the e-mails in
   one form; the clients without a turnover, counted and not filled; and the
   cities written in one way (the `clean_town` of session 8, now in pandas).
   Every check must print `OK`.
2. The steps of the cases you did not finish in class.
