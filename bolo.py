# ============================================================
#  BOLO: a small, safe language for learning and practice (English + Hindi)
#  Run from terminal:  python3 bolo.py examples/hello.sl
#  Language guide:     docs/MANUAL.md
# ============================================================

import operator
import sys
import unicodedata


# ------------------------------------------------------------
# 0. LIMITS (the host decides these)
# ------------------------------------------------------------

MAX_STEPS = 300_000        # most statements and loop rounds in one program
MAX_CALL_DEPTH = 100       # most nested function calls (stops endless recursion)
MAX_LIST_LEN = 10_000      # most items in one list
MAX_NUMBER = 10 ** 100     # biggest allowed number


# ------------------------------------------------------------
# 1. ERRORS AND SIGNALS
# ------------------------------------------------------------

class BoloError(Exception):
    """An error in a BOLO program. It is shown with the line number."""
    pass


class Signal(Exception):
    """Not a real error. It jumps out of loops (break, continue) or functions (return)."""
    def __init__(self, kind, line, value=None):
        super().__init__(kind)
        self.kind = kind
        self.line = line
        self.value = value


def misplaced_message(signal):
    if signal.kind == "return":
        return f"line {signal.line}: 'wapas' (return) only works inside a kaam (function)"
    return f"line {signal.line}: 'ruko' (break) and 'aage' (continue) only work inside a loop"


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
    "agar": "if",            # agar x bada 5 karo
    "warna": "else",         # otherwise part of agar
    "har": "for",            # har x mein list karo
    "mein": "in",            # "in", as in har x mein list
    "kaam": "func",          # kaam naam(a, b) ... khatam
    "wapas": "return",       # wapas value
    "ruko": "break",         # leave the loop
    "aage": "continue",      # go to the next round of the loop
    "aur": "and",
    "ya": "or",
    "nahi": "not",
    "bada": ">",             # x bada 5 means x > 5
    "chhota": "<",           # x chhota 5 means x < 5
    "barabar": "==",         # x barabar 5 means x == 5
    "chhota barabar": "<=",  # x chhota barabar 5 means x <= 5
    "bada barabar": ">=",    # x bada barabar 5 means x >= 5
    "chhota ya barabar": "<=",
    "bada ya barabar": ">=",
    "barabar nahi": "!=",    # x barabar nahi 5 means x != 5
}

# Filler words. They are removed from the line.
_FILLERS_RAW = {"karo", "kar", "करो"}

COMMANDS = {nfc_lower(k): v for k, v in _COMMANDS_RAW.items()}
WORDS = {nfc_lower(k): v for k, v in _WORDS_RAW.items()}
FILLERS = {nfc_lower(w) for w in _FILLERS_RAW}

# Words with a special meaning. A variable or function cannot use these names.
KEYWORDS = {
    "let", "repeat", "while", "for", "in", "if", "else", "end",
    "func", "return", "break", "continue", "and", "or", "not",
}


def phrase_at(tokens, i, table):
    # Try the longest phrase first (3 words, then 2, then 1).
    # Returns (BOLO word, number of tokens used) or (None, 0).
    for count in (3, 2, 1):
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

SINGLE_SYMBOLS = "+-*/(),=<>![]"
TWO_SYMBOLS = {"==", "!=", "<=", ">=", "//"}
ALL_SYMBOLS = set(SINGLE_SYMBOLS) | TWO_SYMBOLS


def is_word_char(ch):
    # English letters, digits, _ and Hindi (non-ASCII) letters can be part of a word.
    return ch.isalnum() or ch == "_" or (
        not ch.isascii() and not ch.isspace() and ch not in SINGLE_SYMBOLS
    )


def is_number(tok):
    return tok.isascii() and tok.isdigit()


def is_name(tok):
    # A name starts with a letter (not a digit) and is not a keyword.
    return bool(tok) and not tok[0].isdigit() and is_word_char(tok[0]) and tok not in KEYWORDS


def is_literal(tok):
    # A number in the program, such as 42 or 2.5
    return tok[0].isascii() and tok[0].isdigit()


