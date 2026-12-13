---
title: 8. Regular expressions
---

# 8. Regular expressions

<div class="lecture-meta">
  <span>Session 8</span><span>practice: <code>08-regular-expressions/</code> in the homework repository</span>
  <span><a href="../sample-data">the sample data</a></span>
</div>

**Today you will learn to:**

- check that a value has the right shape: loan ids, EIKs, IBANs, e-mails, dates;
- take values out of free text: loan ids, dates, amounts;
- describe the **shape** of a text with a regular expression, and find, check and
  extract with the `re` module - the Python version of SAS `PRXMATCH` and of SQL
  `LIKE` and `REGEXP_LIKE`.

From SAS to Python - the comments that mention a loan id, two ways:

```sas
data with_loan_id;
    set comments;
    if prxmatch('/L\d{6}/', comment) > 0;
run;
```

```python run
import re

comments = [
    "Payment of 1 200,00 EUR received for L000123.",
    "Client called about the new branch.",
    "Restructured: L000045, new maturity 31.12.2027.",
]
for comment in comments:
    if re.search(r"L\d{6}", comment):
        print(comment)
```

[Lecture 7](./07-text-processing.md) cleaned text with the **methods of `str`**. They
are enough when you know the exact text. Today we add **regular expressions**:
patterns for texts that have a shape, like an IBAN or a date. The examples use the
files of lecture 7, `client_register.csv` and `loan_comments.csv`, read with
`csv.DictReader` ([the box at the start of lecture 7](./07-text-processing.md#reading-a-csv-file)).

## 1. Regular expressions: a pattern for many strings

### 1.1. What a regular expression is {#what-a-regular-expression-is}

A **regular expression** (*regex* for short) is a **pattern** for strings. You
test a string against the pattern: the string matches it, or it does not.

Think of it as a super-powered **Find** (`Ctrl+F`, or `Cmd+F` on a Mac). The normal
Find looks for one exact text, like `cat`. A regex can describe a shape, like "any
word of three letters that starts with `c` and ends with `t`" - so it finds `cat`,
`cut` and `cot` with one search.

Where the idea comes from: in the early 1950s the mathematician Stephen Kleene
described *regular languages* - sets of strings written with a short notation.
The name "regular expression" comes from there. Today almost every programming
language has regular expressions, and so do text editors (VS Code), IDEs,
databases (`REGEXP_LIKE` in SQL, `PRXMATCH` in SAS) and command-line tools. The
basic patterns are the same everywhere, so what you learn here works there too,
with small differences.

The string methods of the sections above work like the normal Find: they look for
**one** exact text, `"EUR" in s`. A regex describes a **set** of texts by their
shape: "a date like DD.MM.YYYY" covers every date in that format.

| Want | String method | Regex pattern |
|---|---|---|
| contains `EUR` | `"EUR" in s` | `EUR` |
| an L and 6 digits | [`len(s) == 7 and s[0] == "L" and s[1:].isdigit()`](https://docs.python.org/3/builtins/functions.html#len) | `L\d{6}` |
| a date `DD.MM.YYYY` inside a text | - (a loop with [`find`](https://docs.python.org/3/builtins/stdtypes.html#str.find) and checks) | `\d{2}\.\d{2}\.\d{4}` |

For a simple test, use the string methods - they are clearer. For a shape, use a
regex. In SAS the same patterns work with `PRXMATCH`; in SQL, `LIKE` does a small
part of it and `REGEXP_LIKE` the rest.

**Try a pattern online: regex101.** [regex101.com](https://regex101.com) is a free
site for testing a pattern before you put it in your code:

1. On the left, under *Flavor*, choose **Python**.
2. Write the pattern in the *Regular expression* field at the top (without `r"..."`).
3. Paste some text in the *Test string* field below it. Every match is highlighted
   at once, and it changes while you type.
4. The *Explanation* panel on the right reads the pattern part by part, in words.
   The *Quick reference* panel lists all the symbols.

Use it for every pattern in this lecture. Paste only made-up text there, never
real data of the bank: the site is outside the bank.

### 1.2. Writing a regex in Python {#writing-a-regex-in-python}

The module [`re`](https://docs.python.org/3/library/re.html) comes with Python: `import re`, and no installation. A pattern
is a normal Python string. The function [`re.search(pattern, text)`](https://docs.python.org/3/library/re.html#re.search) looks for the
pattern in the text.

**Raw strings: `r"..."`.** Patterns use many backslashes: `\d`, `\.`, `\b`. But in
a normal string, Python itself reads some pairs with a backslash first: `\n` is a
new line, `\t` is a tab, `\b` is the "backspace" character. A **raw string**
`r"..."` keeps every backslash as it is and gives it to `re` unchanged:

```python run
print("C:\new_folder")       # \n became a new line!
print(r"C:\new_folder")      # raw string: the backslash stays

print(len("\b"), len(r"\b"))  # 1 character (backspace) and 2 characters (\ and b)
```

Rule: **always write a pattern as a raw string**, `r"..."`. Without the `r`, a
pattern with `\b` looks for a backspace and silently finds nothing. For `"\d"`,
Python 3.12 and newer print a `SyntaxWarning: invalid escape sequence` - the sign
that an `r` is missing.

### 1.3. `re.search` and the match object {#re-search-and-the-match-object}

[`re.search`](https://docs.python.org/3/library/re.html#re.search) looks for the **first** place where the pattern fits. It returns a
**match object** - or `None` if the pattern fits nowhere. A pattern of letters only
means exactly these letters, like the normal Find:

```python run
import re

m = re.search(r"cat", "concatenate")
print(m)
print(m.group())           # the text that fits the pattern
print(m.start(), m.end())  # where it is: from index 3 up to (not including) 6

print(re.search(r"dog", "concatenate"))     # None: not there
```

Now a shape: in a pattern, a point `.` means **any one character**. So `c.t` is
"`c`, any character, `t`"

```python run
import re

for word in ["cat", "cut", "cot", "ct", "coat", "scatter"]:
    m = re.search(r"c.t", word)
    print(f"{word:<8}", m.group() if m else None)
```

`ct` has no character between `c` and `t`; `coat` has two. `scatter` fits, because
`search` looks **anywhere** in the text: it finds `cat` inside the word.

**A match in an `if`.** In an `if`, a match object counts as true and `None` as
false. So `if re.search(...):` asks "is it there?" - like `if prxmatch(...) > 0` in
SAS. `\d` means one digit:

```python run
import re

for text in ["Room 12", "no digits", "L000001"]:
    if re.search(r"\d", text):
        print("has a digit:", text)
    else:
        print("no digit:   ", text)

print(re.search(r"\d", "Room 12").group())   # only the first place: "1"
```

**Check yourself.** What does `re.search(r"c.t", "act")` return?

::: details Answer
`None`. The pattern needs a `c` **first**, then any character, then `t`. In `act`
the `c` comes after the `a`, and after the `c` there is only the `t` - no character
between them.
:::

::: tip Try it
Given are comments of the credit officers:

```
"Payment received on 15.09.2026. From L000123",
"Annual review done; no findings.",
"Refinanced from loan L000391.",
"Client called, no answer.",
```

1. print only the comments which have a digit ('\d' to match a digit).
2. print all **loan ids**: a capital `L` and six digits (use 'L\d{6}')

:::

::: details Answer

```python run
import re

comments = [
    "Payment received on 15.09.2026. From L000123",
    "Annual review done; no findings.",
    "Refinanced from loan L000391.",
    "Client called, no answer.",
]

print("Comments with digits:")
for comment in comments:
    if re.search(r"\d", comment):
        print(comment)

print("All loan ids:")
for comment in comments:
    m = re.search(r"L\d{6}", comment)
    if m:
        print(m.group())
```

:::

## 2. The grammar of a pattern

This section is about the pattern only. Every example uses [`re.search`](https://docs.python.org/3/library/re.html#re.search) and tests
**one pattern on a few strings**: what fits, and what does not. Section 3 brings
the other functions of `re`.

### 2.1. One character {#one-character}

Letters and digits in a pattern mean themselves. Next patterns mean **one character**
of a kind:

| Pattern | One character that is |
|---|---|
| `.` | any character |
| `\.` | a point (the backslash removes the special meaning) |
| `\d` | a digit |
| `\s` | a space, a tab or a new line |
| `\w` | a letter, a digit or `_` |
| `\D`, `\S`, `\W` | **not** a digit, **not** a space, **not** a word character (a capital letter turns the meaning around) |
| `[abc]` | `a`, `b` or `c` |
| `[A-Z]` | a capital Latin letter |
| `[A-Z0-9]` | a capital Latin letter or a digit |
| `[^0-9]` | **not** a digit (`^` first inside the brackets) |

**`.` and `\.`** - any character, or only a point:

```python run
import re

for text in ["2.26", "2-26", "2x26", "2026"]:
    any_char = re.search(r"2.26", text)
    point = re.search(r"2\.26", text)
    print(f"{text:<6} 2.26: {bool(any_char)!s:<6} 2\\.26: {bool(point)}")
```

`2026` fits `2.26` too: the `.` is the `0`.

**Classes of characters** - `\d`, `[A-Z]`, `[^0-9]`:

```python run
import re

for text in ["100 EUR", "50 usd", "7 Eur"]:
    m = re.search(r"[A-Z][A-Z][A-Z]", text)        # three capital letters
    print(f"{text:<8}", m.group() if m else None)

for text in ["L000123", "000123"]:
    m = re.search(r"[^0-9]", text)                 # the first character that is not a digit
    print(f"{text:<8}", m.group() if m else None)
```

In next section we'll see how to write '[A-Z][A-Z][A-Z]' in a more elegant way.

### 2.2. Special characters {#special-characters}

The characters with a special meaning are `. ^ $ * + ? { } [ ] \ | ( )`. Put a `\` in
front when you mean the character itself: `\.`, `\(`, `\+`.

**Check yourself.** Does `r"\d\d\.\d\d"` fit `"rate 12.97 %"`? And `"rate 12,97 %"`?

::: details Answer
The first one, yes: `12.97`. The second one, no: the pattern needs a point, and
`12,97` has a comma.
:::

::: tip Try it
1. In the texts `"2+3"`, `"2-3"`, `"23"` and `"10+15"`, find a digit, a plus and a
   digit: use `r"\d\+\d"`. Print what `re.search` found in each text.
2. In the texts `"Amount (EUR): 1200"`, `"Amount EUR: 950"` and `"Rate (%): 3.5"`,
   print only the texts with `(EUR)` in brackets: use `r"\(EUR\)"`. Then remove the
   two backslashes and run it again: what changes?
:::

::: details Answer

```python run
import re

print("A digit, a plus, a digit:")
for text in ["2+3", "2-3", "23", "10+15"]:
    m = re.search(r"\d\+\d", text)
    print(f"{text:<6}", m.group() if m else None)

print("With (EUR):")
for text in ["Amount (EUR): 1200", "Amount EUR: 950", "Rate (%): 3.5"]:
    if re.search(r"\(EUR\)", text):
        print(text)
```

In `10+15` the match is `0+1`: `\d` is **one** digit. Without the backslashes,
`r"(EUR)"` finds `EUR` in the first two texts: the brackets are special again (a
group, later in this section) and they do not match the characters `(` and `)`.
:::

### 2.3. How many times {#how-many-times}

A **quantifier** after a character says how many times it repeats:

| Quantifier | Means |
|---|---|
| `+` | 1 or more |
| `*` | 0 or more |
| `?` | 0 or 1 (optional) |
| `{3}` | exactly 3 |
| `{2,4}` | 2 to 4 |
| `{2,}` | 2 or more |

```python run
import re

for text in ["Overdue 5 days", "Overdue 120 days", "Overdue days"]:
    m = re.search(r"\d+", text)                    # a whole number: all its digits
    print(f"{text:<18}", m.group() if m else None)

for text in ["BG80", "bg12", "BG7"]:
    m = re.search(r"BG\d{2}", text)                # BG and exactly 2 digits
    print(f"{text:<18}", m.group() if m else None)

for text in ["color", "colour", "colouur"]:
    m = re.search(r"colou?r", text)                # the u is optional
    print(f"{text:<18}", m.group() if m else None)
```

`\d+` takes **all** the digits of `120`, not only the first: a quantifier takes as
many characters as it can.

**The trap: `*` can match nothing.** `\d*` means "0 or more digits" - and zero
digits fit everywhere, also at the very start of the text:

```python run
import re

m = re.search(r"\d*", "Overdue 35 days")
print(repr(m.group()), m.start())      # '' at index 0: an empty match!

m = re.search(r"\d+", "Overdue 35 days")
print(repr(m.group()), m.start())      # '35' at index 8
```

To find a number, use `+`. Use `*` only for a part that may be missing, between
other parts: `\d+,\d*` ("digits, a comma, maybe more digits").

**Double spaces in names.** On the client register: find the names typed with two or
more spaces in a row - `\s{2,}`:

```python run
import csv
import re

with open("data/client_register.csv", encoding="utf-8") as file:
    names = [row["name"] for row in csv.DictReader(file)]

double = [name for name in names if re.search(r"\s{2,}", name)]
print(len(double), "names with extra spaces, e.g.", double[:3])
```

### 2.4. Where: `^`, `$`, `\b` {#where-\b}

These parts fit a **position**, not a character:

- `^` - the start of the text;
- `$` - the end of the text;
- `\b` - a word boundary: the place between a word character (`\w`) and a non-word
  character, like between `#` and `t` in `#t`. It also fits the start and the end of the text.

```python run
import re

for text in ["L000001", "XL000001", "L000001 "]:
    starts = re.search(r"^L", text)
    whole = re.search(r"^L\d{6}$", text)        # ^ and $ together: the whole text
    print(f"{text!r:<12} starts with L: {bool(starts)!s:<6} the whole text: {bool(whole)}")
```

`^...$` together means "the **whole** text, and nothing else" - the way to
validate a value (section 3 has a shorter way).

```python run
import re

for text in ["loan L000391;", "LL000391", "L0003915"]:
    inside = re.search(r"L\d{6}", text)          # also inside longer words
    word = re.search(r"\bL\d{6}\b", text)        # only a whole word
    print("Text:", text)
    if inside:
        print("  inside:    ", inside.group())
    if word:
        print("  whole word:", word.group())
```

`L0003915` has 7 digits: `L\d{6}` still finds the first 6, `\bL\d{6}\b` does not.

### 2.5. Groups: `( )` {#groups}

Round brackets make a **group**: a part of the pattern that you can take out of the
match. After a match, [`group(1)`](https://docs.python.org/3/library/re.html#re.Match.group), [`group(2)`](https://docs.python.org/3/library/re.html#re.Match.group), ... give the text of each group, and
[`groups()`](https://docs.python.org/3/library/re.html#re.Match.groups) gives all of them as a tuple:

```python run
import re

m = re.search(r"(\d{2})\.(\d{2})\.(\d{4})", "received on 15.09.2026.")
print(m.group())                 # the whole match
print(m.group(1), m.group(2), m.group(3))
print(m.groups())

day, month, year = m.groups()
print(f"{year}-{month}-{day}")
```

In SAS: `PRXPOSN(re, 1, text)` after `PRXMATCH`.

A quantifier after a group repeats the whole group: `(ab)+` fits `ab`, `abab`, ...

::: tip Try it
Write a pattern with three groups for `"Overdue 60 days. Reminder sent on
2026-04-24."` that gives the year, the month and the day of the date with
[`groups()`](https://docs.python.org/3/library/re.html#re.Match.groups).
:::

::: details Answer
```python run
import re

m = re.search(r"(\d{4})-(\d{2})-(\d{2})", "Overdue 60 days. Reminder sent on 2026-04-24.")
print(m.groups())

year, month, day = m.groups()
print(year, month, day)
```

The `60` does not fit: the pattern needs four digits and a `-` first.
:::

### 2.6. Alternatives: `|` {#alternatives}

`a|b` fits `a` or `b`. Put the options in brackets when they are only one part of
the pattern:

```python run
import re

for text in ["Payment 99,50 USD", "Fee 10,00 BGN", "Payment 1250,00 EUR"]:
    m = re.search(r"\d+,\d{2} (EUR|USD)", text)
    print(f"{text:<20}", m.group() if m else None)
```

Without the brackets, `\d+,\d{2} EUR|USD` means "`\d+,\d{2} EUR`, or `USD`" -
the `|` splits the **whole** pattern in two.

**Brackets without a group: `(?:...)`.** Brackets that only **keep parts together**
also count as a group. Write `(?:...)` when you do not need the part as a group:

```python run
import re

text = "rate 12.97 EUR"

m = re.search(r"\d+(\.\d+)? (EUR|USD)", text)
print(m.groups())                 # ('.97', 'EUR'): the currency is group 2

m = re.search(r"\d+(?:\.\d+)? (EUR|USD)", text)
print(m.groups())                 # ('EUR',): now the currency is group 1
```

`(?:\.\d+)?` reads: "a point and digits, 0 or 1 time" - an optional decimal part.

### 2.7. SQL `LIKE` and regex {#sql-like-and-regex}

| SQL `LIKE` | Regex | |
|---|---|---|
| `_` | `.` | any one character |
| `%` | `.*` | any text, also empty |
| `'L%'` | `^L` | starts with L |
| `'%EUR'` | `EUR$` | ends with EUR |
| `'%EUR%'` | `EUR` | contains EUR |
| `'L______'` | `^L.{6}$` | the whole text: L and 6 characters |

`LIKE` has no "a digit", no "1 or more" and no "this or that": for these, SQL needs
`REGEXP_LIKE`.

::: tip Try it
Write **one** pattern for a three-letter currency code in capitals as a whole
word. Test it with [`re.search`](https://docs.python.org/3/library/re.html#re.search) on `"100 EUR"`, `"20 GBP"`, `"50 usd"` and `"EURO area"`:
the first two must fit, the last two must not. What do you need so that `EURO` does
not fit?
:::

::: details Answer
```python run
import re

for text in ["100 EUR", "20 GBP", "50 usd", "EURO area"]:
    loose = re.search(r"[A-Z]{3}", text)
    word = re.search(r"\b[A-Z]{3}\b", text)
    print(f"{text:<10} {loose.group() if loose else None!s:<6} {word.group() if word else None}")
```

You need `\b` at both ends. Without them, the first three letters of `EURO` fit
too. `usd` does not fit, because `[A-Z]` is only the capital letters.
:::

## 3. The functions of `re`

You can write patterns now. This section shows what else Python can do with them:
check the whole text, find all the matches, and replace them.

### 3.1. `search`, `match`, `fullmatch`: where must the pattern fit? {#search-match-fullmatch-where-must-the-pattern-fit}

| Function | Where the pattern must fit | SAS / SQL |
|---|---|---|
| [`re.search(p, s)`](https://docs.python.org/3/library/re.html#re.search) | anywhere in the text | `PRXMATCH(p, s) > 0` in SAS, `LIKE '%...%'` in SQL |
| [`re.match(p, s)`](https://docs.python.org/3/library/re.html#re.match) | at the **start** of the text (as `^p`) | `LIKE '...%'` in SQL |
| [`re.fullmatch(p, s)`](https://docs.python.org/3/library/re.html#re.fullmatch) | the **whole** text (as `^p$`) | `LIKE '...'`, `REGEXP_LIKE(s, '^...$')` in SQL |

```python run
import re

LOAN = r"L\d{6}"

for s in ["L000001", "L000001 ", "xL000001", "L0000012"]:
    found = bool(re.search(LOAN, s))
    at_start = bool(re.match(LOAN, s))
    whole = bool(re.fullmatch(LOAN, s))
    print(f"{s!r:>12} search={found!s:<6} match={at_start!s:<6} fullmatch={whole}")
```

To **validate** a value, use [`fullmatch`](https://docs.python.org/3/library/re.html#re.fullmatch): it is the same as `^...$` with `search`
(section 2), but shorter and harder to forget. [`search`](https://docs.python.org/3/library/re.html#re.search) says yes when the pattern
is **somewhere** in the text, also with other characters around it.

### 3.2. `findall`: all matches {#findall-all-matches}

[`search`](https://docs.python.org/3/library/re.html#re.search) stops at the first match. [`findall`](https://docs.python.org/3/library/re.html#re.findall) returns a **list of strings** - all the
places where the pattern fits:

```python run
import re

comment = "Refinanced from loan L000391; L000048 and L000387 closed."
print(re.search(r"L\d{6}", comment).group())         # only the first
print(re.findall(r"L\d{6}", comment))                # all of them
print(re.findall(r"L\d{6}", "no loans here"))        # an empty list
print(len(re.findall(r"L\d{6}", comment)))           # how many: REGEXP_COUNT in SQL
```

The patterns of section 2, now with all the matches:

```python run
import re

print(re.findall(r"\d+", "Overdue 35 days, 120 days, 5 days"))
print(re.findall(r"\b[A-Z]{3}\b", "100 EUR, 50 usd, 20 GBP and EURO"))
print(re.findall(r"\d{2}\.\d{2}\.\d{4}", "From 01.03.2026 to 30.09.2026"))
```

**The trap: `findall` with groups.** With **one** group in the pattern, [`findall`](https://docs.python.org/3/library/re.html#re.findall)
returns only the text of the group. With **several** groups, it returns a list of
tuples:

```python run
import re

text = "Payment 1 250,00 EUR; payment 99,50 USD; fee 10,00 EUR"
print(re.findall(r"\d[\d ]*,\d{2} [A-Z]{3}", text))        # no group: the whole match
print(re.findall(r"(\d[\d ]*,\d{2}) [A-Z]{3}", text))      # one group: only the amount
print(re.findall(r"(\d[\d ]*,\d{2}) ([A-Z]{3})", text))    # two groups: tuples
```

So brackets for `|` change what [`findall`](https://docs.python.org/3/library/re.html#re.findall) returns. Use `(?:...)` (section 2) to get the
whole match back:

```python run
import re

text = "Payment 1250,00 EUR; payment 99,50 USD; fee 10,00 BGN"
print(re.findall(r"\d+,\d{2} (EUR|USD)", text))     # only the currencies
print(re.findall(r"\d+,\d{2} (?:EUR|USD)", text))   # the whole matches
```

**All the dates in the comments.** On the file: every date DD.MM.YYYY that the
comments mention, and the months they fall in:

```python run
import csv
import re
from collections import Counter

with open("data/loan_comments.csv", encoding="utf-8") as file:
    comments = list(csv.DictReader(file))

dates = []
for c in comments:
    dates += re.findall(r"\d{2}\.\d{2}\.\d{4}", c["comment"])

print(len(dates), "dates, e.g.", dates[:3])
print(Counter(d[3:] for d in dates).most_common(3))     # month.year
```

### 3.3. `sub`: replace {#sub-replace}

[`re.sub(pattern, replacement, text)`](https://docs.python.org/3/library/re.html#re.sub) replaces **every** match - `PRXCHANGE` in SAS,
`REGEXP_REPLACE` in SQL:

```python run
import re

print(re.sub(r"\s+", " ", "  Iron   Retail \t ET ").strip())   # COMPBL in SAS
print(re.sub(r"\D", "", "BG 131-234 567"))                     # keep the digits only
print(re.sub(r"\d", "*", "card 4532 7711"))                    # hide the digits
```

**Clean the names of the register.** The names with extra spaces of section 2,
cleaned in one line each:

```python run
import csv
import re

with open("data/client_register.csv", encoding="utf-8") as file:
    names = [row["name"] for row in csv.DictReader(file)]

clean = [re.sub(r"\s+", " ", name).strip() for name in names]
changed = [(old, new) for old, new in zip(names, clean) if old != new]
print(len(changed), "names changed")
for old, new in changed[:3]:
    print(f"{old!r:<32} -> {new!r}")
```

### 3.4. Ignore the case: `re.IGNORECASE` {#ignore-the-case-re-ignorecase}

A **flag** changes how a pattern works. The most useful one ignores the case:

```python run
import re

text = "100 EUR, 50 eur, 20 Eur"
print(re.findall(r"\d+ EUR", text))
print(re.findall(r"\d+ EUR", text, flags=re.IGNORECASE))     # the short name: re.I
```

::: tip Try it
Count the comments of `loan_comments.csv` that contain the word `review` in any
case, with [`re.search`](https://docs.python.org/3/library/re.html#re.search) and a flag. Then count them with a string method
(`"review" in text.lower()`). Is it the same number?
:::

::: details Answer
```python run
import csv
import re

with open("data/loan_comments.csv", encoding="utf-8") as file:
    texts = [row["comment"] for row in csv.DictReader(file)]

print(sum(1 for text in texts if re.search(r"review", text, flags=re.IGNORECASE)))
print(sum(1 for text in texts if "review" in text.lower()))
```

The same number: 56. For one fixed word, the string method is simpler. The regex
is worth it when the text has a shape (digits, a date, whole words with `\b`).
:::

## 4. Validate and extract

::: info Optional
We did not cover this section in class - read it at home. Practice tasks 8 and 9 use it.
:::

### 4.1. Validate: the patterns of our ids {#validate-the-patterns-of-our-ids}

Each pattern describes the **shape** of a valid value. With [`fullmatch`](https://docs.python.org/3/library/re.html#re.fullmatch), the whole
text must fit:

```python run
import re

PATTERNS = {
    "loan_id":   r"L\d{6}",
    "client_id": r"C\d{4}",
    "eik":       r"\d{9}|\d{13}",
    "iban_bg":   r"BG\d{2}[A-Z]{4}\d{6}[A-Z0-9]{8}",
    "date_bg":   r"\d{2}\.\d{2}\.\d{4}",
    "email":     r"[^@\s]+@[^@\s]+\.[A-Za-z]{2,}",
}

tests = {"loan_id": ["L000001", "L00001", "l000001"],
         "eik": ["175591301", "1965730713386", "12345678901"],
         "iban_bg": ["BG05TEST77018249464461", "BG05 TEST 7701", "DE89370400440532013000"],
         "date_bg": ["30.09.2026", "2026-09-30", "3.9.2026"],
         "email": ["yana.koleva@example.org", "office at example.net", "a@b"]}

for name, values in tests.items():
    for value in values:
        print(f"{name:<9}{value:<26}{bool(re.fullmatch(PATTERNS[name], value))}")
```

- The Bulgarian IBAN: `BG`, 2 check digits, 4 letters of the bank, 6 digits (the
  branch and the account type), 8 letters or digits of the account - 22 characters.
- The e-mail: some characters that are not `@` and not a space, an `@`, some more
  such characters, a point, 2 or more letters. This is a practical pattern, not the
  full official rule.

**All IBANs of the register.** A whole column - the IBANs of the register. Clean them as in [lecture 7, section 5](./07-text-processing.md#_5-cleaning-identifiers-and-names), then check
the shape:

```python run
import csv
import re

IBAN_BG = r"BG\d{2}[A-Z]{4}\d{6}[A-Z0-9]{8}"

with open("data/client_register.csv", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

ibans = [row["iban"].replace(" ", "").upper() for row in rows]
ok = sum(1 for x in ibans if re.fullmatch(IBAN_BG, x))
empty = ibans.count("")
print(f"{ok} valid shape, {empty} empty, {len(ibans) - ok - empty} wrong")
```

::: warning The shape is not the meaning
A regex checks the **form**. `31.09.2026` has the right shape, but there is no 31st
of September. So: first the shape with a regex, then the real check - for a date,
[`strptime`](https://docs.python.org/3/library/datetime.html#datetime.datetime.strptime) ([lecture 7, section 6](./07-text-processing.md#_6-numbers-and-dates-from-text)).
:::

### 4.2. Extract: values from free text {#extract-values-from-free-text}

The comments of the credit officers are free text. A payment comment looks like
`Payment of 2 069,77 EUR received on 26.04.2026.` One pattern with groups takes the
amount and the parts of the date:

```python run
import re

PAYMENT = r"Payment of ([\d ]+,\d{2}) EUR received on (\d{2})\.(\d{2})\.(\d{4})"

m = re.search(PAYMENT, "Payment of 2 069,77 EUR received on 26.04.2026.")
print(m.groups())

amount = float(m.group(1).replace(" ", "").replace(",", "."))
print(amount, m.group(3), m.group(4))
```

**The September payments.** On the file: the total of the payments received in September 2026.

```python run
import csv
import re

PAYMENT = r"Payment of ([\d ]+,\d{2}) EUR received on (\d{2})\.(\d{2})\.(\d{4})"

with open("data/loan_comments.csv", encoding="utf-8") as file:
    comments = list(csv.DictReader(file))

total = 0.0
count = 0
for c in comments:
    m = re.search(PAYMENT, c["comment"])
    if m and m.group(4) == "2026" and m.group(3) == "09":
        total += float(m.group(1).replace(" ", "").replace(",", "."))
        count += 1
print(count, "payments in September, total", f"{total:,.2f} EUR")
```

::: info The same in pandas and SQL
pandas: [`df["iban"].str.fullmatch(pattern)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.fullmatch.html) gives a column of `True` / `False`;
[`str.contains`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.contains.html), [`str.extract`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.extract.html) and [`str.replace(..., regex=True)`](https://pandas.pydata.org/docs/reference/api/pandas.Series.str.replace.html) use patterns too
(lecture 12). Most databases have regex functions: `REGEXP_LIKE` (Oracle, MySQL),
`~` (PostgreSQL); MS SQL Server only since version 2025.

```python run
import pandas as pd

reg = pd.read_csv("data/client_register.csv", dtype=str).fillna("")
iban = reg["iban"].str.replace(" ", "").str.upper()
print(iban.str.fullmatch(r"BG\d{2}[A-Z]{4}\d{6}[A-Z0-9]{8}").value_counts())
```
:::

::: warning A regex is code: test it
A pattern that looks right can fit too much or too little. Test it on good **and**
bad examples, as the checks of the tasks do. [regex101.com](https://regex101.com) shows what each part of a pattern fits.
:::

::: tip Try it
Read `loan_comments.csv` and find all loan ids that the comments **mention** in
their text (the column `comment`; `L` and 6 digits, whole words): collect them with
[`findall`](https://docs.python.org/3/library/re.html#re.findall) from every comment. How many different ids are there?
:::

::: details Answer
```python run
import csv
import re

with open("data/loan_comments.csv", encoding="utf-8") as file:
    comments = list(csv.DictReader(file))

mentioned = []
for c in comments:
    mentioned += re.findall(r"\bL\d{6}\b", c["comment"])

print(len(mentioned), "mentions,", len(set(mentioned)), "different ids")
print(sorted(set(mentioned))[:5])
```

29 mentions of 28 different ids: one id is mentioned twice. [`set`](https://docs.python.org/3/builtins/stdtypes.html#set) removes the
repeats, as `COUNT(DISTINCT ...)` in SQL.
:::

## 5. Summary

| Topic | Remember |
|-------|----------|
| Patterns | always `r"..."`; `.` any character, `\.` a point; `\d`, `\s`, `\w` (`\D`, `\S`, `\W`: not); `[A-Z]`, `[^0-9]`; test on regex101 |
| Quantifiers | `+` `*` `?` `{n}` `{n,m}`; `*` can match nothing - use `+` for a number |
| Positions | `^` start, `$` end, `\b` word boundary; `^...$` the whole text |
| Functions | [`search`](https://docs.python.org/3/library/re.html#re.search) (anywhere), [`match`](https://docs.python.org/3/library/re.html#re.match) (start), [`fullmatch`](https://docs.python.org/3/library/re.html#re.fullmatch) (the whole text - to validate), [`findall`](https://docs.python.org/3/library/re.html#re.findall), [`sub`](https://docs.python.org/3/library/re.html#re.sub); `re.I` |
| Groups | `( )` and [`group(1)`](https://docs.python.org/3/library/re.html#re.Match.group), [`groups()`](https://docs.python.org/3/library/re.html#re.Match.groups); [`findall`](https://docs.python.org/3/library/re.html#re.findall) with groups; `a\|b`; `(?:...)` is not a group |
| SAS / SQL | `PRXMATCH` = [`search`](https://docs.python.org/3/library/re.html#re.search); `PRXPOSN` = [`group`](https://docs.python.org/3/library/re.html#re.Match.group); `PRXCHANGE` = [`sub`](https://docs.python.org/3/library/re.html#re.sub); `LIKE` `_` / `%` = `.` / `.*` |

## Practice

Open your copy of the [Homework repository](https://github.com/ivapopova-courses/Python-Data-Analysts-UniCredit-Homework)
in VS Code (before the session: [get the new tasks](/how-to#get-the-new-tasks)) and run the tasks from the
terminal, in the repository root:

```bash
python 08-regular-expressions/practice/task6-first-patterns.py
```

| Task | File | What you do |
|------|------|-------------|
| 6 | `task6-first-patterns.py` | Write patterns: ids, codes, currencies, whole words |
| 7 | `task7-predict-regex.py` | Predict [`findall`](https://docs.python.org/3/library/re.html#re.findall), [`search`](https://docs.python.org/3/library/re.html#re.search), [`fullmatch`](https://docs.python.org/3/library/re.html#re.fullmatch), [`sub`](https://docs.python.org/3/library/re.html#re.sub) |
| 8 | `task8-validate.py` (Optional) | Validators with [`fullmatch`](https://docs.python.org/3/library/re.html#re.fullmatch): loan id, EIK, IBAN, e-mail, date |
| 9 | `task9-extract.py` (Optional) | Loan ids, dates, amounts and percents from comments |

Three more files are for the Self-study topics (task 10: of
[lecture 7](./07-text-processing.md#self-study)) - do them after you read the topic:

| Task | File | Self-study topic |
|------|------|------------------|
| 10 | `task10-amounts.py` | Numbers in any format ([lecture 7](./07-text-processing.md#numbers-in-any-format)); [`translate`](https://docs.python.org/3/builtins/stdtypes.html#str.translate) |
| 11 | `task11-groups.py` | Named groups |
| 12 | `task12-sub.py` | Greedy and lazy; back-references; a function as the replacement |

## Homework

1. The practice tasks you did not finish in class.
2. Optional: `08-regular-expressions/homework2-comments.py` - **read the comments**: find
   the type of every comment of `loan_comments.csv`, take out the amounts of the
   payments, the new maturities and the IBANs, and compare the IBANs with the
   register.

## Self-study

This part is not covered in class. It is for reading at home. The topics continue
the regular expressions. Nothing here is needed for the practice tasks 6 - 9 or for
the homework.

### Greedy and lazy quantifiers

`*` also matches **nothing** - zero digits are "0 or more". With [`findall`](https://docs.python.org/3/library/re.html#re.findall), that gives
empty strings between the matches:

```python run
import re

print(re.findall(r"\d*", "a12b3"))       # ['', '12', '', '3', ''] - the empty matches too
print(re.findall(r"\d+", "a12b3"))       # ['12', '3'] - what was meant
```

When you want "at least one", write `+`, not `*`.

**Greedy.** Quantifiers are **greedy**: they take as much text as they can, and give back only
what is needed for the rest of the pattern to match:

```python run
import re

text = 'name="North Hotels" form="ET"'
print(re.findall(r'".*"', text))       # from the first " to the LAST "
```

**Lazy.** A `?` after the quantifier makes it **lazy**: as little as possible.

```python run
import re

text = 'name="North Hotels" form="ET"'
print(re.findall(r'".*?"', text))      # each quoted part
print(re.findall(r'"[^"]*"', text))    # the same, often clearer: anything but a quote
```

::: warning `.*` takes too much
`.*` is the most common cause of a wrong match: it runs to the end of the line, then
steps back. When the text between two markers cannot contain the marker, write a
class with `^`: `"[^"]*"`, `\([^)]*\)`.
:::

**Exercise**

1. In `"(valuation report from 12.06.2026) (checked 2026-06-15)"`, find the text
   inside each pair of brackets. First try `\(.*\)`, then make it lazy.

::: details Answer
```python
import re

text = "(valuation report from 12.06.2026) (checked 2026-06-15)"
print(re.findall(r"\(.*\)", text))       # one match: from the first ( to the last )
print(re.findall(r"\(.*?\)", text))      # two matches
print(re.findall(r"\(([^)]*)\)", text))  # two matches, without the brackets
```
:::

### More functions of `re`

**[`finditer`](https://docs.python.org/3/library/re.html#re.finditer): the match objects.** [`finditer`](https://docs.python.org/3/library/re.html#re.finditer) gives the **match objects**, with their positions - when you need more
than the text:

```python run
import re

comment = "Refinanced from loan L000391; L000048 and L000387 closed."
for m in re.finditer(r"L\d{6}", comment):
    print(m.group(), "at", m.start())
```

**[`split`](https://docs.python.org/3/library/re.html#re.split) with a pattern.** [`re.split`](https://docs.python.org/3/library/re.html#re.split) cuts at every match - when the separators vary:

```python run
import re

print(re.split(r"\s*[;,]\s*", "retail; sme,corporate ,  project"))
print(re.split(r"\s+", "  Iron   Retail  ET ".strip()))
```

**[`re.compile`](https://docs.python.org/3/library/re.html#re.compile): a pattern used many times.** [`re.compile`](https://docs.python.org/3/library/re.html#re.compile) turns a pattern into an object with the same methods. Give it a name at
the top of the script, and use it in a loop - it reads well and is checked once:

```python run
import csv
import re

LOAN_ID = re.compile(r"\bL\d{6}\b")

with open("data/loan_comments.csv", encoding="utf-8") as file:
    comments = list(csv.DictReader(file))

mentioned = [(c["loan_id"], LOAN_ID.findall(c["comment"])) for c in comments]
others = [(loan, found) for loan, found in mentioned if found]
print(len(others), "comments mention another loan, e.g.", others[:3])
```

**[`re.subn`](https://docs.python.org/3/library/re.html#re.subn): count the replacements.** [`re.subn`](https://docs.python.org/3/library/re.html#re.subn) works like [`re.sub`](https://docs.python.org/3/library/re.html#re.sub), and also returns the number of replacements - useful in a
cleaning report:

```python run
import re

text, n = re.subn(r"\s{2,}", " ", "a  b   c d")
print(text, "|", n, "replacements")
```

**Exercise**

1. Split `"retail;sme , corporate,project"` into the four words with one
   [`re.split`](https://docs.python.org/3/library/re.html#re.split), without spaces around the words.

::: details Answer
```python
import re

print(re.split(r"\s*[;,]\s*", "retail;sme , corporate,project"))
```
:::

### Named groups, back-references, a function as the replacement

#### Named groups: `(?P<name>...)`

With many groups, numbers are hard to follow. Give each group a **name**:

```python run
import re

pattern = r"Rate changed from (?P<old>[\d.]+)% to (?P<new>[\d.]+)% as of (?P<date>\d{2}\.\d{2}\.\d{4})"
m = re.search(pattern, "Rate changed from 12.97% to 13.47% as of 22.03.2026.")

print(m.group("old"), m.group("new"), m.group("date"))
print(m.groupdict())                    # all groups as a dictionary
print(float(m["new"]) - float(m["old"]))     # m["new"] is the same as m.group("new")
```

**An optional group.** A group that did not take part in the match gives `None` - for example an optional
part:

```python run
import re

PAYMENT = re.compile(r"(\d[\d ]*),(\d{2})(?: (EUR|USD))?")
print(PAYMENT.search("paid 1 250,00 EUR").groups())
print(PAYMENT.search("paid 99,50").groups())          # the currency is missing
print(PAYMENT.search("paid 99,50").groups("EUR"))     # a default for missing groups
```

**Records from a text.** A list of records from a text - [`finditer`](https://docs.python.org/3/library/re.html#re.finditer) with named groups and [`groupdict()`](https://docs.python.org/3/library/re.html#re.Match.groupdict), one
dictionary per match ([session 6](./06-dictionaries.md)):

```python run
import re

text = "Rate changed from 12.97% to 13.47% as of 22.03.2026. Rate changed from 4.17% to 2.67% as of 23.03.2026."
RATE = re.compile(r"from (?P<old>[\d.]+)% to (?P<new>[\d.]+)% as of (?P<date>[\d.]+\d)")
records = [m.groupdict() for m in RATE.finditer(text)]
print(records)
print([round(float(r["new"]) - float(r["old"]), 2) for r in records])
```

#### Back-references: reorder the parts

In the replacement, `\1`, `\2` (or `\g<name>`) insert the text of a group. A date
`dd.mm.yyyy` becomes ISO:

```python run
import re

text = "Payment received on 15.09.2026, review on 01.03.2027."
print(re.sub(r"(\d{2})\.(\d{2})\.(\d{4})", r"\3-\2-\1", text))
print(re.sub(r"(?P<d>\d{2})\.(?P<m>\d{2})\.(?P<y>\d{4})", r"\g<y>-\g<m>-\g<d>", text))
```

::: warning The replacement is a raw string too
Without `r`, Python reads `"\1"` itself, as the character number 1 - the group is
lost:

```python run
import re

print(repr(re.sub(r"(\d{2})\.(\d{2})", "\2/\1", "15.09")))    # '\x02/\x01' - not a date
print(repr(re.sub(r"(\d{2})\.(\d{2})", r"\2/\1", "15.09")))   # '09/15'
```
:::

#### A function as the replacement

When the new text must be **calculated**, give [`sub`](https://docs.python.org/3/library/re.html#re.sub) a function: it gets the match
object and returns the replacement. Every amount in a text, converted to thousands
of EUR:

```python run
import re

def to_thousands(m):
    value = float(m.group(1).replace(" ", "").replace(",", "."))
    return f"{value / 1000:.1f}k EUR"

text = "Payment of 2 069,77 EUR received; then 45 544,40 EUR."
print(re.sub(r"(\d[\d ]*,\d{2}) EUR", to_thousands, text))
```

**Legal forms.** Normalise all legal forms in company names with one pattern and a dictionary:

```python run
import re

FORMS = {"OOD": "OOD", "EOOD": "EOOD", "AD": "AD", "EAD": "EAD", "ET": "ET", "LTD": "Ltd."}
FORM_AT_END = re.compile(r"\b((?:[A-Za-z]\.?){2,4})\.?$")

def fix_form(m):
    bare = m.group(1).replace(".", "").upper()
    return FORMS.get(bare, m.group(1))

for name in ["Green Build E.A.D.", "Blue Wines eood", "Rila Print e.o.o.d.", "North Hotels ET", "Iron Foods ad"]:
    print(f"{name:<22} -> {FORM_AT_END.sub(fix_form, name)}")
```

::: details Advanced: patterns that take forever
Patterns with nested quantifiers, like `(\d+)+$`, can take a very long time on a long
text that almost matches ("catastrophic backtracking"). Keep patterns simple, avoid
`(...+)+`, and do not run patterns written by other people on big data without a
test. Python 3.11 added *possessive* quantifiers (`*+`, `++`) and atomic groups
`(?>...)` that prevent it - rarely needed in data work.
:::

**Exercise**

1. Write one pattern with named groups for `"Overdue 60 days. Reminder sent to
   radoslav.iliev@example.org on 2026-04-24."` that gives the days, the e-mail and
   the date with [`groupdict()`](https://docs.python.org/3/library/re.html#re.Match.groupdict).

::: details Answer
```python
import re

text = "Overdue 60 days. Reminder sent to radoslav.iliev@example.org on 2026-04-24."
m = re.search(r"Overdue (?P<days>\d+) days.*sent to (?P<email>\S+) on (?P<date>\d{4}-\d{2}-\d{2})", text)
print(m.groupdict())
```
:::

### Extraction from free text

The comments of the credit officers (`loan_comments.csv`, new today) are free text.
Each type of comment has its own shape:

```python run
import csv
from collections import Counter

with open("data/loan_comments.csv", encoding="utf-8") as file:
    comments = list(csv.DictReader(file))

print(len(comments), "comments")
print(Counter(c["comment"].split()[0] for c in comments))
for c in comments[:6]:
    print(c["comment"])
```

**Classify the comments.** Classify every comment with a dictionary **type -> pattern**: the first pattern
that matches gives the type - like a `CASE WHEN ... LIKE` chain in SQL:

```python run
import csv
import re
from collections import Counter

TYPES = {
    "payment": r"^Payment of",
    "restructuring": r"restructuring",
    "collateral": r"^Collateral revalued",
    "reminder": r"^Overdue \d+ days",
    "refinancing": r"^Refinanced from loan L\d{6}",
    "disbursement": r"^Disbursement to IBAN",
    "guarantee": r"\bEIK \d{9}",
    "rate change": r"^Rate changed",
    "review": r"^Annual review",
}

def comment_type(text):
    for name, pattern in TYPES.items():
        if re.search(pattern, text):
            return name
    return "other"

with open("data/loan_comments.csv", encoding="utf-8") as file:
    print(Counter(comment_type(c["comment"]) for c in csv.DictReader(file)))
```

#### Amounts and their currency

A Bulgarian amount with groups of thousands: 1 to 3 digits, then any number of
"a space and 3 digits", then a comma and 2 digits:

```python run
import re

BG_AMOUNT = r"\d{1,3}(?: \d{3})*,\d{2}"
text = "Payment of 2 069,77 EUR, then 45 544,40 EUR and 1 250 000,00 EUR; ref 12345,6"
print(re.findall(BG_AMOUNT, text))
print([bool(re.fullmatch(BG_AMOUNT, s)) for s in ["1 234,56", "1234,56", "12 34,56", "1 234,5"]])
```

**Amounts in any style.** Amounts are written in different styles: `2 069,77 EUR`, `20,960.03 EUR`, `99,400
EUR`. One pattern for "digits with spaces, commas and points, then a currency", and
the `parse_amount` of [Numbers in any format](./07-text-processing.md#numbers-in-any-format) (lecture 7,
Self-study) for the number:

```python run
import re

AMOUNT = re.compile(r"(\d[\d ,.]*\d)\s?(EUR|USD)")

def parse_amount(raw):
    s = raw.replace(" ", "")
    last = max(s.rfind(","), s.rfind("."))
    if last >= 0 and len(s) - last - 1 in (1, 2):
        whole, decimals = s[:last], s[last + 1:]
    else:
        whole, decimals = s, "0"
    return float(whole.replace(",", "").replace(".", "") + "." + decimals)

for text in ["Payment of 2 069,77 EUR received on 26.04.2026.",
             "Refinanced from loan L000391; old balance 20,960.03 EUR closed.",
             "Collateral revalued: 99,400 EUR (valuation report from 12.06.2026)."]:
    for number, currency in AMOUNT.findall(text):
        print(f"{number!r:<14}{currency} -> {parse_amount(number)}")
```

**Exercise**

1. Take the **new maturity** out of every restructuring comment (`"... new maturity
   2034-11-04."`) and find the latest one.

::: details Answer
```python
import csv
import re

with open("data/loan_comments.csv", encoding="utf-8") as file:
    texts = [row["comment"] for row in csv.DictReader(file)]

found = []
for t in texts:
    m = re.search(r"new maturity (\d{4}-\d{2}-\d{2})", t)
    if m:
        found.append(m.group(1))
print(len(found), max(found))      # ISO dates sort correctly as text
```
:::

## Read more

- Reference: [`re`](https://docs.python.org/3/library/re.html)
- [Regular expression HOWTO](https://docs.python.org/3/howto/regex.html) (the official
  tutorial)
- [regex101.com](https://regex101.com) - test a pattern and see what each part
  fits (choose *Python*)
- Real Python: [Regular expressions: regexes in Python](https://realpython.com/regex-python/)

**Next session:** NumPy and pandas - arrays that calculate a whole column at once, and
the two objects of pandas: the `Series` (a column) and the `DataFrame` (a table).
