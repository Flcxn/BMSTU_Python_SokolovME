"""lexer.py — ручной посимвольный лексический анализатор языка «Бауманец».

Лабораторная работа № 10, вариант 6 (для № 21 по списку: (21-1) % 15 + 1 = 6):
поддержка многострочных Heredoc-строк в тройных кавычках \"\"\" ... \"\"\".

Стратегия обработки ошибок: накопление всех лексических ошибок файла за один
прогон (метод tokenize() возвращает кортеж (tokens, errors)).
Правило табуляции: символ '\\t' увеличивает номер столбца на TAB_WIDTH = 4.
"""

from tokens import (
    BOOL_LITERALS,
    DOUBLE_OPS,
    KEYWORDS,
    SEPARATORS,
    SINGLE_OPS,
    TAB_WIDTH,
    Token,
)


class LexError(Exception):
    """Лексическая ошибка с точными координатами в исходном тексте."""

    def __init__(self, msg: str, line: int, col: int) -> None:
        super().__init__(msg)
        self.msg = msg
        self.line = line
        self.col = col

    def where(self) -> str:
        """Возвращает координаты ошибки в формате [строка:столбец]."""
        return f"[{self.line}:{self.col}]"

    def __str__(self) -> str:
        return f"строка {self.line}, столбец {self.col}: {self.msg}"


