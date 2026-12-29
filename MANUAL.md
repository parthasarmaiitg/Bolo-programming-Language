# BOLO Language Manual

BOLO is a small language for doing calculations and simple loops. You can write it in English, Hindi, or both. Each line holds one statement.

## Contents

1. [Running a program](#running-a-program)
2. [Numbers and math](#numbers-and-math)
3. [Variables](#variables)
4. [Showing output](#showing-output)
5. [Built-in functions](#built-in-functions)
6. [Comparisons and logic](#comparisons-and-logic)
7. [Conditions (if / else)](#conditions-if--else)
8. [Repeat loops](#repeat-loops)
9. [While loops](#while-loops)
10. [For loops](#for-loops)
11. [Break and continue](#break-and-continue)
12. [Lists](#lists)
13. [Your own functions](#your-own-functions)
14. [Data structure examples](#data-structure-examples)
15. [Hindi keyword table](#hindi-keyword-table)
16. [Comments](#comments)
17. [Errors and what they mean](#errors-and-what-they-mean)
18. [Limits](#limits)
19. [Not yet supported](#not-yet-supported)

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
| `//` | whole-number divide (rounds down) | `10 // 4` | `2` |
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

## Built-in functions

A built-in function takes values in brackets and gives back a result. BOLO has these built-in functions:

| Function | What it does | Example | Result |
|---|---|---|---|
| `print(value)` | shows a value | `print(7)` | `7` |
| `add(a, b)` | adds two values | `add(2, 3)` | `5` |
| `max(a, b)` | the bigger of two values | `max(4, 9)` | `9` |
| `min(a, b)` | the smaller of two values | `min(4, 9)` | `4` |
| `square(a)` | multiplies a value by itself | `square(7)` | `49` |
| `len(list)` | number of items in a list | `len([4, 5])` | `2` |
| `push(list, value)` | adds a value to the end of a list | `push(nums, 7)` | the list |
| `pop(list)` | removes and gives back the last value | `pop(nums)` | the last value |
| `swap(list, i, j)` | swaps two items | `swap(nums, 0, 2)` | `0` |
| `range(n)` | a list of numbers from 0 to n-1 | `range(3)` | `[0, 1, 2]` |

Functions work inside other calculations:

```text
maan lo x = max(3, 8) + square(2)
print(x)
```

Output: `12`

Only these functions can be used. Any other name, such as `delete` or `open`, gives the error "not allowed". This is what keeps BOLO programs safe.

## Comparisons and logic

Comparisons ask whether something is true. The answer is `1` for true and `0` for false.

| Hindi | English | Meaning | Example |
|---|---|---|---|
| `bada` | `>` | greater than | `x bada 5` |
| `chhota` | `<` | less than | `x chhota 5` |
| `barabar` | `==` | equal to | `x barabar 5` |
| `bada barabar` (or `bada ya barabar`) | `>=` | greater than or equal | `x bada barabar 5` |
| `chhota barabar` (or `chhota-barabar`) | `<=` | less than or equal | `x chhota-barabar 5` |
| `barabar nahi` | `!=` | not equal | `x barabar nahi 5` |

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

### Combining conditions

Use `and`, `or`, and `not` to combine conditions. In Hindi, use `aur`, `ya`, and `nahi`.

```text
let x = 4
if x > 3 and x < 10
    print(1)
end
```

Output: `1`

`not` flips a condition: `not x == 4` is false when `x` is 4.

## Conditions (if / else)

Use `agar` (Hindi) or `if` (English) to run code only when a condition is true. Use `warna` (Hindi) or `else` (English) for the other case. Every `if` block ends with `khatam` or `end`.

```text
maan lo marks = 72
agar marks bada 50 karo
    dikhao 1
warna
    dikhao 0
khatam
```

Output: `1`

The `else` part is optional. You can leave it out.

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

Every block that starts with `2 baar karo`, `repeat 2`, `jab tak`, `while`, `agar`, `if`, `har`, `for`, `kaam`, or `func` must end with `khatam` or `end`.

## For loops

`har x mein list karo` (Hindi) or `for x in list` (English) runs the code once for each item in a list.

```text
let data = [4, 8, 15]
for x in data
    print(x * 2)
end
```

Output: `8`, `16`, `30`

To repeat something a set number of times, combine `for` with `range`. `range(5)` gives the numbers 0 to 4:

```text
for i in range(3)
    print(i)
end
```

Output: `0`, `1`, `2`

## Break and continue

- `ruko` (Hindi) or `break` stops the loop completely.
- `aage` (Hindi) or `continue` skips to the next round of the loop.

```text
for x in range(10)
    if x == 2
        continue
    end
    if x == 5
        break
    end
    print(x)
end
```

Output: `0`, `1`, `3`, `4`

## Lists

A list holds several values in order, inside square brackets:

```text
let nums = [5, 2, 9]
print(nums)
print(nums[0])
```

Output: `[5, 2, 9]`, then `5`

- Positions start at 0, so `nums[0]` is the first item.
- To change an item, write `nums[1] = 7`.
- Lists can contain lists. This is how you make grids and graphs: `let grid = [[1, 2], [3, 4]]` makes `grid[1][0]` equal to `3`.
- Negative positions are not allowed. A position outside the list gives an error.
- Lists are shared. If you write `let copy = nums`, changing `copy` also changes `nums`.

Built-in functions for lists:

| Function | What it does | Example | Result |
|---|---|---|---|
| `len(list)` | number of items | `len([4, 5])` | `2` |
| `push(list, value)` | adds a value at the end | `push(nums, 7)` | the list |
| `pop(list)` | removes and gives back the last value | `pop(nums)` | the last value |
| `swap(list, i, j)` | swaps two items | `swap(nums, 0, 2)` | `0` |
| `range(n)` or `range(a, b)` | a list of whole numbers | `range(3)` | `[0, 1, 2]` |

A list can have at most 10,000 items.

## Your own functions

Write a function with `kaam` (Hindi) or `func` (English). Give back a value with `wapas` (Hindi) or `return`. End the function with `khatam` or `end`.

```text
func square_plus_one(n)
    return n * n + 1
end
print(square_plus_one(3))
```

Output: `10`

Hindi version:

```text
kaam double(n)
    wapas n * 2
khatam
dikhao double(21)
```

Output: `42`

Rules for functions:

- Define functions at the top level, not inside a loop or another function.
- A function can call itself. This is called recursion, and many algorithms use it.
- A function can only see its own values: its parameters, and variables it creates. To use a value from outside, pass it in as a parameter.
- If a function has no `return`, its answer is `0`.
- A function cannot have the same name as a built-in function.

Recursion example:

```text
func factorial(n)
    if n <= 1
        return 1
    end
    return n * factorial(n - 1)
end
print(factorial(5))
```

Output: `120`

## Data structure examples

A stack is a list where you add and remove from the same end:

```text
let stack = []
push(stack, 10)
push(stack, 20)
print(pop(stack))
```

Output: `20`

The file `examples/dsa.sl` has more: bubble sort, binary search, recursion, and a loop with `break` and `continue`.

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
| `agar` | `if` | run only if a condition is true |
| `warna` | `else` | otherwise |
| `har` ... `mein` | `for` ... `in` | for each item in a list |
| `kaam` | `func` | define your own function |
| `wapas` | `return` | give back a value from a function |
| `ruko` | `break` | leave the loop |
| `aage` | `continue` | go to the next round of the loop |
| `aur`, `ya`, `nahi` | `and`, `or`, `not` | combine or flip conditions |

You can mix languages in one program. For example, `maan lo x = 5` and `let y = 3` can be in the same file.

## Comments

Anything after `#` on a line is ignored. Use comments to explain your code:

```text
# this whole line is a comment
let x = 5   # this part is a comment too
```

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
| `index 5 is out of range` | The position is too big or negative. Lists start at position 0. |
| `a list cannot be used in math or comparisons` | Use one item, such as `nums[0]`, instead of the whole list. |
| `'ruko' (break) ... only work inside a loop` | Move `ruko` or `aage` inside a loop. |
| `'wapas' (return) only works inside a kaam` | Put `wapas` inside a function. |
| `is called too deeply` | A function calls itself too many times. Check that the recursion has a stopping condition. |
| `'x' is not set yet` inside a function | Functions cannot see outside variables. Pass the value as a parameter. |

## Limits

BOLO has built-in safety limits:

- **Steps:** a program can run at most 300,000 steps. Each statement, loop round, and function call counts as one step. This stops endless loops.
- **Function depth:** functions can call each other at most 100 levels deep. This stops endless recursion.
- **List size:** a list can have at most 10,000 items.
- **Big numbers:** a value cannot be larger than 10 to the power of 100.
- **No file, network, or system access:** programs can only use the functions listed above.

## Not yet supported

These features are planned for later versions:

- Text (strings)
- Dictionaries (key and value pairs)
- Sorting built in (write your own sort, as in `examples/dsa.sl`)
- Single-line `if` statements (write `if` on its own line)

Ideas and suggestions are welcome. Open an issue on the GitHub repository.