def tokenize(text, line_number):
    text = unicodedata.normalize("NFC", text)
    tokens = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch == "#":
            break                                   # a comment: ignore the rest of the line
        elif ch.isspace():
            i += 1
        elif ch.isascii() and ch.isdigit():
            start = i
            while i < len(text) and text[i].isascii() and text[i].isdigit():
                i += 1
            if i + 1 < len(text) and text[i] == "." and text[i + 1].isascii() and text[i + 1].isdigit():
                i += 1                              # a decimal part, for example 2.5
                while i < len(text) and text[i].isascii() and text[i].isdigit():
                    i += 1
            tokens.append(text[start:i])            # for example 42 or 2.5
        elif is_word_char(ch):
            start = i
            while i < len(text) and is_word_char(text[i]):
                i += 1
            tokens.append(text[start:i])            # for example total or जोड़ो
        elif ch in SINGLE_SYMBOLS:
            two = text[i:i + 2]
            if two in TWO_SYMBOLS:                  # for example == or //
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


HINDI_HYPHEN_FIXES = {
    "chhota-barabar": "chhota barabar",
    "bada-barabar": "bada barabar",
    "barabar-nahi": "barabar nahi",
}


def fix_hyphens(text):
    for old, new in HINDI_HYPHEN_FIXES.items():
        text = text.replace(old, new)
    return text


def translate(text, line_number):
    tokens = tokenize(fix_hyphens(text), line_number)
    if not tokens:
        return []
    # "3 baar print(x)" becomes repeat 3 print ( x )
    if len(tokens) >= 2 and is_number(tokens[0]) and nfc_lower(tokens[1]) == "baar":
        return ["repeat", tokens[0]] + translate_statement(tokens[2:])
    return translate_statement(tokens)


# ------------------------------------------------------------
# 5. VALUE HELPERS
# ------------------------------------------------------------

COMPARE = {
    "<": operator.lt,
    ">": operator.gt,
    "<=": operator.le,
    ">=": operator.ge,
    "==": operator.eq,
    "!=": operator.ne,
}


def is_num(value):
    return isinstance(value, (int, float))


def require_number(value, line):
    if not is_num(value):
        raise BoloError(f"line {line}: a list cannot be used in math or comparisons")


def truthy(value, line):
    # Conditions: 0 means false, any other number means true.
    require_number(value, line)
    return value != 0


def checked_index(container, index, line):
    # Makes sure container[index] is a safe spot in the list. Returns the position.
    # line may be None when called from inside a built-in function.
    prefix = f"line {line}: " if line is not None else ""
    if not isinstance(container, list):
        raise BoloError(prefix + "this value is not a list, so it cannot be indexed")
    if not is_num(index):
        raise BoloError(prefix + "a list index must be a number")
    if isinstance(index, float) and not index.is_integer():
        raise BoloError(prefix + f"a list index must be a whole number, not {format_value(index)}")
    i = int(index)
    if i < 0 or i >= len(container):
        raise BoloError(prefix + f"index {i} is out of range (the list has {len(container)} items)")
    return i


def format_value(value):
    # 6.0 is shown as 6, and lists are shown with brackets: [1, 2, 3]
    if isinstance(value, list):
        return "[" + ", ".join(format_value(item) for item in value) + "]"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


# ------------------------------------------------------------
# 6. PARSER (works out the value of an expression)
# ------------------------------------------------------------

