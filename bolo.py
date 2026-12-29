# ============================================================
#  BOLO: a small, safe calculator language (English + Hindi)
#  Run from terminal:  python3 bolo.py examples/hello.sl
#  Language guide:     docs/MANUAL.md
# ============================================================

import operator
import sys
import unicodedata


# ------------------------------------------------------------
# 1. ERRORS
# ------------------------------------------------------------

class BoloError(Exception):
    """An error in a BOLO program. It is shown with the line number."""
    pass


# ------------------------------------------------------------
# 2. HINDI WORDS (Hindi words -> BOLO words)
# ------------------------------------------------------------

def nfc_lower(text):
    # Put Hindi letters in one standard form, and make English letters lowercase.
    return unicodedata.normalize("NFC", text).lower()


# Words that start a line. They mean "print".
_COMMANDS_RAW = {
    "add karo": "print",
    "jodo": "print",
    "dikhao": "print",
    "batao": "print",
    "जोड़ो": "print",
    "जोड़ करो": "print",
    "दिखाओ": "print",
}

# Words that can appear anywhere in a line.
_WORDS_RAW = {
    "maan lo": "let",        # maan lo x = 5
    "jab tak": "while",      # jab tak x chhota 5 karo
    "khatam": "end",         # ends a block
    "bada": ">",             # x bada 5 means x > 5
    "chhota": "<",           # x chhota 5 means x < 5
    "barabar": "==",         # x barabar 5 means x == 5
}

# Filler words. They are removed from the line.
_FILLERS_RAW = {"karo", "kar", "करो"}

COMMANDS = {nfc_lower(k): v for k, v in _COMMANDS_RAW.items()}
WORDS = {nfc_lower(k): v for k, v in _WORDS_RAW.items()}
FILLERS = {nfc_lower(w) for w in _FILLERS_RAW}


def phrase_at(tokens, i, table):
    # Try a two-word phrase first, then a one-word phrase.
    # Returns (BOLO word, number of tokens used) or (None, 0).
    for count in (2, 1):
        if i + count <= len(tokens):
            key = nfc_lower(" ".join(tokens[i:i + count]))
            if key in table:
                return table[key], count
    return None, 0


def translate_words(tokens):
    # Replace Hindi words with BOLO words and remove filler words.
    out = []
    i = 0
    while i < len(tokens):
        word, used = phrase_at(tokens, i, WORDS)
        if used:
            out.append(word)
            i += used
        elif nfc_lower(tokens[i]) in FILLERS:
            i += 1
        else:
            out.append(tokens[i])
            i += 1
    return out


# ------------------------------------------------------------
# 3. TOKENIZER (split a line into pieces)
# ------------------------------------------------------------

SINGLE_SYMBOLS = "+-*/(),=<>!"
TWO_SYMBOLS = {"==", "!=", "<=", ">="}
ALL_SYMBOLS = set(SINGLE_SYMBOLS) | TWO_SYMBOLS


def is_word_char(ch):
    # English letters, digits, _ and Hindi (non-ASCII) letters can be part of a word.
    return ch.isalnum() or ch == "_" or (
        not ch.isascii() and not ch.isspace() and ch not in SINGLE_SYMBOLS
    )


def is_number(tok):
    return tok.isascii() and tok.isdigit()


def tokenize(text, line_number):
    text = unicodedata.normalize("NFC", text)
    tokens = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch.isspace():
            i += 1
        elif ch.isascii() and ch.isdigit():
            start = i
            while i < len(text) and text[i].isascii() and text[i].isdigit():
                i += 1
            tokens.append(text[start:i])            # for example 42
        elif is_word_char(ch):
            start = i
            while i < len(text) and is_word_char(text[i]):
                i += 1
            tokens.append(text[start:i])            # for example total or जोड़ो
        elif ch in SINGLE_SYMBOLS:
            two = text[i:i + 2]
            if two in TWO_SYMBOLS:                  # for example == or >=
                tokens.append(two)
                i += 2
            else:                                   # for example + or (
                tokens.append(ch)
                i += 1
        else:
            raise BoloError(f"line {line_number}: '{ch}' is not understood")
    return tokens


# ------------------------------------------------------------
# 4. TRANSLATOR (turn a Hindi line into a BOLO line)
# ------------------------------------------------------------

def translate_statement(tokens):
    # "Add karo 4+2" becomes print ( 4 + 2 )
    command, used = phrase_at(tokens, 0, COMMANDS)
    if command:
        return [command, "("] + translate_words(tokens[used:]) + [")"]
    return translate_words(tokens)


