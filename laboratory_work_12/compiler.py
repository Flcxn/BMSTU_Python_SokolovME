"""compiler.py — компилятор AST в стековый байткод (ЛР № 12, вариант 21).

Поддерживает базовую систему инструкций (пул констант, таблица имён переменных,
однопроходная патчевая схема переходов) и расширение варианта 21:
инструкции SETUP_TRY, POP_TRY, RAISE, POP для конструкции try/except.
"""

from dataclasses import dataclass

from lexer_parser import (
    Assign,
    BinOp,
    If,
    Number,
    Print,
    Raise,
    TryExcept,
    UnaryOp,
    Variable,
    While,
)

BIN_OP_CODES: dict[str, str] = {
    "+": "ADD",
    "-": "SUB",
    "*": "MUL",
    "/": "DIV",
    "==": "EQ",
    "!=": "NE",
    "<": "LT",
    "<=": "LE",
    ">": "GT",
    ">=": "GE",
}


@dataclass
class Instruction:
    """Одна инструкция стекового байткода: код операции и необязательный аргумент."""

    op: str
    arg: int | None = None


class Compiler:
    """Компилирует AST мини-языка в байткод стековой виртуальной машины.

    Контракт компиляции: каждый узел-выражение оставляет ровно одно значение
    на вершине стека вычислений, а каждый оператор оставляет глубину стека неизменной.
    """

    def __init__(self) -> None:
        self.code: list[Instruction] = []
        self.consts: list = []
        self.names: dict[str, int] = {}

    def emit(self, op: str, arg: int | None = None) -> int:
        """Добавляет инструкцию в массив кода и возвращает её индекс (для патчей)."""
        self.code.append(Instruction(op, arg))
        return len(self.code) - 1

    def const_index(self, value) -> int:
        """Возвращает индекс константы в пуле (добавляя её при отсутствии)."""
        for idx, existing in enumerate(self.consts):
            if type(existing) is type(value) and existing == value:
                return idx
        self.consts.append(value)
        return len(self.consts) - 1

    def var_index(self, name: str) -> int:
        """Разрешает имя переменной в целочисленный индекс таблицы переменных."""
        if name not in self.names:
            self.names[name] = len(self.names)
        return self.names[name]

    def compile_expr(self, node) -> None:
        """Компилирует узел выражения (оставляет ровно 1 значение на стеке)."""
        if isinstance(node, Number):
            self.emit("LOAD_CONST", self.const_index(node.value))
        elif isinstance(node, Variable):
            self.emit("LOAD_VAR", self.var_index(node.name))
        elif isinstance(node, UnaryOp):
            self.compile_expr(node.operand)
            if node.op == "-":
                self.emit("UMINUS")
            else:
                raise TypeError(f"Неизвестный унарный оператор: {node.op}")
        elif isinstance(node, BinOp):
            # Левый операнд кладётся ниже правого; ВМ снимает правый первым
            self.compile_expr(node.left)
            self.compile_expr(node.right)
            if node.op not in BIN_OP_CODES:
                raise TypeError(f"Неизвестный бинарный оператор: {node.op}")
            self.emit(BIN_OP_CODES[node.op])
        else:
            raise TypeError(f"Неизвестный узел выражения: {node!r}")

    def compile_stmt(self, node) -> None:
        """Компилирует оператор с патчевой адресацией переходов."""
        if isinstance(node, Assign):
            self.compile_expr(node.expr)
            self.emit("STORE_VAR", self.var_index(node.name))
        elif isinstance(node, Print):
            self.compile_expr(node.expr)
            self.emit("PRINT")
        elif isinstance(node, If):
            self.compile_expr(node.condition)
            patch_false = self.emit("JUMP_IF_FALSE")
            for stmt in node.then_body:
                self.compile_stmt(stmt)
            if node.else_body:
                patch_end = self.emit("JUMP_FWD")
                self.code[patch_false].arg = len(self.code)
                for stmt in node.else_body:
                    self.compile_stmt(stmt)
                self.code[patch_end].arg = len(self.code)
            else:
                self.code[patch_false].arg = len(self.code)
        elif isinstance(node, While):
            loop_start = len(self.code)
            self.compile_expr(node.condition)
            patch_exit = self.emit("JUMP_IF_FALSE")
            for stmt in node.body:
                self.compile_stmt(stmt)
            self.emit("LOOP", loop_start)
            self.code[patch_exit].arg = len(self.code)
        elif isinstance(node, TryExcept):
            # Вариант 21: регистрация обработчика исключений в try_stack ВМ
            patch_catch = self.emit("SETUP_TRY")
            for stmt in node.try_body:
                self.compile_stmt(stmt)
            self.emit("POP_TRY")
            patch_end = self.emit("JUMP_FWD")

            # Точка входа в блок except: на вершине стека лежит значение исключения
            self.code[patch_catch].arg = len(self.code)
            if node.err_var is not None:
                self.emit("STORE_VAR", self.var_index(node.err_var))
            else:
                self.emit("POP")
            for stmt in node.catch_body:
                self.compile_stmt(stmt)
            self.code[patch_end].arg = len(self.code)
        elif isinstance(node, Raise):
            self.compile_expr(node.expr)
            self.emit("RAISE")
        else:
            raise TypeError(f"Неизвестный оператор AST: {node!r}")

    def compile_program(self, stmts: list) -> None:
        """Компилирует список операторов программы и добавляет HALT."""
        for stmt in stmts:
            self.compile_stmt(stmt)
        self.emit("HALT")
