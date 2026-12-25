"""Лабораторная работа № 2, задание 1 (Вариант 21).

Вычисление значения кусочно-заданной функции y = f(x), заданной графиком:
    -4 <= x <= 0:  y = sqrt(4 - (x + 2)^2)
     0 < x < 2:    y = ln(x) / x
     2 <= x <= 4:  y = 1
"""

from math import log, sqrt


def calc_function(x: float) -> float | None:
    """Возвращает значение функции y(x) или None вне области определения."""
    if -4.0 <= x <= 0.0:
        return sqrt(max(0.0, 4.0 - (x + 2.0) ** 2))
    if 0.0 < x < 2.0:
        return log(x) / x
    if 2.0 <= x <= 4.0:
        return 1.0
    return None


def main() -> None:
    """Считывает аргумент x и выводит значение функции y(x)."""
    x = float(input("Введите значение X = "))
    y = calc_function(x)
    if y is None:
        print(f"X = {x:.2f}: функция не определена (область определения [-4, 4]).")
    else:
        print(f"X = {x:.2f} Y = {y:.2f}")


if __name__ == "__main__":
    main()