def translate(text, line_number):
    tokens = tokenize(text, line_number)
    if not tokens:
        return []
    # "3 baar print(x)" becomes repeat 3 print ( x )
    if len(tokens) >= 2 and is_number(tokens[0]) and nfc_lower(tokens[1]) == "baar":
        return ["repeat", tokens[0]] + translate_statement(tokens[2:])
    return translate_statement(tokens)


# ------------------------------------------------------------
# 5. CALCULATOR (the parser that works out values)
# ------------------------------------------------------------

COMPARE = {
    "<": operator.lt,
    ">": operator.gt,
    "<=": operator.le,
    ">=": operator.ge,
    "==": operator.eq,
    "!=": operator.ne,
}


class Parser:
    # Grammar, from the lowest priority to the highest:
    #   comparison := expression (COMPARE_OP expression)?
    #   expression := term (('+' | '-') term)*
    #   term       := unary (('*' | '/') unary)*
    #   unary      := '-' unary | factor
    #   factor     := NUMBER | NAME | NAME '(' args ')' | '(' comparison ')'

    def __init__(self, tokens, variables, actions, line_number):
        self.tokens = tokens
        self.pos = 0
        self.variables = variables
        self.actions = actions
        self.line = line_number

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def take(self):
        tok = self.peek()
        if tok is None:
            raise BoloError(f"line {self.line}: the line ended unexpectedly")
        self.pos += 1
        return tok

    def expect(self, symbol):
        tok = self.take()
        if tok != symbol:
            raise BoloError(f"line {self.line}: expected '{symbol}' but found '{tok}'")

    def comparison(self):
        left = self.expression()
        if self.peek() in COMPARE:
            op = self.take()
            right = self.expression()
            return 1 if COMPARE[op](left, right) else 0   # 1 means true, 0 means false
        return left

    def expression(self):
        value = self.term()
        while self.peek() in ("+", "-"):
            op = self.take()
            right = self.term()
            value = value + right if op == "+" else value - right
        return value

    def term(self):
        value = self.unary()
        while self.peek() in ("*", "/"):
            op = self.take()
            right = self.unary()
            if op == "*":
                value = value * right
            else:
                if right == 0:
                    raise BoloError(f"line {self.line}: cannot divide by zero")
                value = value / right
        return value

    def unary(self):
        if self.peek() == "-":
            self.take()
            return -self.unary()
        return self.factor()

    def factor(self):
        tok = self.take()
        if is_number(tok):
            return int(tok)
        if tok == "(":
            value = self.comparison()
            self.expect(")")
            return value
        if tok in ALL_SYMBOLS:
            raise BoloError(f"line {self.line}: '{tok}' is not allowed here")
        if self.peek() == "(":
            return self.call(tok)
        if tok not in self.variables:
            raise BoloError(f"line {self.line}: '{tok}' is not set yet (use maan lo or let first)")
        return self.variables[tok]

    def call(self, name):
        # SAFETY GATE: only functions in ALLOWED_ACTIONS can run
        if name not in self.actions:
            raise BoloError(f"line {self.line}: '{name}' is not allowed")
        self.expect("(")
        args = []
        if self.peek() != ")":
            args.append(self.comparison())
            while self.peek() == ",":
                self.take()
                args.append(self.comparison())
        self.expect(")")
        try:
            return self.actions[name](*args)
        except Exception as error:
            raise BoloError(f"line {self.line}: '{name}' failed: {error}")


# ------------------------------------------------------------
# 6. RUNNER (reads the program and runs it)
# ------------------------------------------------------------

