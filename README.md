# BOLO

BOLO is a small, safe calculator language. You can write programs in English, Hindi, or a mix of both.
Try it now
https://bololanguage.edgeone.dev

```text
maan lo x = 5
Add karo 4+2
dikhao x * 2
3 baar print(x)
```

Output:

```text
6
10
5
5
5
```

## Features

- Numbers, `+ - * /`, and brackets `( )`
- Variables with `maan lo` (or `let`)
- Comparisons: `bada`, `chhota`, `barabar` (or `> < ==`)
- Loops: `N baar karo ... khatam` and `jab tak ... khatam`
- Hindi and English keywords
- Lists with indexing, plus `len`, `push`, `pop`, `swap`, and `range`
- `if` / `else` (`agar` / `warna`), `for` loops, `break` and `continue`
- Your own functions (`kaam` / `func`), including recursion
- Comments with `#`
- Safe by design: a program can only call functions the host allows, and loops and recursion have limits

See the full [language manual](docs/MANUAL.md).

## Requirements

- Python 3.8 or newer
- A terminal (Command Prompt, PowerShell, Terminal on Mac, or any Linux terminal)

No extra packages are needed.

## How to run

First, download the project. Either click **Code > Download ZIP** on GitHub and unzip it, or clone it with Git:

```bash
git clone https://github.com/YOUR-USERNAME/bolo.git
cd bolo
```

Then run an example program.

**Windows (Command Prompt or PowerShell):**

```bat
cd bolo
python bolo.py examples\hello.sl
```

If `python` does not work, try `py bolo.py examples\hello.sl`.

**Mac or Linux:**

```bash
cd bolo
python3 bolo.py examples/hello.sl
```

Try the other examples:

```bash
python3 bolo.py examples/hindi.sl
python3 bolo.py examples/loops.sl
python3 bolo.py examples/dsa.sl
python3 bolo.py examples/dsa_hindi.sl
```

## Write your own program

1. Create a file ending in `.sl`, for example `myprogram.sl`. Save it as UTF-8 (most editors do this by default).
2. Write your BOLO code in it, one statement per line.
3. Run it:

```bash
python3 bolo.py myprogram.sl
```

## Troubleshooting

| Problem | Fix |
|---|---|
| `python: command not found` | Install Python from python.org. On Windows, tick "Add Python to PATH" during installation. Or try `py`. |
| `cannot open the file` | Check the file name and that you are in the right folder. Use `dir` (Windows) or `ls` (Mac/Linux) to see the files. |
| Hindi text looks broken | Save the `.sl` file as UTF-8. |
| `Error: line 3: ...` | BOLO found a problem on that line. Read the message, then check [Errors](docs/MANUAL.md#errors-and-what-they-mean) in the manual. |

## Project structure

```text
bolo/
├── bolo.py          the interpreter (the language itself)
├── README.md        this file
├── .gitignore       files Git should ignore
├── docs/
│   └── MANUAL.md    the language guide
└── examples/        sample programs to try
```

## Upload to GitHub

1. Create a new repository on GitHub named `bolo` (do not add a README there, because you already have one).
2. In the `bolo` folder, run:

```bash
git init
git add .
git commit -m "First version of BOLO"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/bolo.git
git push -u origin main
```

Replace `YOUR-USERNAME` with your GitHub username.

## License

Add a license of your choice. For an open-source project, MIT is a common choice. You can add one from GitHub by clicking **Add file > Create new file**, typing `LICENSE`, and choosing the MIT template.
