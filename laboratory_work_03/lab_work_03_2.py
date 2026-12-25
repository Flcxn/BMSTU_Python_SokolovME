"""Лабораторная работа № 3, задание 2 (Вариант 21).

Серия из 10 случайных выстрелов по мишени из ЛР № 2 (задание 2).
"""

from random import uniform


def is_in_region(x: float, y: float, radius: float) -> bool:
    """Проверяет попадание точки (x, y) в заштрихованную область варианта 21."""
    in_q1_q3 = (x * y >= 0.0) and (x ** 2 + y ** 2 <= radius ** 2)
    in_q2_q4 = (x * y <= 0.0) and (abs(x) <= radius) and (abs(y) <= radius)
    return in_q1_q3 or in_q2_q4


def main() -> None:
    """Генерирует 10 случайных выстрелов и выводит таблицу попаданий."""
    radius = float(input("Введите радиус R (> 0): "))
    if radius <= 0.0:
        print("Ошибка: радиус R должен быть положительным числом.")
        return

    bound = radius * 1.2
    lines = [
        f"Серия из 10 выстрелов по мишени (R = {radius:.2f}):",
        "+----+---------+---------+-----+",
        "|  № |    X    |    Y    | Res |",
        "+----+---------+---------+-----+",
    ]

    for shot in range(1, 11):
        x = uniform(-bound, bound)
        y = uniform(-bound, bound)
        res = "Yes" if is_in_region(x, y, radius) else "No "
        lines.append(f"| {shot:2d} | {x:7.2f} | {y:7.2f} | {res} |")

    lines.append("+----+---------+---------+-----+")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