class Parser:
    # Grammar, from the lowest priority to the highest:
    #   logic_or   := logic_and ('or' logic_and)*
    #   logic_and  := logic_not ('and' logic_not)*
    #   logic_not  := 'not' logic_not | comparison
    #   comparison := arith (COMPARE_OP arith)?
    #   arith      := term (('+' | '-') term)*
    #   term       := unary (('*' | '/' | '//') unary)*
    #   unary      := '-' unary | postfix
    #   postfix    := primary ('[' logic_or ']')*
    #   primary    := NUMBER | NAME | NAME '(' args ')' | '(' logic_or ')' | '[' items ']'

    def __init__(self, tokens, runner, line_number):
        self.tokens = tokens
        self.pos = 0
        self.runner = runner          # gives access to variables, functions and actions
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

    def logic_or(self):
        value = self.logic_and()
        while self.peek() == "or":
            self.take()
            right = self.logic_and()
            value = 1 if (truthy(value, self.line) or truthy(right, self.line)) else 0
        return value

    def logic_and(self):
        value = self.logic_not()
        while self.peek() == "and":
            self.take()
            right = self.logic_not()
            value = 1 if (truthy(value, self.line) and truthy(right, self.line)) else 0
        return value

    def logic_not(self):
        if self.peek() == "not":
            self.take()
            return 0 if truthy(self.logic_not(), self.line) else 1
        return self.comparison()

    def comparison(self):
        left = self.arith()
        if self.peek() in COMPARE:
            op = self.take()
            right = self.arith()
            require_number(left, self.line)
            require_number(right, self.line)
            return 1 if COMPARE[op](left, right) else 0   # 1 means true, 0 means false
        return left

    def arith(self):
        value = self.term()
        while self.peek() in ("+", "-"):
            op = self.take()
            right = self.term()
            require_number(value, self.line)
            require_number(right, self.line)
            value = value + right if op == "+" else value - right
        return value

    def term(self):
        value = self.unary()
        while self.peek() in ("*", "/", "//"):
            op = self.take()
            right = self.unary()
            require_number(value, self.line)
            require_number(right, self.line)
            if op == "*":
                value = value * right
            else:
                if right == 0:
                    raise BoloError(f"line {self.line}: cannot divide by zero")
                value = value / right if op == "/" else value // right
        return value

    def unary(self):
        if self.peek() == "-":
            self.take()
            value = self.unary()
            require_number(value, self.line)
            return -value
        return self.postfix()

    def postfix(self):
        value = self.primary()
        while self.peek() == "[":                  # list indexing: items[2], grid[i][j]
            self.take()
            index = self.logic_or()
            self.expect("]")
            value = value[checked_index(value, index, self.line)]
        return value

    def primary(self):
        tok = self.take()
        if is_literal(tok):
            return float(tok) if "." in tok else int(tok)
        if tok == "(":
            value = self.logic_or()
            self.expect(")")
            return value
        if tok == "[":
            return self.list_literal()
        if tok in ALL_SYMBOLS or tok in KEYWORDS:
            raise BoloError(f"line {self.line}: '{tok}' is not allowed here")
        if self.peek() == "(":
            return self.call(tok)
        if tok not in self.runner.scope:
            raise BoloError(f"line {self.line}: '{tok}' is not set yet (use maan lo or let first)")
        return self.runner.scope[tok]

    def list_literal(self):
        # Reads items like 1, 2, 3 and the closing ]. The opening [ is already taken.
        items = []
        if self.peek() == "]":
            self.take()
            return items
        while True:
            items.append(self.logic_or())
            if len(items) > MAX_LIST_LEN:
                raise BoloError(f"line {self.line}: a list can have at most {MAX_LIST_LEN} items")
            if self.peek() == ",":
                self.take()
            else:
                self.expect("]")
                return items

    def call(self, name):
        # SAFETY GATE: only built-in functions and functions written in this program can run
        if name not in self.runner.actions and name not in self.runner.functions:
            raise BoloError(f"line {self.line}: '{name}' is not a known or allowed function")
        self.expect("(")
        args = []
        if self.peek() != ")":
            args.append(self.logic_or())
            while self.peek() == ",":
                self.take()
                args.append(self.logic_or())
        self.expect(")")
        if name in self.runner.functions:
            return self.runner.call_function(name, args, self.line)
        try:
            return self.runner.actions[name](*args)
        except Exception as error:
            raise BoloError(f"line {self.line}: '{name}' failed: {error}")


# ------------------------------------------------------------
# 7. RUNNER (reads the program and runs it)
# ------------------------------------------------------------