class Runner:
    def __init__(self, actions, max_steps=100000):
        self.actions = actions        # only the functions the host allowed
        self.variables = {}           # names set with maan lo / let
        self.max_steps = max_steps    # step limit, protects against infinite loops
        self.steps = 0

    def run(self, source):
        # First build a structure for the whole program (including loops), then run it.
        lines = []
        for number, text in enumerate(source.splitlines(), start=1):
            tokens = translate(text, number)
            if tokens:
                lines.append((number, tokens))
        program, _ = self.parse_block(lines, 0, None)
        self.execute(program)

    def parse_block(self, lines, pos, opened_at):
        # Read lines until "end" (khatam). Lines inside a loop are collected into a block.
        body = []
        while pos < len(lines):
            number, tokens = lines[pos]
            pos += 1
            head = tokens[0]

            if head == "end":
                if opened_at is None:
                    raise BoloError(f"line {number}: 'khatam' or 'end' has no matching block")
                return body, pos

            if head == "repeat" and len(tokens) == 2 and is_number(tokens[1]):
                inner, pos = self.parse_block(lines, pos, number)
                body.append(("repeat", number, int(tokens[1]), inner))

            elif head == "while":
                if len(tokens) < 2:
                    raise BoloError(f"line {number}: write it like this: jab tak condition karo")
                inner, pos = self.parse_block(lines, pos, number)
                body.append(("while", number, tokens[1:], inner))

            else:
                body.append(("line", number, tokens))

        if opened_at is not None:
            raise BoloError(f"line {opened_at}: this block has no 'khatam' or 'end'")
        return body, pos

    def execute(self, body):
        for item in body:
            kind = item[0]
            if kind == "line":
                _, number, tokens = item
                self.run_tokens(tokens, number)

            elif kind == "repeat":
                _, number, count, inner = item
                for _ in range(count):
                    self.count_step(number)
                    self.execute(inner)

            elif kind == "while":
                _, number, condition, inner = item
                while self.evaluate(condition, number) != 0:   # keep going while true
                    self.count_step(number)
                    self.execute(inner)

    def count_step(self, number):
        self.steps += 1
        if self.steps > self.max_steps:
            raise BoloError(f"line {number}: too many steps (the limit is {self.max_steps})")

    def run_tokens(self, tokens, number):
        self.count_step(number)
        if tokens[0] == "let":
            self.let_statement(tokens, number)
        elif tokens[0] == "repeat":
            self.repeat_statement(tokens, number)    # one-line loop: repeat 3 print(x)
        else:
            self.evaluate(tokens, number)

    def let_statement(self, tokens, number):
        # shape: let name = value
        if len(tokens) < 4 or tokens[2] != "=" or is_number(tokens[1]) or tokens[1] in ALL_SYMBOLS:
            raise BoloError(f"line {number}: write it like this: let name = value")
        value = self.evaluate(tokens[3:], number)
        if abs(value) > 10 ** 100:
            raise BoloError(f"line {number}: that number is too big")
        self.variables[tokens[1]] = value

    def repeat_statement(self, tokens, number):
        # shape: repeat 3 print(x)
        if len(tokens) < 3 or not is_number(tokens[1]):
            raise BoloError(f"line {number}: write it like this: repeat 3 print(x)")
        for _ in range(int(tokens[1])):
            self.run_tokens(tokens[2:], number)

    def evaluate(self, tokens, number):
        parser = Parser(tokens, self.variables, self.actions, number)
        value = parser.comparison()
        if parser.peek() is not None:
            raise BoloError(f"line {number}: '{parser.peek()}' was not understood")
        return value


# ------------------------------------------------------------
# 7. ALLOWED ACTIONS (the host decides what programs can do)
# ------------------------------------------------------------

def format_number(value):
    # 6.0 is shown as 6, and 2.5 stays 2.5
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def need_args(args, count, name):
    if len(args) != count:
        raise ValueError(f"{name} needs {count} value(s)")


def action_print(*args):
    need_args(args, 1, "print")
    print(format_number(args[0]))
    return args[0]


def action_add(*args):
    need_args(args, 2, "add")
    return args[0] + args[1]


def action_max(*args):
    need_args(args, 2, "max")
    return max(args[0], args[1])


def action_min(*args):
    need_args(args, 2, "min")
    return min(args[0], args[1])


def action_square(*args):
    need_args(args, 1, "square")
    return args[0] * args[0]


# To add a new function, write an action_ function above and add one line here.
ALLOWED_ACTIONS = {
    "print": action_print,
    "add": action_add,
    "max": action_max,
    "min": action_min,
    "square": action_square,
}


# ------------------------------------------------------------
# 8. START: run a .sl file from the terminal
# ------------------------------------------------------------

def main():
    if len(sys.argv) != 2:
        print("Usage: python3 bolo.py file.sl")
        print("Example: python3 bolo.py examples/hello.sl")
        sys.exit(1)

    path = sys.argv[1]
    try:
        with open(path, encoding="utf-8") as f:
            program = f.read()
    except OSError as error:
        print("Error: cannot open the file:", error)
        sys.exit(1)

    try:
        Runner(ALLOWED_ACTIONS).run(program)
    except BoloError as error:
        print("Error:", error)
        sys.exit(1)


if __name__ == "__main__":
    main()
