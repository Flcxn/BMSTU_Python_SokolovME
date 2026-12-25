"""disasm.py — дизассемблер байткода стековой ВМ (ЛР № 12)."""

from compiler import Compiler


def disasm(compiler: Compiler) -> str:
    """Возвращает читаемый листинг инструкций вида 'индекс  OP  аргумент'."""
    lines: list[str] = []
    for index, instr in enumerate(compiler.code):
        arg_str = "" if instr.arg is None else f"  {instr.arg}"
        lines.append(f"{index:2d}  {instr.op:<14}{arg_str}")
    return "\n".join(lines)
