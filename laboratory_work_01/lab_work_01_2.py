"""Лабораторная работа № 1, задание 2 (Вариант 21).

Вычисление значений эквивалентных выражений:
    z1 = (1 + sin(-a)^4 - cos(-a)^4) / cos(a)^2
    z2 = 2 * tan(a)^2
"""

from math import cos, sin, tan

EPS = 1e-12


def calc_z1(a: float) -> float:
    """Вычисляет значение функции z1(a)."""
    cos_a = cos(a)
    if abs(cos_a) < EPS:
        raise ValueError("Аргумент вне ОДЗ: cos(a) = 0.")
    numerator = 1.0 + sin(-a) ** 4 - cos(-a) ** 4
    return numerator / (cos_a ** 2)


def calc_z2(a: float) -> float:
    """Вычисляет значение функции z2(a)."""
    if abs(cos(a)) < EPS:
        raise ValueError("Аргумент вне ОДЗ: cos(a) = 0.")
    return 2.0 * (tan(a) ** 2)


def main() -> None:
    """Запрашивает аргумент a и выводит результаты z1 и z2."""
    try:
        a = float(input("Введите значение аргумента a (в радианах): "))
        z1 = calc_z1(a)
        z2 = calc_z2(a)
        print(f"a = {a:.2f}; z1 = {z1:.4f}; z2 = {z2:.4f}")
    except ValueError as err:
        print(f"Ошибка: {err}")


if __name__ == "__main__":
    main()
