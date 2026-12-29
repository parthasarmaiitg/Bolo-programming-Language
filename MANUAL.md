# BOLO Language Manual

BOLO is a small language for doing calculations and simple loops. You can write it in English, Hindi, or both. Each line holds one statement.

## Contents

1. [Running a program](#running-a-program)
2. [Numbers and math](#numbers-and-math)
3. [Variables](#variables)
4. [Showing output](#showing-output)
5. [Functions](#functions)
6. [Comparisons](#comparisons)
7. [Repeat loops](#repeat-loops)
8. [While loops](#while-loops)
9. [Hindi keyword table](#hindi-keyword-table)
10. [Comments](#comments)
11. [Errors and what they mean](#errors-and-what-they-mean)
12. [Limits](#limits)
13. [Not yet supported](#not-yet-supported)

## Running a program

Save your code in a file ending in `.sl` and run:

```bash
python3 bolo.py myprogram.sl
```

On Windows, use `python` or `py` instead of `python3`.

## Numbers and math

Numbers are whole numbers or decimals. Use these operators:

| Operator | Meaning | Example | Result |
|---|---|---|---|
| `+` | add | `2 + 3` | `5` |
| `-` | subtract | `10 - 4` | `6` |
| `*` | multiply | `3 * 4` | `12` |
| `/` | divide | `10 / 4` | `2.5` |
| `( )` | brackets, to change the order | `2 * (3 + 4)` | `14` |
| `-` before a value | negative | `-5 + 2` | `-3` |

Multiplication and division happen before addition and subtraction, as in school maths. So `2 + 3 * 4` gives `14`.

Dividing by zero gives an error.

## Variables

A variable stores a value under a name. Create one with `maan lo` or `let`:

```text
maan lo x = 5
let total = x * 2 + 1
```

- Use `maan lo` (Hindi) or `let` (English) to create or change a variable.
- A name can use letters, digits, and `_`, for example `score`, `total2`, or `my_name`. It cannot start with a digit.
- Using a name before setting it gives an error.
- Variables keep their values for the rest of the program.

```text
maan lo x = 5
maan lo x = x + 1
dikhao x
```

Output: `6`

## Showing output

Use `dikhao` (Hindi) or `print` (English) to show a value:

```text
dikhao 10 + 5
print(10 + 5)
Add karo 4+2
jodo 4+2
```

All four lines print the result. `Add karo`, `jodo`, `dikhao`, `batao`, and `दिखाओ` all mean print. You can also write `print(...)` with brackets.

## Functions

A function takes values in brackets and gives back a result. BOLO has these built-in functions:

| Function | What it does | Example | Result |
|---|---|---|---|
| `print(value)` | shows a value | `print(7)` | `7` |
| `add(a, b)` | adds two values | `add(2, 3)` | `5` |
| `max(a, b)` | the bigger of two values | `max(4, 9)` | `9` |
| `min(a, b)` | the smaller of two values | `min(4, 9)` | `4` |
| `square(a)` | multiplies a value by itself | `square(7)` | `49` |

Functions work inside other calculations:

```text
maan lo x = max(3, 8) + square(2)
print(x)
```

Output: `12`

Only these functions can be used. Any other name, such as `delete` or `open`, gives the error "not allowed". This is what keeps BOLO programs safe.

## Comparisons

Comparisons ask whether something is true. The answer is `1` for true and `0` for false.

| Hindi | English | Meaning | Example |
|---|---|---|---|
| `bada` | `>` | greater than | `x bada 5` |
| `chhota` | `<` | less than | `x chhota 5` |
| `barabar` | `==` | equal to | `x barabar 5` |
| (none) | `>=` | greater than or equal | `x >= 5` |
| (none) | `<=` | less than or equal | `x <= 5` |
| (none) | `!=` | not equal | `x != 5` |

```text
maan lo x = 7
dikhao x bada 5
dikhao x chhota 5
```

Output:

```text
1
0
```

## Repeat loops

A repeat loop runs the same code a fixed number of times.

**One line:** write the number, then `baar` (Hindi) and the statement:

```text
3 baar print(7)
```

Output: `7` three times.

**Many lines:** write the number and `baar karo`, put the code inside, and end with `khatam` (or `end`):

```text
2 baar karo
    dikhao 1
    dikhao 2
khatam
```

Output:

```text
1
2
1
2
```

In English, the same loop looks like this:

```text
repeat 2
    print(1)
end
```

Indentation (spaces at the start of a line) is optional. It only makes the code easier to read.

## While loops

A while loop keeps running as long as its condition is true (`1`).

```text
maan lo i = 1
jab tak i chhota 4 karo
    dikhao i * 10
    maan lo i = i + 1
khatam
```

Output:

```text
10
20
30
```

In English:

```text
let i = 1
while i < 4
    print(i * 10)
    let i = i + 1
end
```

Always change the variable inside the loop, so the condition eventually becomes false. If it never becomes false, BOLO stops the program after too many steps (see [Limits](#limits)).

Every block that starts with `2 baar karo`, `repeat 2`, `jab tak`, or `while` must end with `khatam` or `end`.

## Hindi keyword table

| Hindi | English equivalent | Meaning |
|---|---|---|
| `maan lo` | `let` | set a variable |
| `dikhao`, `jodo`, `batao`, `Add karo` | `print` | show a value |
| `jab tak` | `while` | loop while true |
| `baar` | `repeat` (in `3 baar`) | times |
| `karo`, `kar`, `करो` | (ignored) | "do", removed from the line |
| `khatam` | `end` | end of a block |
| `bada` | `>` | greater than |
| `chhota` | `<` | less than |
| `barabar` | `==` | equal to |

You can mix languages in one program. For example, `maan lo x = 5` and `let y = 3` can be in the same file.

## Comments

BOLO does not have comments yet. Any text that is not valid BOLO code causes an error, so keep notes in a separate file.

## Errors and what they mean

Errors show the line number where the problem is.

| Message | What to do |
|---|---|
| `'x' is not set yet` | Create the variable first with `maan lo x = ...`. |
| `'delete' is not allowed` | Only the built-in functions can be used. Check the spelling. |
| `cannot divide by zero` | Check the divisor on that line. |
| `too many steps` | A loop runs too long. Check that the loop condition can become false. |
| `that number is too big` | The value is larger than 10 to the power of 100. |
| `'khatam' or 'end' has no matching block` | You wrote `khatam` without a loop above it. |
| `this block has no 'khatam' or 'end'` | A loop has no `khatam`. Add one at the end of the loop. |
| `write it like this: let name = value` | Check the shape of the `let` line. |
| `was not understood` or `'$' is not understood` | A character or word BOLO does not know. Check the spelling. |

## Limits

BOLO has built-in safety limits:

- **Steps:** a program can run at most 100,000 steps. Each statement and each loop round counts as one step. This stops endless loops.
- **Big numbers:** a value cannot be larger than 10 to the power of 100.
- **No file, network, or system access:** programs can only use the functions listed above.

## Not yet supported

These features are planned for later versions:

- `if` / `else` (decisions)
- Text (strings)
- Comments
- Lists
- Writing your own functions

Ideas and suggestions are welcome. Open an issue on the GitHub repository.