class Lexer:
    """Посимвольный лексический анализатор языка «Бауманец»."""

    def __init__(self, source: str) -> None:
        self.src = source
        self.pos = 0
        self.line = 1
        self.col = 1
        self.errors: list[LexError] = []

    def advance(self) -> str:
        """Считывает текущий символ и обновляет координаты (строка, столбец)."""
        ch = self.src[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.col = 1
        elif ch == "\t":
            self.col += TAB_WIDTH
        else:
            self.col += 1
        return ch

    def peek(self, offset: int = 0) -> str:
        """Возвращает символ на смещении offset от текущей позиции или ''."""
        idx = self.pos + offset
        return self.src[idx] if idx < len(self.src) else ""

    def _record_error(self, msg: str, line: int, col: int) -> None:
        """Регистрирует лексическую ошибку без остановки анализа файла."""
        self.errors.append(LexError(msg, line, col))

    def tokenize(self) -> tuple[list[Token], list[LexError]]:
        """Разбирает исходный текст целиком, возвращая (список токенов, список ошибок)."""
        tokens: list[Token] = []
        self.errors = []

        while self.pos < len(self.src):
            ch = self.peek()
            if ch.isspace():
                self.advance()
            elif ch == "/" and self.peek(1) == "/":
                self.skip_line_comment()
            elif ch == "/" and self.peek(1) == "*":
                self.skip_block_comment()
            elif ch == '"':
                if self.peek(1) == '"' and self.peek(2) == '"':
                    tok = self.read_triple_string()
                else:
                    tok = self.read_string()
                if tok is not None:
                    tokens.append(tok)
            elif ch.isdigit():
                tok = self.read_number()
                if tok is not None:
                    tokens.append(tok)
            elif ch.isalpha() or ch == "_":
                tokens.append(self.read_identifier())
            elif ch in SEPARATORS:
                sep_line, sep_col = self.line, self.col
                tokens.append(Token("SEP", self.advance(), sep_line, sep_col))
            elif ch in SINGLE_OPS or (ch in "&|" and self.peek(1) == ch):
                tokens.append(self.read_operator())
            else:
                err_line, err_col = self.line, self.col
                bad = self.advance()
                self._record_error(f"недопустимый символ {bad!r}", err_line, err_col)

        tokens.append(Token("EOF", "", self.line, self.col))
        return tokens, list(self.errors)

    def skip_line_comment(self) -> None:
        """Пропускает однострочный комментарий // до конца строки."""
        while self.peek() not in ("", "\n"):
            self.advance()

    def skip_block_comment(self) -> None:
        """Пропускает невложенный блочный комментарий /* ... */."""
        start_line, start_col = self.line, self.col
        self.advance()
        self.advance()
        while self.peek() != "":
            if self.peek() == "*" and self.peek(1) == "/":
                self.advance()
                self.advance()
                return
            self.advance()
        self._record_error("незакрытый блочный комментарий", start_line, start_col)

    def read_operator(self) -> Token:
        """Читает двухсимвольный (если возможно) или односимвольный оператор."""
        line, col = self.line, self.col
        first = self.advance()
        pair = first + self.peek()
        if pair in DOUBLE_OPS:
            self.advance()
            return Token("OP", pair, line, col)
        return Token("OP", first, line, col)

    def read_number(self) -> Token | None:
        """Распознаёт десятичные, 16-ричные (0x), двоичные (0b) и вещественные числа."""
        line, col, start = self.line, self.col, self.pos

        if self.peek() == "0" and self.peek(1) in "xXbB":
            prefix = self.advance() + self.advance()
            valid = "0123456789abcdefABCDEF" if prefix.lower() == "0x" else "01"
            if self.peek() == "" or self.peek() not in valid:
                self._record_error(f"ожидаются цифры после {prefix!r}", line, col)
                return None
            while self.peek() != "" and self.peek() in valid:
                self.advance()
            return Token("INT", self.src[start:self.pos], line, col)

        while self.peek().isdigit():
            self.advance()

        is_float = False
        if self.peek() == "." and self.peek(1).isdigit():
            is_float = True
            self.advance()
            while self.peek().isdigit():
                self.advance()

        if self.peek() in "eE":
            is_float = True
            exp_line, exp_col = self.line, self.col
            self.advance()
            if self.peek() in "+-":
                self.advance()
            if not self.peek().isdigit():
                self._record_error("ожидаются цифры в экспоненте", exp_line, exp_col)
                return None
            while self.peek().isdigit():
                self.advance()

        lexeme = self.src[start:self.pos]
        kind = "FLOAT" if is_float else "INT"
        return Token(kind, lexeme, line, col)

    def read_identifier(self) -> Token:
        """Распознаёт идентификатор, ключевое слово или булев литерал."""
        line, col, start = self.line, self.col, self.pos
        while self.peek().isalnum() or self.peek() == "_":
            self.advance()
        lexeme = self.src[start:self.pos]
        if lexeme in KEYWORDS:
            kind = "KW"
        elif lexeme in BOOL_LITERALS:
            kind = "BOOL"
        else:
            kind = "ID"
        return Token(kind, lexeme, line, col)

    def read_string(self) -> Token | None:
        """Распознаёт однострочный строковый литерал в двойных кавычках."""
        start_line, start_col = self.line, self.col
        self.advance()  # открывающая кавычка "
        parts: list[str] = []
        escapes = {"n": "\n", "t": "\t", '"': '"', "\\": "\\"}

        while True:
            ch = self.peek()
            if ch == "":
                self._record_error("строка не закрыта до конца файла", start_line, start_col)
                return None
            if ch == "\n":
                self._record_error("перевод строки внутри строкового литерала", self.line, self.col)
                self.advance()
                return None
            if ch == '"':
                self.advance()
                return Token("STR", "".join(parts), start_line, start_col)
            if ch == "\\":
                esc_line, esc_col = self.line, self.col
                self.advance()
                esc = self.peek()
                if esc in escapes:
                    parts.append(escapes[esc])
                    self.advance()
                else:
                    self._record_error(
                        f"неизвестная escape-последовательность \\{esc}",
                        esc_line,
                        esc_col,
                    )
                    if esc != "" and esc != "\n":
                        self.advance()
            else:
                parts.append(self.advance())

    def read_triple_string(self) -> Token | None:
        """Распознаёт многострочный Heredoc-литерал в тройных кавычках (Вариант 6)."""
        start_line, start_col = self.line, self.col
        self.advance()
        self.advance()
        self.advance()
        parts: list[str] = []

        while True:
            ch = self.peek()
            if ch == "":
                self._record_error(
                    "незакрытая тройная строка до конца файла",
                    start_line,
                    start_col,
                )
                return None
            if ch == '"' and self.peek(1) == '"' and self.peek(2) == '"':
                self.advance()
                self.advance()
                self.advance()
                return Token("HEREDOC", "".join(parts), start_line, start_col)
            parts.append(self.advance())
