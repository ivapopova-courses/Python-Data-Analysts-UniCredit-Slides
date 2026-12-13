---
title: 7. Text processing
---

# 7. Text processing

<div class="lecture-meta">
  <span>Session 7</span><span>practice: <code>07-text-processing/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- change the case of text and remove extra spaces - the Python versions of the SAS
  functions `UPCASE`, `PROPCASE`, `STRIP` and `COMPBL`;
- find and test parts of a string, and check what kind of characters it has;
- split a line into fields and join fields into a line - `SCAN` and `CATX` in SAS;
- replace and remove parts of a text - `TRANWRD` and `COMPRESS` in SAS;
- clean real identifiers: client ids, company names, EIKs, IBANs, city names;
- count the values of a column with [`Counter`](https://docs.python.org/3/library/collections.html#collections.Counter) - the Python version of `GROUP BY` with
  `COUNT(*)` in SQL and of `PROC FREQ` in SAS;
- read a number and a date from text, with `float` and `datetime`.

From SAS to Python - the same cleaning step, two ways:

```sas
data clean;
    set register;
    client_id = upcase(compress(client_id, ' -'));
    name      = propcase(compbl(strip(name)));
    city      = propcase(strip(tranwrd(city, 'gr. ', '')));
run;
```

::: info Reading a CSV file: `csv.DictReader` {#reading-a-csv-file}
The examples of this lecture read the sample files with the module `csv` (it comes
with Python). [`csv.DictReader`](https://docs.python.org/3/library/csv.html#csv.DictReader) gives each row of the file as a **dictionary**: the
column name is the key, the value is **text** - a record as in
[session 6](./06-dictionaries.md#a-row-as-a-dictionary). The pattern is always the same:

```python
import csv

with open("data/clients.csv", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))      # a list of dicts, one per row
```

Use it as given.
:::

```python run
import csv

with open("data/client_register.csv", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

for row in rows[12:16]:
    client_id = row["client_id"].replace(" ", "").replace("-", "").upper()
    name = " ".join(row["name"].split()).title()
    city = row["city"].strip().removeprefix("gr. ").title()
    print(f"{row['client_id']!r:>10} -> {client_id:<6} | {name:<22} | {city}")
```

The file `client_register.csv` is new today: the 150 clients of the sample data,
with their text fields typed by many people over many years. It is made up, but the
problems in it are real ones.

This lecture uses the **methods of `str`**: they are enough for most cleaning.
[Lecture 8](./08-regular-expressions.md) adds **regular expressions**: patterns for
texts that have a shape, like an IBAN or a date.

## 1. Strings: a recap and the new data

You know from [session 1](./01-intro-syntax-types.md#str-text) and 3: a string is a **sequence** of characters; [`len(s)`](https://docs.python.org/3/builtins/functions.html#len),
`s[0]`, `s[-1]`, `s[2:5]` work like on a list; `s[2:5]` is `SUBSTR(s, 3, 3)` in SAS. And a
string **cannot change** (it is immutable): every method returns a **new** string.

```python run
client_id = " c0014 "

client_id.strip()               # a new string - but nobody keeps it
print(repr(client_id))          # unchanged!

client_id = client_id.strip()   # keep the result
print(repr(client_id))
```

The most common mistake beginners make: they call a method but do not save the
result with `=`, so the variable stays the same. To see the spaces, print with
[`repr()`](https://docs.python.org/3/builtins/functions.html#repr) (or `!r` in an f-string): it shows the quotes around the string.

### 1.1. The data of today {#the-data-of-today}

Today we clean real-looking text data. The file `client_register.csv` holds the 150
clients of the sample data, as many people typed them over many years. First, let us
look at what is in it: the code prints the number of rows, the column names and
three rows.

```python run
import csv

with open("data/client_register.csv", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

print(len(rows), "rows; columns:", list(rows[0]))
for row in rows[1:4]:
    print(row)
```

Every column has its own problems. The table lists them. The rest of the lecture
fixes them one by one.

| Column | What is wrong in it |
|---|---|
| `client_id` | lower case, spaces, `-`, missing zeros: `c0014`, `C 0009`, `C-0026`, `C17` |
| `name` | case, extra spaces, quotes, legal forms written as `E.A.D.` |
| `eik` | spaces inside, a `BG` prefix (the VAT number), 9 or 13 digits |
| `iban` | groups of 4 with spaces, lower case, empty |
| `email` | upper case, spaces, `" at "` instead of `@` |
| `city` | case, spaces, `gr. ` in front, Cyrillic |
| `registered` | five date formats |
| `turnover` | Bulgarian and English number formats, `EUR` in front |

## 2. Case and spaces

### 2.1. Upper, lower, title {#upper-lower-title}

```python run
name = "blue Wines eood"

print(name.upper())          # UPCASE
print(name.lower())          # LOWCASE
print(name.title())          # PROPCASE: every word with a capital
print(name.capitalize())     # only the first letter of the string
```

| SAS | SQL | Python |
|---|---|---|
| `UPCASE(s)` | `UPPER(s)` | [`s.upper()`](https://docs.python.org/3/builtins/stdtypes.html#str.upper) |
| `LOWCASE(s)` | `LOWER(s)` | [`s.lower()`](https://docs.python.org/3/builtins/stdtypes.html#str.lower) |
| `PROPCASE(s)` | `INITCAP(s)` (Oracle, PostgreSQL) | [`s.title()`](https://docs.python.org/3/builtins/stdtypes.html#str.title) |

**Compare without the case.** To compare two texts without the case, make **both** sides lower case (or both upper
case):

```python run
city = "SOFIA"
print(city == "Sofia")
print(city.lower() == "sofia")
```

::: warning `title()` is not clever
[`title()`](https://docs.python.org/3/builtins/stdtypes.html#str.title) gives a capital after **every** character that is not a letter, and it
does not know legal forms or abbreviations:

```python run
print("blue wines eood".title())      # 'Blue Wines Eood' - should be EOOD
print("2nd floor".title())            # '2Nd Floor'
```

Fix the known words after [`title()`](https://docs.python.org/3/builtins/stdtypes.html#str.title) (section 5).
:::

### 2.2. Remove spaces: `strip` {#remove-spaces-strip}

[`strip()`](https://docs.python.org/3/builtins/stdtypes.html#str.strip) removes spaces (and tabs and new lines) at **both ends**; [`lstrip()`](https://docs.python.org/3/builtins/stdtypes.html#str.lstrip) only
at the start, [`rstrip()`](https://docs.python.org/3/builtins/stdtypes.html#str.rstrip) only at the end:

```python run
city = "  ruse "

print(repr(city.strip()))       # STRIP in SAS, TRIM in SQL
print(repr(city.lstrip()))      # LEFT in SAS, LTRIM in SQL
print(repr(city.rstrip()))      # TRIM in SAS, RTRIM in SQL
```

**Strip given characters.** With an argument, [`strip`](https://docs.python.org/3/builtins/stdtypes.html#str.strip) removes **those characters** from the ends (any of them,
in any order) - not a word:

```python run
print("**12.50**".strip("*"))
print('"North Hotels"'.strip('"'))
print("0001200".lstrip("0"))
print("www.example.com".strip("w.com"))      # careful: characters, not a word!
```

### 2.3. Spaces inside: `COMPBL` in SAS {#spaces-inside-compbl}

In SAS, `COMPBL` ("compress blanks") replaces every group of spaces inside a text
with one space. [`strip`](https://docs.python.org/3/builtins/stdtypes.html#str.strip) does not touch the spaces **inside** a text.
The usual Python way to say "remove all extra spaces" is `" ".join(s.split())`:

```python run
name = "  Iron   Retail  ET "

print(repr(name.strip()))
print(repr(" ".join(name.split())))        # COMPBL(STRIP(name)) in SAS
```

[`split()`](https://docs.python.org/3/builtins/stdtypes.html#str.split) without an argument cuts the text into words at every group
of spaces, and `" ".join(...)` puts the words back with one space between them.
Section 4 explains [`split`](https://docs.python.org/3/builtins/stdtypes.html#str.split) and [`join`](https://docs.python.org/3/builtins/stdtypes.html#str.join) in detail.

::: tip Try it
Clean `"  GREEN   build  ltd "` into `"Green Build Ltd"`. You need [`split`](https://docs.python.org/3/builtins/stdtypes.html#str.split), [`join`](https://docs.python.org/3/builtins/stdtypes.html#str.join)
and [`title`](https://docs.python.org/3/builtins/stdtypes.html#str.title).
:::

::: details Answer
```python run
name = "  GREEN   build  ltd "
print(" ".join(name.split()).title())
```

[`split()`](https://docs.python.org/3/builtins/stdtypes.html#str.split) removes all the spaces (at the ends and the extra ones inside), `" ".join`
puts one space between the words, and [`title()`](https://docs.python.org/3/builtins/stdtypes.html#str.title) gives each word a capital.
:::

## 3. Find and test

### 3.1. Is it in there? {#is-it-in-there}

```python run
comment = "Payment of 1 250,00 EUR received on 15.09.2026."

print("EUR" in comment)                        # INDEX(comment, 'EUR') > 0 in SAS
print(comment.startswith("Payment"))           # LIKE 'Payment%' in SQL
print(comment.endswith("."))                   # LIKE '%.' in SQL
print("eur" in comment)                        # case matters
print("eur" in comment.lower())
```

**Several prefixes at once.** [`startswith`](https://docs.python.org/3/builtins/stdtypes.html#str.startswith) and [`endswith`](https://docs.python.org/3/builtins/stdtypes.html#str.endswith) also take a **tuple** of options - "starts with one of
these":

```python run
loan_ids = ["L000001", "C0002", "L000003", "X1"]
print([x for x in loan_ids if x.startswith(("L", "C"))])

files = ["loans.csv", "clients.CSV", "report.xlsx"]
print([f for f in files if f.lower().endswith((".csv", ".xlsx"))])
```

### 3.2. Where is it? `find` and `count` {#where-is-it-find-and-count}

[`find`](https://docs.python.org/3/builtins/stdtypes.html#str.find) gives the position of the first match, or **-1** if there is none. [`count`](https://docs.python.org/3/builtins/stdtypes.html#str.count)
says how many times a text occurs:

```python run
comment = "Payment of 1 250,00 EUR received on 15.09.2026."

print(comment.find("EUR"))           # the position (from 0)
print(comment.find("USD"))           # -1: not found
print(comment.count("0"))            # how many times
```

The SAS functions `INDEX` and `FIND` count from **1** and give **0** when nothing is
found. Python counts from 0 and gives -1.   
A classic bug: `if s.find("x"):` is true for -1, and false when `"x"` is at position 0. 
Use `in` for "is it there?".

### 3.3. What kind of characters? {#what-kind-of-characters}

| Method | `True` when all characters are | SAS |
|---|---|---|
| [`s.isdigit()`](https://docs.python.org/3/builtins/stdtypes.html#str.isdigit) | digits | `NOTDIGIT(s) = 0` |
| [`s.isalpha()`](https://docs.python.org/3/builtins/stdtypes.html#str.isalpha) | letters | `NOTALPHA(s) = 0` |
| [`s.isalnum()`](https://docs.python.org/3/builtins/stdtypes.html#str.isalnum) | letters or digits | `NOTALNUM(s) = 0` |

These methods return `True` if **all** characters are of one kind (and the string is
not empty):

```python run
for s in ["123", "abc", "123a", ""]:
    print(f"'{s}': digit={s.isdigit()}, alpha={s.isalpha()}, alnum={s.isalnum()}")
```

**Check a loan id.** Check an id by its parts - "an L and six digits":

```python run
def is_loan_id(s):
    return len(s) == 7 and s[0] == "L" and s[1:].isdigit()

print([is_loan_id(x) for x in ["L000001", "L00001", "l000001", "L00000A", "L999999"]])
```

::: warning `isdigit` is not "is a number"
`"12.50".isdigit()` and `"-5".isdigit()` are `False`: a point and a minus are not
digits. Use [`isdigit`](https://docs.python.org/3/builtins/stdtypes.html#str.isdigit) for ids and codes. For numbers, convert with [`float()`](https://docs.python.org/3/builtins/functions.html#float)
(section 6).
:::

::: tip Try it
Write `is_client_id(s)`: `"C"` and four digits. Test it on `"C0001"`, `"c0001"`,
`"C001"`, `"C00010"`. Then change it to accept a lower-case `c` too.
:::

::: details Answer
```python run
def is_client_id(s):
    return len(s) == 5 and s[0] == "C" and s[1:].isdigit()

print([is_client_id(x) for x in ["C0001", "c0001", "C001", "C00010"]])

def is_client_id(s):
    return len(s) == 5 and s[0] in ("C", "c") and s[1:].isdigit()

print([is_client_id(x) for x in ["C0001", "c0001", "C001", "C00010"]])
```

Check the length first: for an empty string, `s[0]` is an `IndexError`, but
`len(s) == 5` is `False`, and `and` stops there.
:::

## 4. Split, join and replace

### 4.1. `split`: a line into fields {#split-a-line-into-fields}

```python run
line = "L000002,C0132,investment,EUR,2019-04-16"
fields = line.split(",")
print(fields)
print(fields[2])                  # SCAN(line, 3, ',') in SAS
```

- [`split()`](https://docs.python.org/3/builtins/stdtypes.html#str.split) without an argument: every group of spaces, tabs and new lines cuts, and
  there are no empty fields. This is right for words.
- [`split(",")`](https://docs.python.org/3/builtins/stdtypes.html#str.split) with a separator: **every** comma cuts, so two commas give an
  **empty** field. This is right for CSV, where an empty field means a missing
  value.

```python run
print("a,,b".split(","))           # ['a', '', 'b'] - the missing value is kept
print("a  b".split(" "))           # ['a', '', 'b'] - often not what you want
print("a  b".split())              # ['a', 'b']
print("  Iron   Retail ".split())
```

### 4.2. `join`: fields into a line {#join-fields-into-a-line}

[`separator.join(list_of_strings)`](https://docs.python.org/3/builtins/stdtypes.html#str.join) - the separator comes **first**, the list goes in
the brackets:

```python run
fields = ["L000002", "C0132", "investment"]

print(",".join(fields))           # a CSV line
print(" | ".join(fields))
print("".join(["B", "G", "8", "0"]))
```

This is `CATX(',', a, b, c)` in SAS, and `CONCAT_WS(',', ...)` or `STRING_AGG` in SQL.

::: warning `join` takes only strings
A number in the list is a `TypeError`. Convert the values first:

```python run
row = ["L000002", 651927.30, 2]
print(",".join(str(x) for x in row))
print(",".join(row))              # TypeError: sequence item 1: expected str instance, float found
```
:::

::: info Do not use `split(",")` to read a CSV file
A field can contain a comma, inside quotes: `C0026,"Silver Textiles, Plovdiv",AD`.
[`split`](https://docs.python.org/3/builtins/stdtypes.html#str.split) does not know quotes; the `csv` module does. That is why the examples read
files with [`csv.DictReader`](https://docs.python.org/3/library/csv.html#csv.DictReader) (see the box at the start of this lecture).
:::

### 4.3. `replace` {#replace}

[`replace(old, new)`](https://docs.python.org/3/builtins/stdtypes.html#str.replace) replaces **every** occurrence. A third argument limits the
number:

```python run
iban = "BG80 TEST 9661 1020 3456 78"

print(iban.replace(" ", ""))             # remove all spaces: COMPRESS(iban) in SAS
print("a-b-c".replace("-", "/", 1))      # only the first one
```

**Replace in steps.** Several [`replace`](https://docs.python.org/3/builtins/stdtypes.html#str.replace) calls in a row run from left to right - each one works on the
result of the one before:

```python run
amount = "1.234.567,89"
print(amount.replace(".", ""))                        # step 1: no thousands points
print(amount.replace(".", "").replace(",", "."))      # step 2: a decimal point
```

### 4.4. `removeprefix` and `removesuffix` {#removeprefix-and-removesuffix}

They remove a text at the start or at the end - only if it is there:

```python run
print("gr. Varna".removeprefix("gr. "))
print("Varna".removeprefix("gr. "))
print("BG165960351".removeprefix("BG"))
print("loans_2026-09.csv".removesuffix(".csv"))
```

**A trap: [`strip`](https://docs.python.org/3/builtins/stdtypes.html#str.strip) is not [`removeprefix`](https://docs.python.org/3/builtins/stdtypes.html#str.removeprefix).** This is not the same as [`strip("gr. ")`](https://docs.python.org/3/builtins/stdtypes.html#str.strip). [`strip`](https://docs.python.org/3/builtins/stdtypes.html#str.strip) removes the **characters** g, r, `.`
and space from both ends, as long as it finds them:

```python run
print("gr. ruse".strip("gr. "))         # 'use'  - the r of ruse is gone too
print("gr. ruse".removeprefix("gr. "))  # 'ruse'
```

### 4.5. `zfill`: zeros in front {#zfill-zeros-in-front}

[`zfill`](https://docs.python.org/3/builtins/stdtypes.html#str.zfill) adds zeros on the left until the text has the given length - the SAS format
`Z`:

```python run
print("17".zfill(4))                  # PUT(17, Z4.) in SAS
print("C" + "17".zfill(4))
print("C17".zfill(5))                 # '00C17' - zfill does not know that C is a prefix
print("C" + "C17"[1:].zfill(4))       # 'C0017' - pad the digits, then add the C
```

::: info The same in pandas
In pandas, every string method works on a whole column with [`.str`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.html):
[`loans["product"].str.upper()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.upper.html), [`names.str.split()`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.split.html), [`ids.str.startswith("L")`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.startswith.html)
(lecture 12):

```python run
import pandas as pd

reg = pd.read_csv("data/client_register.csv")
print(reg["city"].str.strip().str.title().value_counts().head(4))
```
:::

::: tip Try it
`settings = "lgd=0.45;currency=EUR;report_date=2026-09-30"`. Turn it into a
dictionary `{"lgd": "0.45", ...}`: [`split(";")`](https://docs.python.org/3/builtins/stdtypes.html#str.split) gives the three parts, and
[`split("=")`](https://docs.python.org/3/builtins/stdtypes.html#str.split) cuts each part into a key and a value. Then join the dictionary
back into the same string.
:::

::: details Answer
```python run
settings = "lgd=0.45;currency=EUR;report_date=2026-09-30"

params = {}
for part in settings.split(";"):
    key, value = part.split("=")
    params[key] = value
print(params)

back = ";".join(f"{key}={value}" for key, value in params.items())
print(back)
print(back == settings)
```

The values stay text: `params["lgd"]` is `"0.45"`. Convert with [`float()`](https://docs.python.org/3/builtins/functions.html#float) when you
need a number.
:::

## 5. Cleaning identifiers and names

Now the real file. One **function per column**: it takes the raw text and returns
the clean value - or `None` when the value cannot be fixed. Small functions are easy
to test, and the same function cleans the next file too.

### 5.1. Client ids {#client-ids}

`c0014`, `C 0009`, `C-0026`, `C17`, `" C0011"` -> `C0014`, `C0009`, `C0026`, `C0017`,
`C0011`:

```python run
def clean_client_id(raw):
    """'c-0026 ' -> 'C0026'; None if it is not a C and a number."""
    s = raw.strip().upper().replace(" ", "").replace("-", "")
    if not s.startswith("C") or not s[1:].isdigit():
        return None
    return "C" + s[1:].zfill(4)

for raw in ["c0014", "C 0009", "C-0026", "C17", " C0011", "X0001", "C"]:
    print(f"{raw!r:>10} -> {clean_client_id(raw)}")
```

::: tip Try it
Clean the whole file: read the `client_id` column of `client_register.csv` (as in
the box [Reading a CSV file](#reading-a-csv-file) at the start of this lecture) and clean every id with
`clean_client_id`. How many ids change? How many are `None`? Are the clean ids
unique?
:::

::: details Answer
```python run
import csv

def clean_client_id(raw):
    s = raw.strip().upper().replace(" ", "").replace("-", "")
    if not s.startswith("C") or not s[1:].isdigit():
        return None
    return "C" + s[1:].zfill(4)

with open("data/client_register.csv", encoding="utf-8") as file:
    raw_ids = [row["client_id"] for row in csv.DictReader(file)]

clean_ids = [clean_client_id(x) for x in raw_ids]
print("changed:", sum(1 for raw, clean in zip(raw_ids, clean_ids) if raw != clean))
print("invalid:", clean_ids.count(None))
print("unique: ", len(set(clean_ids)) == len(clean_ids))
```

55 ids change, none is `None`, and the 150 clean ids are unique. Always check the
last one: cleaning can turn two different spellings into the same id.
:::

### 5.2. Clean company and person names {#clean-company-and-person-names}

Spaces, case, quotes, and the legal form at the end:

```python run
LEGAL_FORMS = {"OOD", "EOOD", "AD", "EAD", "ET"}

def clean_name(raw):
    """One space between words, quotes removed, Title Case, legal forms in capitals."""
    words = raw.replace('"', "").split()
    result = []
    for word in words:
        bare = word.replace(".", "").upper()
        if bare in LEGAL_FORMS:
            result.append(bare)
        else:
            result.append(word.title())
    return " ".join(result)

for raw in ["  BLACK SEA DESIGN ET", 'rila print ead', '"Silver Textiles" AD',
            "Green Build E.A.D.", "  Iron  Retail ET ", "NIKOLAY KOLEV"]:
    print(f"{raw!r:<26} -> {clean_name(raw)}")
```

::: tip Try it
Change `clean_name` above so that it also removes a comma before the legal form
(`"Rila Print, EAD"` -> `"Rila Print EAD"`). Then run it on the `name` column of
`client_register.csv` and count how many names were changed.
:::

::: details Answer
```python run
import csv

LEGAL_FORMS = {"OOD", "EOOD", "AD", "EAD", "ET"}

def clean_name(raw):
    words = raw.replace('"', "").split()
    result = []
    for word in words:
        bare = word.replace(".", "").upper()
        if bare in LEGAL_FORMS:
            if result:                                   # a word before the legal form
                result[-1] = result[-1].rstrip(",")      # remove its comma
            result.append(bare)
        else:
            result.append(word.title())
    return " ".join(result)

print(clean_name("Rila Print, EAD"))
print(clean_name("Silver Textiles, Plovdiv AD"))      # this comma stays

with open("data/client_register.csv", encoding="utf-8") as file:
    names = [row["name"] for row in csv.DictReader(file)]

print(sum(1 for name in names if clean_name(name) != name), "of", len(names), "names changed")
```

The comma is removed only from the word **right before** a legal form. A simple
`raw.replace(",", "")` would also remove the comma in `"Silver Textiles, Plovdiv"`.
:::

### 5.3. EIK and IBAN {#eik-and-iban}

The EIK (the company id of the Bulgarian register) has 9 digits, or 13 for a branch.
With `BG` in front it is a VAT number. Keep the digits only, then check the length:

```python run
def clean_eik(raw):
    """'BG 131 234 567' -> '131234567'; None if not 9 or 13 digits."""
    s = raw.strip().upper().removeprefix("BG").replace(" ", "")
    if s.isdigit() and len(s) in (9, 13):
        return s
    return None

for raw in ["175591301", "144 229 539", "BG165960351", "1965730713386", "12345678", ""]:
    print(f"{raw!r:>18} -> {clean_eik(raw)}")
```

**Clean an IBAN.** People write an IBAN in groups of 4; systems want it without spaces. A Bulgarian
IBAN has 22 characters and starts with `BG`:

```python run
def clean_iban(raw):
    """'bg80 test 9661 ...' -> 'BG80TEST9661...'; None if empty or not 22 characters."""
    s = raw.replace(" ", "").upper()
    if len(s) == 22 and s.startswith("BG") and s.isalnum():
        return s
    return None

print(clean_iban("bg05 test 7701 8249 4644 61"))
print(clean_iban(""))
```

Both checks are only the **shape**. A real EIK and a real IBAN also have **check
digits**, computed from the other digits, that catch most typing errors. A shape check
cannot find such an error.

### 5.4. Counting with `Counter` {#counting-with-counter}

Is the cleaning done? Count the values: how many different spellings, how many rows
each. In SQL this is `SELECT city, COUNT(*) ... GROUP BY city`; in SAS it is
`PROC FREQ`. The result is a table **value -> count** - in Python, a dictionary.

**Counting by hand.** By hand first, on a small list, so you can follow each step:

```python run
regions = ["Ruse", "Varna", "Ruse"]
counts = {}
for region in regions:
    counts[region] = counts.get(region, 0) + 1
    print(region, counts)
```

For a new region, [`get(region, 0)`](https://docs.python.org/3/builtins/stdtypes.html#dict.get) gives `0`. For a known region, it gives the count
so far. Add one and store the new count under the same key.

::: info Animation
**Grouping by hand:** [2. Count with `get`](../animations/groupingByHand.html#2){target="_blank"}
:::

**With [`Counter`](https://docs.python.org/3/library/collections.html#collections.Counter).** Counting is so common that the module `collections` (it comes with Python) has a
dictionary made for it: **[`Counter`](https://docs.python.org/3/library/collections.html#collections.Counter)**. Give it the values, and it counts them:

```python run
from collections import Counter

regions = ["Ruse", "Varna", "Sofia", "Ruse", "Burgas", "Varna", "Ruse", "Plovdiv"]
counts = Counter(regions)

print(counts)
print(counts.most_common(3))                  # PROC FREQ ORDER=FREQ, the top 3
print(counts["Sofia"], counts["Vidin"])       # a missing key counts 0 - no KeyError
print(len(counts), "different regions")
```

A [`Counter`](https://docs.python.org/3/library/collections.html#collections.Counter) is a dictionary: [`items()`](https://docs.python.org/3/builtins/stdtypes.html#dict.items), [`sorted(...)`](https://docs.python.org/3/builtins/functions.html#sorted) and [`dict(counts)`](https://docs.python.org/3/builtins/stdtypes.html#dict) work as in
[session 6](./06-dictionaries.md#_3-iterating-over-a-dictionary). Two differences: a
missing key gives `0` instead of a `KeyError`, and [`most_common(n)`](https://docs.python.org/3/library/collections.html#collections.Counter.most_common) gives the `n`
largest counts, largest first.

**Loans per product.** On the portfolio - the loans per product, from a generator expression
([session 5](./05-lists-advanced.md#_3-generator-expressions-no-list-in-memory)), without a list in memory:

```python run
import csv
from collections import Counter

with open("data/loans.csv", encoding="utf-8") as file:
    products = Counter(row["product"] for row in csv.DictReader(file))

print(products.most_common())
print(sum(products.values()), "loans")
```

**Count in a loop.** You can also start with an empty [`Counter()`](https://docs.python.org/3/library/collections.html#collections.Counter) and add one value at a time - useful in
a loop that does more than counting. `+= 1` works for a new key too, because the
missing key starts at `0`. Two counters are equal (`==`) when they have the same
values with the same counts:

```python run
from collections import Counter

late = Counter()
for product, days in [("mortgage", 0), ("consumer", 45), ("consumer", 12), ("overdraft", 95)]:
    if days > 30:
        late[product] += 1
print(late)
print(late == Counter(["consumer", "overdraft"]))
```

**Clean before you count.** The trap: `"Sofia"`, `"sofia"` and `"Sofia "` are three different keys. A `GROUP BY` in
SQL has the same problem. Clean the key **before** you count:

```python run
from collections import Counter

cities = ["Sofia", "sofia", "Sofia ", "Varna", "VARNA"]
print(Counter(cities))
print(Counter(c.strip().title() for c in cities))
```

::: details Advanced: the same in pandas
`value_counts` counts the values of a column (lecture 9):

```python run
import pandas as pd

loans = pd.read_csv("data/loans.csv")
print(loans["product"].value_counts())
```
:::

::: tip Try it
Count the loans per `stage` in `loans.csv` with a [`Counter`](https://docs.python.org/3/library/collections.html#collections.Counter). Which stage is the
largest?
:::

::: details Answer
```python run
import csv
from collections import Counter

with open("data/loans.csv", encoding="utf-8") as file:
    stages = Counter(row["stage"] for row in csv.DictReader(file))

print(stages)
print(stages.most_common(1))
```

Stage 1 is the largest: 323 of the 400 loans. The keys are the text `"1"`, `"2"`,
`"3"`, not numbers: a CSV file gives every value as text.
:::

### 5.5. Cities: a mapping of variants {#cities-a-mapping-of-variants}

Some variants differ only by case and spaces; some have a prefix; some are in
Cyrillic. Clean what string methods can clean. Then a **dictionary**
([session 6](./06-dictionaries.md#_5-lookup-tables-and-nomenclatures)) maps the Cyrillic names:

```python run
import csv
from collections import Counter

CYRILLIC = {"София": "Sofia", "Пловдив": "Plovdiv", "Варна": "Varna", "Бургас": "Burgas",
            "Русе": "Ruse", "Стара Загора": "Stara Zagora", "Плевен": "Pleven"}

def clean_city(raw):
    s = " ".join(raw.split()).removeprefix("gr. ")
    s = CYRILLIC.get(s, s)
    return s.title()

with open("data/client_register.csv", encoding="utf-8") as file:
    cities = [row["city"] for row in csv.DictReader(file)]

print(len(Counter(cities)), "different spellings before")
clean = Counter(clean_city(c) for c in cities)
print(len(clean), "after:", dict(clean))
```

**Check against `clients.csv`.** Compare with `clients.csv`, where the region is clean: the counts must be the same.

```python run
import csv
from collections import Counter

CYRILLIC = {"София": "Sofia", "Пловдив": "Plovdiv", "Варна": "Varna", "Бургас": "Burgas",
            "Русе": "Ruse", "Стара Загора": "Stara Zagora", "Плевен": "Pleven"}

def clean_city(raw):
    s = " ".join(raw.split()).removeprefix("gr. ")
    return CYRILLIC.get(s, s).title()

with open("data/client_register.csv", encoding="utf-8") as file:
    from_register = Counter(clean_city(row["city"]) for row in csv.DictReader(file))
with open("data/clients.csv", encoding="utf-8") as file:
    from_clients = Counter(row["region"] for row in csv.DictReader(file))

print(from_register == from_clients)
```

A check like this - "the cleaned data agrees with a trusted source" - is worth more
than any amount of looking at the data.

## 6. Numbers and dates from text

### 6.1. Numbers {#numbers}

[`float()`](https://docs.python.org/3/builtins/functions.html#float) understands only one format: a point for the decimals, and no separators
between the thousands. Text from Excel, from reports and from people has other
formats:

```python run
print(float("1234567.89"))
print(float(" 1234567.89 "))     # spaces at the ends are fine
print(float("1 234 567,89"))     # ValueError: could not convert string to float
```

**A known format.** When you know the format of the source, bring the text to the Python format with
[`replace`](https://docs.python.org/3/builtins/stdtypes.html#str.replace), then convert. The Bulgarian format has spaces between the thousands and a
decimal comma:

```python run
def parse_bg_amount(raw):
    """'1 234 567,89' -> 1234567.89"""
    return float(raw.replace(" ", "").replace(",", "."))

print(parse_bg_amount("1 234 567,89"))
print(parse_bg_amount("644,25"))
```

::: warning Know the format of the source
`"1,234"` - is it one thousand two hundred thirty-four (the English format), or one
point two three four (the Bulgarian format)? The text does not say. **Ask** which
format a source uses and write one function for it. Do not guess value by value.
(A column with several formats, like `turnover` in the register: see
[Numbers in any format](#numbers-in-any-format) in the Self-study part.)
:::

### 6.2. `date`: a day {#date-a-day}

The module `datetime` has the types for dates and times. [`date`](https://docs.python.org/3/library/datetime.html#datetime.date) is a day: a year, a
month and a day.

```python run
from datetime import date

report_date = date(2026, 9, 30)
print(report_date, report_date.year, report_date.month, report_date.day)
print(report_date.weekday())                   # 0 = Monday ... 6 = Sunday
print(date.today())                            # TODAY() in SAS
```

**Compare dates.** Dates compare like numbers: the earlier date is the smaller one. So a
due date before the report date means "overdue":

```python run
from datetime import date

report_date = date(2026, 9, 30)
print(date(2026, 9, 15) < report_date, date(2026, 10, 5) < report_date)
print(max(date(2019, 4, 16), date(2026, 1, 2), date(2014, 6, 8)))     # the latest
```

### 6.3. From text to a date {#from-text-to-a-date}

The ISO format `YYYY-MM-DD` is the format of the sample data, of databases and of
JSON. It has its own method, [`date.fromisoformat`](https://docs.python.org/3/library/datetime.html#datetime.date.fromisoformat):

```python run
from datetime import date

start = date.fromisoformat("2019-04-16")
print(start, type(start))
print(start.isoformat())               # and back to text
```

For any other format, describe it with **format codes**.
[`datetime.strptime(text, format)`](https://docs.python.org/3/library/datetime.html#datetime.datetime.strptime) reads a date from text, and [`strftime(format)`](https://docs.python.org/3/library/datetime.html#datetime.date.strftime)
writes a date as text:

| Code | Means | Example |
|---|---|---|
| `%Y` | year, 4 digits | `2026` |
| `%m` | month, 2 digits | `09` |
| `%d` | day, 2 digits | `30` |

```python run
from datetime import datetime

d = datetime.strptime("30.09.2026", "%d.%m.%Y").date()     # INPUT(x, DDMMYY10.) in SAS
print(d)
print(datetime.strptime("30/09/2026", "%d/%m/%Y").date())
print(datetime.strptime("20260930", "%Y%m%d").date())      # INPUT(x, YYMMDD8.) in SAS

print(d.strftime("%d.%m.%Y"))                               # PUT(d, DDMMYYP10.) in SAS
print(f"{d:%d.%m.%Y}")                                      # the codes work in f-strings too
```

[`strptime`](https://docs.python.org/3/library/datetime.html#datetime.datetime.strptime) gives a `datetime` (a day **and** a time); [`.date()`](https://docs.python.org/3/library/datetime.html#datetime.datetime.date) keeps only the day.

**A wrong date.** A text that does not fit the format is a `ValueError`. An impossible date is one
too:

```python run
from datetime import datetime

print(datetime.strptime("31.09.2026", "%d.%m.%Y"))     # ValueError: there is no 31 September
```

(How to catch such an error and go on with the next row: lecture 14.)

::: warning `08/06/2014` - June or August?
In Bulgaria and most of Europe it is the 8th of June; in the USA it is the 6th of
August. Python does not guess: you choose `%d/%m` or `%m/%d`. As with numbers:
know the source.
:::

::: tip Try it
Read `"08/06/2014"` once with `"%d/%m/%Y"` and once with `"%m/%d/%Y"`, and print
both dates. Predict them first. Then try `"13/06/2014"` with `"%m/%d/%Y"`.
:::

::: details Answer
```python run
from datetime import datetime

print(datetime.strptime("08/06/2014", "%d/%m/%Y").date())     # 2014-06-08: 8 June
print(datetime.strptime("08/06/2014", "%m/%d/%Y").date())     # 2014-08-06: 6 August
print(datetime.strptime("13/06/2014", "%m/%d/%Y"))            # ValueError: there is no month 13
```

The same text gives two different dates. Only a day above 12 shows which format a
file uses - and only for that one row.
:::

## 7. Summary

| Topic | Remember |
|-------|----------|
| Immutable | every method returns a new string: `s = s.strip()` |
| Case | [`upper`](https://docs.python.org/3/builtins/stdtypes.html#str.upper), [`lower`](https://docs.python.org/3/builtins/stdtypes.html#str.lower), [`title`](https://docs.python.org/3/builtins/stdtypes.html#str.title) (fix legal forms after it); compare with [`.lower()`](https://docs.python.org/3/builtins/stdtypes.html#str.lower) on both sides |
| Spaces | [`strip`](https://docs.python.org/3/builtins/stdtypes.html#str.strip) / [`lstrip`](https://docs.python.org/3/builtins/stdtypes.html#str.lstrip) / [`rstrip`](https://docs.python.org/3/builtins/stdtypes.html#str.rstrip) at the ends; `" ".join(s.split())` = `COMPBL` |
| Find and test | `in`; [`startswith((...))`](https://docs.python.org/3/builtins/stdtypes.html#str.startswith); [`find`](https://docs.python.org/3/builtins/stdtypes.html#str.find) gives -1; [`count`](https://docs.python.org/3/builtins/stdtypes.html#str.count); [`isdigit`](https://docs.python.org/3/builtins/stdtypes.html#str.isdigit), [`isalpha`](https://docs.python.org/3/builtins/stdtypes.html#str.isalpha), [`isalnum`](https://docs.python.org/3/builtins/stdtypes.html#str.isalnum) |
| Split and join | [`split(",")`](https://docs.python.org/3/builtins/stdtypes.html#str.split) keeps empty fields; [`split()`](https://docs.python.org/3/builtins/stdtypes.html#str.split) cuts at any spaces; `", ".join(strings)` |
| Replace | [`replace(old, new)`](https://docs.python.org/3/builtins/stdtypes.html#str.replace); [`removeprefix`](https://docs.python.org/3/builtins/stdtypes.html#str.removeprefix) / [`removesuffix`](https://docs.python.org/3/builtins/stdtypes.html#str.removesuffix); [`zfill`](https://docs.python.org/3/builtins/stdtypes.html#str.zfill) |
| Cleaning | one function per column, `None` for what cannot be fixed; check against a trusted source |
| Counting | [`Counter(values)`](https://docs.python.org/3/library/collections.html#collections.Counter) = `GROUP BY` + `COUNT(*)`, `PROC FREQ`; [`most_common(n)`](https://docs.python.org/3/library/collections.html#collections.Counter.most_common); a missing key counts 0; clean the key first |
| Numbers | know the format of the source; [`replace`](https://docs.python.org/3/builtins/stdtypes.html#str.replace), then `float` |
| Dates | [`date.fromisoformat`](https://docs.python.org/3/library/datetime.html#datetime.date.fromisoformat); [`datetime.strptime(s, "%d.%m.%Y").date()`](https://docs.python.org/3/library/datetime.html#datetime.datetime.strptime); [`strftime`](https://docs.python.org/3/library/datetime.html#datetime.date.strftime) |

## Practice

Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)) and run the tasks from the
terminal, in the repository root:

```bash
python 07-text-processing/practice/task1-case-and-spaces.py
```

| Task | File | What you do |
|------|------|-------------|
| 1 | `task1-case-and-spaces.py` | Normalise names, cities and codes: case, spaces, prefixes |
| 2 | `task2-predict-strings.py` | Predict: [`split`](https://docs.python.org/3/builtins/stdtypes.html#str.split), [`strip`](https://docs.python.org/3/builtins/stdtypes.html#str.strip), [`find`](https://docs.python.org/3/builtins/stdtypes.html#str.find), [`join`](https://docs.python.org/3/builtins/stdtypes.html#str.join), [`replace`](https://docs.python.org/3/builtins/stdtypes.html#str.replace), slices |
| 3 | `task3-split-join.py` | Settings `key=value;...` into a dict and back; `SCAN`; a CSV line |
| 4 | `task4-identifiers.py` | Clean client ids, EIKs, IBANs and e-mails |
| 5 | `task5-dates.py` | Dates from text and back; whole years |

## Homework

1. `07-text-processing/homework.py` (in the homework repository): **clean the client
   register** - a function for each column of `client_register.csv`, then the whole
   file as a list of clean records, with a summary: how many values were fixed and
   how many could not be fixed, per column. The last part takes the payments out of
   the comments with a regular expression
   ([lecture 8](./08-regular-expressions.md)). Every check must print `OK`.
2. The practice tasks you did not finish in class.

## Self-study

This part is not covered in class. It is for reading at home. The topics continue
the string methods and the dates. Nothing here is needed for the practice tasks
1 - 5 or for the homework.

### `translate`: change or delete characters

[`str.maketrans`](https://docs.python.org/3/builtins/stdtypes.html#str.maketrans) builds a table of character changes, [`translate`](https://docs.python.org/3/builtins/stdtypes.html#str.translate) applies it - in one
pass. The SAS `TRANSLATE` and `COMPRESS(s, chars)`:

```python run
swap = str.maketrans({",": ".", ".": ","})
print("1,234.56".translate(swap))                    # swap , and . at once

drop = str.maketrans("", "", " -.")                  # the third argument: delete these
print("C-00 26".translate(drop))
print("131 234-567.".translate(drop))
```

**A trap: two [`replace`](https://docs.python.org/3/builtins/stdtypes.html#str.replace) calls.** Why not two [`replace`](https://docs.python.org/3/builtins/stdtypes.html#str.replace) calls? Because the second call also changes the result of the
first one:

```python run
s = "1,234.56"
print(s.replace(",", ".").replace(".", ","))     # '1,234,56' - wrong
print(s.replace(",", "X").replace(".", ",").replace("X", " "))   # a temporary marker
```

**Back to the Bulgarian format.** And back: a number in the Bulgarian format for a report. The format spec gives the
English format; then swap the characters with [`translate`](https://docs.python.org/3/builtins/stdtypes.html#str.translate):

```python run
def format_bg(value, decimals=2):
    """1234567.891 -> '1 234 567,89'"""
    return f"{value:,.{decimals}f}".translate(str.maketrans({",": " ", ".": ","}))

print(format_bg(1234567.891))
print(format_bg(644.25))
print(format_bg(-5000, 0))
```

**Exercise**

1. `"BG80 test 9661-1020 3456 78"`: make it upper case, without spaces and dashes -
   in one line with [`translate`](https://docs.python.org/3/builtins/stdtypes.html#str.translate) and [`upper`](https://docs.python.org/3/builtins/stdtypes.html#str.upper).

::: details Answer
```python
drop = str.maketrans("", "", " -")
print("BG80 test 9661-1020 3456 78".translate(drop).upper())    # BG80TEST96611020345678
```
:::

### Numbers in any format

The `turnover` column of the register has several formats:

| Text | Style | Value |
|---|---|---|
| `1 234 567,89` | Bulgarian: space, comma | 1234567.89 |
| `1.234.567,89` | German / Bulgarian Excel: point, comma | 1234567.89 |
| `1,234,567.89` | English: comma, point | 1234567.89 |
| `1234567.89` | plain | 1234567.89 |
| `EUR 7 729 271` | a currency, no decimals | 7729271.0 |

**The rule in code.** The rule: the **last** of `,` and `.` is the decimal separator - if it has one to two
digits after it; everything else is a thousands separator.

```python run
def parse_amount(raw):
    """A number in any of the usual formats -> float; None if empty."""
    s = raw.strip().removeprefix("EUR").replace(" ", "")
    if not s:
        return None
    last = max(s.rfind(","), s.rfind("."))
    if last >= 0 and len(s) - last - 1 in (1, 2):           # a decimal separator
        whole, decimals = s[:last], s[last + 1:]
    else:
        whole, decimals = s, "0"
    whole = whole.replace(",", "").replace(".", "")
    return float(whole + "." + decimals)

for raw in ["1 234 567,89", "1.234.567,89", "1,234,567.89", "1234567.89", "EUR 7 729 271", ""]:
    print(f"{raw!r:>18} -> {parse_amount(raw)}")
```

::: warning A number without decimals is ambiguous
`"1,234"` - is it one thousand two hundred thirty-four (English), or one point two
three four (Bulgarian)? The rule above says 1234, because three digits after the
separator are thousands. In your own data, **ask** which format a source uses, and
write it down - do not guess per value.
:::

The SAS informats do the same with a fixed rule per column: `COMMA12.` for
`1,234,567.89` and `COMMAX12.` for `1.234.567,89`.

**The total turnover.** On the file - the total turnover of the companies:

```python run
import csv

def parse_amount(raw):
    s = raw.strip().removeprefix("EUR").replace(" ", "")
    if not s:
        return None
    last = max(s.rfind(","), s.rfind("."))
    if last >= 0 and len(s) - last - 1 in (1, 2):
        whole, decimals = s[:last], s[last + 1:]
    else:
        whole, decimals = s, "0"
    return float(whole.replace(",", "").replace(".", "") + "." + decimals)

with open("data/client_register.csv", encoding="utf-8") as file:
    turnovers = [parse_amount(row["turnover"]) for row in csv.DictReader(file)]

known = [t for t in turnovers if t is not None]
print(len(known), "companies, total turnover", f"{sum(known):,.2f}")
print("largest:", f"{max(known):,.2f}")
```

**Exercise**

1. What does `parse_amount("12,5")` give? And `parse_amount("1,234")`? Predict, then
   run. Which of the two answers would be wrong for a source in the English format?

::: details Answer
`parse_amount("12,5")` gives `12.5`: one digit after the comma, so the comma is the
decimal separator. `parse_amount("1,234")` gives `1234.0`: three digits after the
comma, so the comma separates the thousands. For a source in the English format the
first answer is wrong: there `12,5` cannot be a number at all, and a rule that
accepts it hides a typing error.
:::

### Several date formats

The `registered` column of the register has five formats. Decide the format by the **shape** of the
text, then read it:

```python run
from datetime import date, datetime

def parse_date(raw):
    """A date in one of the formats of the register -> date; None if empty."""
    s = raw.strip()
    if not s:
        return None
    if len(s) == 10 and s[4] == "-":
        return date.fromisoformat(s)                          # 2014-06-08
    if len(s) == 10 and s[2] == ".":
        return datetime.strptime(s, "%d.%m.%Y").date()        # 08.06.2014
    if len(s) == 10 and s[2] == "/":
        return datetime.strptime(s, "%d/%m/%Y").date()        # 08/06/2014
    if len(s) == 8 and s.isdigit():
        return datetime.strptime(s, "%Y%m%d").date()          # 20140608
    return datetime.strptime(s, "%d %b %Y").date()            # 8 Jun 2014

for raw in ["2014-06-08", "08.06.2014", "08/06/2014", "20140608", "8 Jun 2014"]:
    print(f"{raw:>12} -> {parse_date(raw)}")
```

::: details Advanced: month names and the language
`%b` and `%B` follow the **locale**. By default Python uses English month names, but
if a program (or a library) switches the locale with [`locale.setlocale`](https://docs.python.org/3/library/locale.html#locale.setlocale), `%b` expects
the month names of that language, and [`strptime("8 Jun 2014", "%d %b %Y")`](https://docs.python.org/3/library/datetime.html#datetime.datetime.strptime) can fail.
For data, prefer numeric formats. If a source has English month names, a small
dictionary `{"Jan": 1, ...}` ([session 6](./06-dictionaries.md)) is the safe way.
:::

**On the file.** The registration dates of all clients - the oldest, the newest, and the clients per year:

```python run
import csv
from collections import Counter
from datetime import date, datetime

def parse_date(raw):
    s = raw.strip()
    if len(s) == 10 and s[4] == "-":
        return date.fromisoformat(s)
    if len(s) == 10 and s[2] == ".":
        return datetime.strptime(s, "%d.%m.%Y").date()
    if len(s) == 10 and s[2] == "/":
        return datetime.strptime(s, "%d/%m/%Y").date()
    if len(s) == 8 and s.isdigit():
        return datetime.strptime(s, "%Y%m%d").date()
    return datetime.strptime(s, "%d %b %Y").date()

with open("data/client_register.csv", encoding="utf-8") as file:
    since = [parse_date(row["registered"]) for row in csv.DictReader(file)]

print("oldest:", min(since), " newest:", max(since))
print(sorted(Counter(d.year for d in since).items()))     # PROC FREQ of the year
```

**Exercise**

1. Check the parsed dates against `clients.csv`, where `client_since` is a clean ISO
   date: are all 150 equal?

::: details Answer
```python
with open("data/clients.csv", encoding="utf-8") as file:
    trusted = [date.fromisoformat(row["client_since"]) for row in csv.DictReader(file)]
print(since == trusted)        # True (after the block above)
```
:::

## Read more

- Reference: [String methods](https://docs.python.org/3/builtins/stdtypes.html#string-methods),
  [`datetime`](https://docs.python.org/3/library/datetime.html) (the table of
  [format codes](https://docs.python.org/3/library/datetime.html#format-codes))
- Real Python: [Strings and character data](https://realpython.com/python-strings/),
  [Using Python datetime to work with dates and times](https://realpython.com/python-datetime/)

**Next session:** regular expressions - patterns for texts that have a shape, like
an IBAN or a date: find, check and extract them with the `re` module.
