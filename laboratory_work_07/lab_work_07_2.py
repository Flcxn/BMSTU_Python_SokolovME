"""Лабораторная работа № 7, задание 2 (Вариант 21).

Визуализация области из ЛР № 3 (задание 2) методом Монте-Карло (10 000 точек)
в модуле turtle с оценкой площади фигуры и относительной погрешности в процентах.
Точная площадь области: S = (2 + pi / 2) * R^2.
"""

from math import pi
from random import uniform
import turtle as tr


def is_in_region(x: float, y: float, radius: float) -> bool:
    """Проверяет попадание точки (x, y) в область варианта 21."""
    in_q1_q3 = (x * y >= 0.0) and (x ** 2 + y ** 2 <= radius ** 2)
    in_q2_q4 = (x * y <= 0.0) and (abs(x) <= radius) and (abs(y) <= radius)
    return in_q1_q3 or in_q2_q4


def setup_square_window(bound: float, title: str) -> None:
    """Настраивает квадратное окно turtle адаптивно под разрешение экрана."""
    screen = tr.Screen()
    root = screen.getcanvas().winfo_toplevel()
    side = int(min(root.winfo_screenwidth(), root.winfo_screenheight()) * 0.72)
    tr.setup(width=side, height=side)
    tr.reset()
    tr.setworldcoordinates(-bound, -bound, bound, bound)
    tr.title(title)
    tr.hideturtle()
    tr.tracer(0, 0)


def draw_axes(radius: float, bound: float) -> None:
    """Отрисовывает координатные оси, метки -R и R и стрелки."""
    tr.color("navy")
    tr.width(2)
    # Ось X
    tr.up()
    tr.goto(-bound * 0.92, 0.0)
    tr.down()
    tr.goto(bound * 0.92, 0.0)
    tr.goto(bound * 0.87, bound * 0.03)
    tr.up()
    tr.goto(bound * 0.92, 0.0)
    tr.down()
    tr.goto(bound * 0.87, -bound * 0.03)
    # Ось Y
    tr.up()
    tr.goto(0.0, -bound * 0.92)
    tr.down()
    tr.goto(0.0, bound * 0.92)
    tr.goto(-bound * 0.03, bound * 0.87)
    tr.up()
    tr.goto(0.0, bound * 0.92)
    tr.down()
    tr.goto(bound * 0.03, bound * 0.87)
    tr.up()

    tr.goto(bound * 0.88, bound * 0.05)
    tr.write("X", font=("Arial", 12, "bold"))
    tr.goto(bound * 0.05, bound * 0.87)
    tr.write("Y", font=("Arial", 12, "bold"))

    for val, lbl in [(-radius, f"-R ({-radius:g})"), (radius, f"R ({radius:g})")]:
        tr.goto(val, -bound * 0.08)
        tr.write(lbl, align="center", font=("Arial", 10, "normal"))
        tr.goto(bound * 0.04, val)
        tr.write(lbl, align="left", font=("Arial", 10, "normal"))


def main() -> None:
    """Выполняет моделирование методом Монте-Карло и выводит оценку площади."""
    radius = float(input("Введите радиус R (> 0, например 2): "))
    if radius <= 0.0:
        print("Ошибка: радиус R должен быть положительным числом.")
        return

    n_total = 10000
    bound = radius * 1.35
    setup_square_window(bound, f"ЛР № 7, задание 2 — Метод Монте-Карло (R = {radius:g})")

    n_hit = 0
    tr.up()
    for _ in range(n_total):
        x = uniform(-radius, radius)
        y = uniform(-radius, radius)
        tr.goto(x, y)
        if is_in_region(x, y, radius):
            tr.dot(4, "forestgreen")
            n_hit += 1
        else:
            tr.dot(4, "lightskyblue")

    draw_axes(radius, bound)

    s_rect = (2.0 * radius) ** 2
    s_mc = s_rect * (n_hit / n_total)
    s_exact = (2.0 + pi / 2.0) * (radius ** 2)
    rel_err = abs(s_mc - s_exact) / s_exact * 100.0

    info = (
        f"N = {n_total}, Nf = {n_hit} | "
        f"S_мк = {s_mc:.4f}, S_точн = {s_exact:.4f}, Погрешность = {rel_err:.2f}%"
    )
    tr.color("black")
    tr.goto(-bound * 0.92, bound * 0.90)
    tr.write(info, font=("Arial", 10, "bold"))
    print(info)

    tr.update()
    tr.mainloop()


if __name__ == "__main__":
    main()