class Runner:
    def __init__(self, actions, max_steps=MAX_STEPS):
        self.actions = actions        # only the functions the host allowed
        self.functions = {}           # functions written in the program: name -> (params, body, line)
        self.globals = {}             # variables of the main program
        self.scope = self.globals     # the variables that can be seen right now
        self.max_steps = max_steps
        self.steps = 0
        self.depth = 0                # how many functions are running right now

    def run(self, source):
        # First read the whole program into a structure, then run it.
        sys.setrecursionlimit(max(sys.getrecursionlimit(), 10_000))
        lines = []
        for number, text in enumerate(source.splitlines(), start=1):
            tokens = translate(text, number)
            if tokens:
                lines.append((number, tokens))
        program, _, _ = self.parse_block(lines, 0, None, "top")
        try:
            self.execute(program)
        except Signal as signal:
            raise BoloError(misplaced_message(signal))

    # ----- reading the program -----

    def parse_block(self, lines, pos, opened_at, kind):
        # kind says what kind of block we are in: "top", "repeat", "while", "for", "if", "else", "func".
        # Returns (body, else_body, next position).
        body = []
        while pos < len(lines):
            number, tokens = lines[pos]
            pos += 1
            head = tokens[0]

            if head == "end":
                if opened_at is None:
                    raise BoloError(f"line {number}: 'khatam' or 'end' has no matching block")
                return body, None, pos

            if head == "else":
                if kind != "if":
                    raise BoloError(f"line {number}: 'warna' (else) must come inside an 'agar' (if) block")
                else_body, _, pos = self.parse_block(lines, pos, number, "else")
                return body, else_body, pos

            if head == "repeat" and len(tokens) == 2 and is_number(tokens[1]):
                inner, _, pos = self.parse_block(lines, pos, number, "repeat")
                body.append(("repeat", number, int(tokens[1]), inner))

            elif head == "while":
                if len(tokens) < 2:
                    raise BoloError(f"line {number}: write it like this: while condition")
                inner, _, pos = self.parse_block(lines, pos, number, "while")
                body.append(("while", number, tokens[1:], inner))

            elif head == "for":
                var, iterable = self.parse_for_header(tokens, number)
                inner, _, pos = self.parse_block(lines, pos, number, "for")
                body.append(("for", number, var, iterable, inner))

            elif head == "if":
                if len(tokens) < 2:
                    raise BoloError(f"line {number}: write it like this: if condition")
                inner, else_body, pos = self.parse_block(lines, pos, number, "if")
                body.append(("if", number, tokens[1:], inner, else_body))

            elif head == "func":
                if kind != "top":
                    raise BoloError(f"line {number}: a function can only be defined at the top level")
                name, params = self.parse_func_header(tokens, number)
                inner, _, pos = self.parse_block(lines, pos, number, "func")
                self.functions[name] = (params, inner, number)

            else:
                body.append(("line", number, tokens))

        if opened_at is not None:
            raise BoloError(f"line {opened_at}: this block has no 'khatam' or 'end'")
        return body, None, pos

    def parse_for_header(self, tokens, number):
        # shape: for item in list
        if len(tokens) < 4 or tokens[2] != "in" or not is_name(tokens[1]):
            raise BoloError(f"line {number}: write it like this: for item in list")
        return tokens[1], tokens[3:]

    def parse_func_header(self, tokens, number):
        # shape: func name(a, b)
        if len(tokens) < 4 or not is_name(tokens[1]) or tokens[2] != "(" or tokens[-1] != ")":
            raise BoloError(f"line {number}: write it like this: func name(a, b)")
        name = tokens[1]
        inside = tokens[3:-1]
        params = []
        if inside:
            if len(inside) % 2 == 0:
                raise BoloError(f"line {number}: parameters must be names separated by commas")
            params = inside[0::2]
            separators = inside[1::2]
            if any(sep != "," for sep in separators) or not all(is_name(p) for p in params):
                raise BoloError(f"line {number}: parameters must be names separated by commas")
            if len(set(params)) != len(params):
                raise BoloError(f"line {number}: the same parameter name is used twice")
        if name in self.actions or name in self.functions:
            raise BoloError(f"line {number}: '{name}' is already used by a built-in or another function")
        return name, params

    # ----- running the program -----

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
                    if self.run_loop_round(inner):
                        break

            elif kind == "while":
                _, number, condition, inner = item
                while truthy(self.evaluate(condition, number), number):
                    self.count_step(number)
                    if self.run_loop_round(inner):
                        break

            elif kind == "for":
                _, number, var, iterable, inner = item
                values = self.evaluate(iterable, number)
                if not isinstance(values, list):
                    raise BoloError(f"line {number}: 'for' needs a list after 'in'")
                for value in list(values):
                    self.count_step(number)
                    self.scope[var] = value
                    if self.run_loop_round(inner):
                        break

            elif kind == "if":
                _, number, condition, inner, else_body = item
                self.count_step(number)
                if truthy(self.evaluate(condition, number), number):
                    self.execute(inner)
                elif else_body is not None:
                    self.execute(else_body)

    def run_loop_round(self, inner):
        # Runs one round of a loop. Returns True if the loop should stop (break).
        try:
            self.execute(inner)
        except Signal as signal:
            if signal.kind == "continue":
                return False
            if signal.kind == "break":
                return True
            raise                                  # return: let the function handle it
        return False

    def count_step(self, number):
        self.steps += 1
        if self.steps > self.max_steps:
            raise BoloError(f"line {number}: too many steps (the limit is {self.max_steps})")

    def run_tokens(self, tokens, number):
        self.count_step(number)
        head = tokens[0]
        if head == "let" or "=" in tokens:
            self.assign(tokens, number)
        elif head == "repeat":
            self.repeat_statement(tokens, number)     # one-line loop: repeat 3 print(x)
        elif head == "return":
            if len(tokens) < 2:
                raise BoloError(f"line {number}: write it like this: return value")
            raise Signal("return", number, self.evaluate(tokens[1:], number))
        elif head in ("break", "continue"):
            if len(tokens) != 1:
                raise BoloError(f"line {number}: '{head}' must stand alone on its line")
            raise Signal(head, number)
        else:
            self.evaluate(tokens, number)

    def repeat_statement(self, tokens, number):
        # shape: repeat 3 print(x)
        if len(tokens) < 3 or not is_number(tokens[1]):
            raise BoloError(f"line {number}: write it like this: repeat 3 print(x)")
        for _ in range(int(tokens[1])):
            self.run_tokens(tokens[2:], number)

    def assign(self, tokens, number):
        # shapes: let name = value   |   name = value   |   let name[i] = value   |   name[i] = value
        creating = tokens[0] == "let"
        target_tokens = tokens[1:] if creating else tokens
        if "=" not in target_tokens:
            raise BoloError(f"line {number}: write it like this: let name = value")
        eq = target_tokens.index("=")
        value_tokens = target_tokens[eq + 1:]
        if not value_tokens:
            raise BoloError(f"line {number}: there is no value after '='")

        name, index_groups = self.parse_target(target_tokens[:eq], number)
        value = self.evaluate(value_tokens, number)
        if is_num(value) and abs(value) > MAX_NUMBER:
            raise BoloError(f"line {number}: that number is too big")

        if not index_groups:
            if not creating and name not in self.scope:
                raise BoloError(f"line {number}: '{name}' is not set yet (use let to create it)")
            self.scope[name] = value
            return

        if name not in self.scope:
            raise BoloError(f"line {number}: '{name}' is not set yet (use let to create it)")
        container = self.scope[name]
        for group in index_groups[:-1]:
            container = container[checked_index(container, self.evaluate(group, number), number)]
        last = self.evaluate(index_groups[-1], number)
        container[checked_index(container, last, number)] = value

    def parse_target(self, tokens, number):
        # Splits "grid[i][j]" into the name "grid" and the index groups [i] and [j].
        if not tokens or not is_name(tokens[0]):
            raise BoloError(f"line {number}: this part cannot be set; use a variable name")
        name = tokens[0]
        groups = []
        i = 1
        while i < len(tokens):
            if tokens[i] != "[":
                raise BoloError(f"line {number}: write it like this: name = value or name[index] = value")
            depth = 0
            end = None
            for k in range(i, len(tokens)):
                if tokens[k] == "[":
                    depth += 1
                elif tokens[k] == "]":
                    depth -= 1
                    if depth == 0:
                        end = k
                        break
            if end is None:
                raise BoloError(f"line {number}: a '[' is missing its ']'")
            groups.append(tokens[i + 1:end])
            i = end + 1
        return name, groups

    def call_function(self, name, args, line):
        # Runs a function written in the program. It gets its own variables.
        params, body, _ = self.functions[name]
        if len(args) != len(params):
            raise BoloError(f"line {line}: '{name}' needs {len(params)} value(s), but got {len(args)}")
        if self.depth >= MAX_CALL_DEPTH:
            raise BoloError(f"line {line}: '{name}' is called too deeply (the limit is {MAX_CALL_DEPTH})")
        self.count_step(line)

        saved_scope = self.scope
        self.scope = dict(zip(params, args))       # only the parameters are visible inside
        self.depth += 1
        try:
            self.execute(body)
        except Signal as signal:
            if signal.kind == "return":
                return signal.value
            raise BoloError(misplaced_message(signal))
        except RecursionError:
            raise BoloError(f"line {line}: '{name}' is called too deeply")
        finally:
            self.scope = saved_scope
            self.depth -= 1
        return 0                                    # no wapas (return) means the answer is 0

    def evaluate(self, tokens, number):
        parser = Parser(tokens, self, number)
        value = parser.logic_or()
        if parser.peek() is not None:
            raise BoloError(f"line {number}: '{parser.peek()}' was not understood")
        return value


