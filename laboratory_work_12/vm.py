"""vm.py — стековая виртуальная машина (ЛР № 12, вариант 21).

Исполняет скомпилированный байткод в плоском цикле с указателем инструкции (IP),
явным стеком вычислений, индексным хранилищем переменных и стеком обработчиков
исключений try_stack (вариант 21: TRY/CATCH на ВМ).
"""

from compiler import Compiler

_UNSET = object()


class VMRuntimeError(RuntimeError):
    """Необработанная ошибка времени исполнения в виртуальной машине."""


def run(compiler: Compiler, output: list | None = None) -> list:
    """Исполняет байткод компилятора на стековой ВМ и возвращает хранилище переменных."""
    stack: list = []
    variables: list = [_UNSET] * len(compiler.names)
    try_stack: list[tuple[int, int]] = []  # (handler_ip, saved_stack_depth)
    code = compiler.code
    consts = compiler.consts
    index_to_name = {idx: name for name, idx in compiler.names.items()}
    ip = 0

    def handle_exception(payload) -> int:
        """Передаёт управление ближайшему обработчику except или прерывает ВМ."""
        if not try_stack:
            raise VMRuntimeError(f"Необработанное исключение ВМ: {payload}")
        handler_ip, saved_depth = try_stack.pop()
        del stack[saved_depth:]
        stack.append(payload)
        return handler_ip

    while ip < len(code):
        instr = code[ip]
        ip += 1
        op, arg = instr.op, instr.arg

        if op == "LOAD_CONST":
            stack.append(consts[arg])
        elif op == "LOAD_VAR":
            val = variables[arg]
            if val is _UNSET:
                name = index_to_name.get(arg, f"#{arg}")
                ip = handle_exception(f"NameError: {name}")
                continue
            stack.append(val)
        elif op == "STORE_VAR":
            variables[arg] = stack.pop()
        elif op == "POP":
            stack.pop()
        elif op == "UMINUS":
            stack.append(-stack.pop())
        elif op == "ADD":
            right = stack.pop()
            left = stack.pop()
            stack.append(left + right)
        elif op == "SUB":
            right = stack.pop()
            left = stack.pop()
            stack.append(left - right)
        elif op == "MUL":
            right = stack.pop()
            left = stack.pop()
            stack.append(left * right)
        elif op == "DIV":
            right = stack.pop()
            left = stack.pop()
            if right == 0:
                ip = handle_exception("ZeroDivisionError")
                continue
            stack.append(left / right)
        elif op == "EQ":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left == right))
        elif op == "NE":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left != right))
        elif op == "LT":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left < right))
        elif op == "LE":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left <= right))
        elif op == "GT":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left > right))
        elif op == "GE":
            right = stack.pop()
            left = stack.pop()
            stack.append(int(left >= right))
        elif op == "JUMP_IF_FALSE":
            if not stack.pop():
                ip = arg
        elif op in ("JUMP_FWD", "LOOP"):
            ip = arg
        elif op == "SETUP_TRY":
            try_stack.append((arg, len(stack)))
        elif op == "POP_TRY":
            try_stack.pop()
        elif op == "RAISE":
            payload = stack.pop()
            ip = handle_exception(payload)
        elif op == "PRINT":
            val = stack.pop()
            if output is not None:
                output.append(val)
            else:
                print(val)
        elif op == "HALT":
            if stack:
                raise RuntimeError(
                    f"Нарушение инварианта стека: после HALT в стеке осталось {len(stack)} эл."
                )
            break
        else:
            raise RuntimeError(f"Неизвестная инструкция: {op}")

    return variables
