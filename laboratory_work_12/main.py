"""main.py — точка входа: демонстрация, сравнительные замеры и REPL (ЛР № 12)."""

from time import perf_counter

from compiler import Compiler
from disasm import disasm
from lexer_parser import eval_program, parse, tokenize
from vm import run


def run_benchmark(iterations: int = 5000, repeats: int = 3) -> None:
    """Сравнивает время исполнения 3 исполнителей: CPython, AST-интерпретатор и ВМ."""
    source = (
        f"s = 0; i = 0; "
        f"while i < {iterations} {{ s = s + i * 2 - 1; i = i + 1; }}"
    )
    stmts = parse(tokenize(source))
    compiler = Compiler()
    compiler.compile_program(stmts)

    def cpython_fn() -> int:
        s = 0
        i = 0
        while i < iterations:
            s = s + i * 2 - 1
            i = i + 1
        return s

    times_py: list[float] = []
    times_ast: list[float] = []
    times_vm: list[float] = []

    for _ in range(repeats):
        t0 = perf_counter()
        cpython_fn()
        times_py.append((perf_counter() - t0) * 1000.0)

        t0 = perf_counter()
        eval_program(stmts)
        times_ast.append((perf_counter() - t0) * 1000.0)

        t0 = perf_counter()
        run(compiler)
        times_vm.append((perf_counter() - t0) * 1000.0)

    avg_py = sum(times_py) / repeats
    avg_ast = sum(times_ast) / repeats
    avg_vm = sum(times_vm) / repeats
    print(f"\nЗамеры производительности (цикл {iterations} итераций, среднее по {repeats} запускам):")
    print(f"  CPython напрямую:      {avg_py:8.3f} мс")
    print(f"  Интерпретатор AST:     {avg_ast:8.3f} мс")
    print(f"  Стековая ВМ (байткод): {avg_vm:8.3f} мс (ускорение vs AST: {avg_ast / avg_vm:.2f}x)")


def run_repl() -> None:
    """Интерактивный цикл REPL: ввод -> парсинг -> компиляция -> исполнение на ВМ."""
    print("\nREPL стековой ВМ (введите 'exit' для выхода):")
    while True:
        try:
            line = input(">>> ").strip()
        except EOFError:
            break
        if not line or line.lower() in ("exit", "quit"):
            break
        try:
            stmts = parse(tokenize(line))
            comp = Compiler()
            comp.compile_program(stmts)
            run(comp)
        except Exception as err:
            print(f"Ошибка: {err}")


def main() -> None:
    """Демонстрирует эталонный листинг, вариант 21 (try/except) и бенчмарк."""
    print("=== 1. Эталонный пример: x = 3; print(x * x + 1) ===")
    src_ref = "x = 3; print(x * x + 1)"
    comp_ref = Compiler()
    comp_ref.compile_program(parse(tokenize(src_ref)))
    print(disasm(comp_ref))
    print("Вывод ВМ:")
    run(comp_ref)

    print("\n=== 2. Вариант 21: try / except на стековой ВМ ===")
    src_try = (
        "try { a = 10 / 0; print(a); } except err { print(err); } "
        "try { raise 404; } except code { print(code); }"
    )
    comp_try = Compiler()
    comp_try.compile_program(parse(tokenize(src_try)))
    print(disasm(comp_try))
    print("Вывод ВМ:")
    run(comp_try)

    run_benchmark()


if __name__ == "__main__":
    main()
