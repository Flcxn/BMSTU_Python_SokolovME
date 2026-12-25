"""Лабораторная работа № 3, задание 1 (Вариант 21).

Табулирование кусочно-заданной функции из ЛР № 2 (задание 1)
на интервале [Xbeg, Xend] с шагом Dx в цикле while.
"""

from math import log, sqrt

EPS = 1e-9


def calc_function(x: float) -> float | None:
    """Вычисляет значение функции y(x) для варианта 21."""
    if -4.0 - EPS <= x <= EPS:
        return sqrt(max(0.0, 4.0 - (x + 2.0) ** 2))
    if EPS < x < 2.0 - EPS:
        return log(x) / x
    if 2.0 - EPS <= x <= 4.0 + EPS:
        return 1.0
    return None


def main() -> None:
    """Запрашивает параметры табулирования и выводит таблицу значений."""
    x_beg = float(input("Введите Xbeg = "))
    x_end = float(input("Введите Xend = "))
    dx = float(input("Введите Dx = "))

    if dx <= 0.0 or x_beg > x_end:
        print("Ошибка: должны выполняться условия Dx > 0 и Xbeg <= Xend.")
        return

    lines = [
        f"Xbeg = {x_beg:7.2f}  Xend = {x_end:7.2f}  Dx = {dx:7.2f}",
        "+---------+----------+",
        "|    X    |    Y     |",
        "+---------+----------+",
    ]

    xt = x_beg
    while xt <= x_end + EPS:
        y = calc_function(xt)
        y_str = f"{y:8.2f}" if y is not None else "   н/о  "
        lines.append(f"| {xt:7.2f} | {y_str} |")
        xt += dx

    lines.append("+---------+----------+")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