# ------------------------------------------------------------
# 8. ALLOWED ACTIONS (the host decides what programs can do)
# ------------------------------------------------------------

def need_args(args, count, name):
    if len(args) != count:
        raise ValueError(f"{name} needs {count} value(s)")


def need_numbers(args, name):
    for value in args:
        if not is_num(value):
            raise ValueError(f"{name} works only with numbers")


def need_list(value, name):
    if not isinstance(value, list):
        raise ValueError(f"{name} needs a list as its first value")
    return value


def action_print(*args):
    need_args(args, 1, "print")
    print(format_value(args[0]))
    return args[0]


def action_add(*args):
    need_args(args, 2, "add")
    need_numbers(args, "add")
    return args[0] + args[1]


def action_max(*args):
    need_args(args, 2, "max")
    need_numbers(args, "max")
    return max(args[0], args[1])


def action_min(*args):
    need_args(args, 2, "min")
    need_numbers(args, "min")
    return min(args[0], args[1])


def action_square(*args):
    need_args(args, 1, "square")
    need_numbers(args, "square")
    return args[0] * args[0]


def action_len(*args):
    need_args(args, 1, "len")
    return len(need_list(args[0], "len"))


def action_push(*args):
    need_args(args, 2, "push")
    items = need_list(args[0], "push")
    if len(items) >= MAX_LIST_LEN:
        raise ValueError(f"the list is full (limit {MAX_LIST_LEN} items)")
    items.append(args[1])
    return items


