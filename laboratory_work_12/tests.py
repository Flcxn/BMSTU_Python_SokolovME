"""tests.py — модульные и интеграционные тесты компилятора и стековой ВМ (ЛР № 12)."""

import random
import unittest

from compiler import Compiler
from disasm import disasm
from lexer_parser import eval_program, parse, tokenize
from vm import VMRuntimeError, run


def execute_vm(source: str) -> list:
    """Компилирует и исполняет исходный код на стековой ВМ, возвращая вывод."""
    out: list = []
    comp = Compiler()
    comp.compile_program(parse(tokenize(source)))
    run(comp, output=out)
    return out


class TestCompilerAndVM(unittest.TestCase):
    """Тесты компилятора, ВМ, инварианта стека и варианта 21 (try/except)."""

    def test_reference_listing(self) -> None:
        comp = Compiler()
        comp.compile_program(parse(tokenize("x = 3; print(x * x + 1)")))
        expected = [
            ("LOAD_CONST", 0),
            ("STORE_VAR", 0),
            ("LOAD_VAR", 0),
            ("LOAD_VAR", 0),
            ("MUL", None),
            ("LOAD_CONST", 1),
            ("ADD", None),
            ("PRINT", None),
            ("HALT", None),
        ]
        actual = [(ins.op, ins.arg) for ins in comp.code]
        self.assertEqual(actual, expected)
        self.assertIn("LOAD_CONST", disasm(comp))
        self.assertEqual(execute_vm("x = 3; print(x * x + 1)"), [10])

    def test_sub_div_operand_order_and_uminus(self) -> None:
        self.assertEqual(execute_vm("print(10 - 3); print(20 / 4); print(-7 + 2);"), [7, 5.0, -5])

    def test_if_else_and_nested_while_patches(self) -> None:
        src = (
            "s = 0; i = 1; "
            "while i <= 3 { "
            "  j = 1; "
            "  while j <= 2 { "
            "    if i == j { s = s + 10; } else { s = s + 1; } "
            "    j = j + 1; "
            "  } "
            "  i = i + 1; "
            "} "
            "print(s);"
        )
        self.assertEqual(execute_vm(src), [24])

    def test_unhandled_errors(self) -> None:
        with self.assertRaises(VMRuntimeError):
            execute_vm("x = 1 / 0;")
        with self.assertRaises(VMRuntimeError):
            execute_vm("print(unknown_var);")

    def test_stack_invariant_on_halt(self) -> None:
        comp = Compiler()
        comp.emit("LOAD_CONST", comp.const_index(42))
        comp.emit("HALT")
        with self.assertRaises(RuntimeError):
            run(comp)

    def test_variant_21_try_except_zero_division(self) -> None:
        src = "x = 1; try { y = 10 / 0; x = 99; } except e { print(e); x = 2; } print(x);"
        self.assertEqual(execute_vm(src), ["ZeroDivisionError", 2])

    def test_variant_21_try_except_raise_and_nested(self) -> None:
        src = (
            "try { "
            "  try { raise 100; } except inner { print(inner); raise inner + 1; } "
            "} except outer { print(outer); }"
        )
        self.assertEqual(execute_vm(src), [100, 101])

    def test_variant_21_try_without_error(self) -> None:
        src = "try { a = 5 + 7; print(a); } except e { print(-1); } print(99);"
        self.assertEqual(execute_vm(src), [12, 99])

    def test_50_random_programs_ast_vs_vm_equivalence(self) -> None:
        rng = random.Random(2026)
        for _ in range(50):
            a = rng.randint(1, 20)
            b = rng.randint(1, 10)
            c = rng.randint(1, 15)
            limit = rng.randint(2, 6)
            src = (
                f"a = {a}; b = {b}; c = {c}; acc = 0; i = 0; "
                f"while i < {limit} {{ "
                f"  if a - b < c {{ acc = acc + (a * 2 - b); }} "
                f"  else {{ acc = acc + (a - b) / 2; }} "
                f"  i = i + 1; "
                f"}} "
                f"try {{ r = acc / (i - {limit}); print(r); }} except err {{ print(acc); }}"
            )
            stmts = parse(tokenize(src))
            ast_out: list = []
            eval_program(stmts, output=ast_out)

            vm_out: list = []
            comp = Compiler()
            comp.compile_program(stmts)
            run(comp, output=vm_out)
            self.assertEqual(vm_out, ast_out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