def action_pop(*args):
    need_args(args, 1, "pop")
    items = need_list(args[0], "pop")
    if not items:
        raise ValueError("cannot pop from an empty list")
    return items.pop()


def action_swap(*args):
    need_args(args, 3, "swap")
    items = need_list(args[0], "swap")
    i = checked_index(items, args[1], None)
    j = checked_index(items, args[2], None)
    items[i], items[j] = items[j], items[i]
    return 0


def action_range(*args):
    if len(args) not in (1, 2):
        raise ValueError("range needs 1 or 2 values, like range(5) or range(2, 6)")
    need_numbers(args, "range")
    for value in args:
        if isinstance(value, float) and not value.is_integer():
            raise ValueError("range needs whole numbers")
    start, stop = (0, args[0]) if len(args) == 1 else (args[0], args[1])
    start, stop = int(start), int(stop)
    if stop - start > MAX_LIST_LEN:
        raise ValueError(f"range is too big (limit {MAX_LIST_LEN} items)")
    return list(range(start, stop))


# To add a new built-in function, write an action_ function above and add one line here.
ALLOWED_ACTIONS = {
    "print": action_print,
    "add": action_add,
    "max": action_max,
    "min": action_min,
    "square": action_square,
    "len": action_len,
    "push": action_push,
    "pop": action_pop,
    "swap": action_swap,
    "range": action_range,
}


# ------------------------------------------------------------
# 9. START: run a .sl file from the terminal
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
