"""Лабораторная работа № 7, задание 3 (Вариант 21).

Построение графика гиперболического синуса sh(x), вычисляемого через
ряд Тейлора с точностью 1e-3, средствами модуля turtle.
"""

import turtle as tr

EPS = 1e-3


def calc_sinh_series(x: float, eps: float = EPS) -> float:
    """Вычисляет sh(x) суммированием ряда Тейлора с точностью eps."""
    term = x
    total = term
    n = 0
    while True:
        n += 1
        term *= (x ** 2) / ((2 * n) * (2 * n + 1))
        total += term
        if abs(term) < eps:
            break
    return total


def setup_window(
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    title: str,
) -> None:
    """Адаптивная настройка окна turtle без привязки к разрешению монитора."""
    screen = tr.Screen()
    root = screen.getcanvas().winfo_toplevel()
    max_w = int(root.winfo_screenwidth() * 0.72)
    max_h = int(root.winfo_screenheight() * 0.72)
    tr.setup(width=max_w, height=max_h)
    tr.reset()
    tr.setworldcoordinates(x_bounds[0], y_bounds[0], x_bounds[1], y_bounds[1])
    tr.title(title)
    tr.hideturtle()
    tr.tracer(0, 0)


def draw_axes(x_bounds: tuple[float, float], y_bounds: tuple[float, float]) -> None:
    """Отрисовывает оси координат, деления и стрелки."""
    tr.color("navy")
    tr.width(2)
    # Ось X
    tr.up()
    tr.goto(x_bounds[0], 0.0)
    tr.down()
    tr.goto(x_bounds[1], 0.0)
    tr.goto(x_bounds[1] - 0.12, 0.25)
    tr.up()
    tr.goto(x_bounds[1], 0.0)
    tr.down()
    tr.goto(x_bounds[1] - 0.12, -0.25)
    # Ось Y
    tr.up()
    tr.goto(0.0, y_bounds[0])
    tr.down()
    tr.goto(0.0, y_bounds[1])
    tr.goto(-0.08, y_bounds[1] - 0.35)
    tr.up()
    tr.goto(0.0, y_bounds[1])
    tr.down()
    tr.goto(0.08, y_bounds[1] - 0.35)
    tr.up()

    tr.goto(x_bounds[1] - 0.15, 0.45)
    tr.write("X", font=("Arial", 12, "bold"))
    tr.goto(0.12, y_bounds[1] - 0.5)
    tr.write("Y", font=("Arial", 12, "bold"))

    for xv in range(-2, 3):
        if xv == 0:
            continue
        tr.goto(xv, -0.2)
        tr.down()
        tr.goto(xv, 0.2)
        tr.up()
        tr.goto(xv, -0.75)
        tr.write(str(xv), align="center", font=("Arial", 10, "normal"))

    for yv in range(-6, 7, 2):
        if yv == 0:
            continue
        tr.goto(-0.06, yv)
        tr.down()
        tr.goto(0.06, yv)
        tr.up()
        tr.goto(-0.15, yv - 0.2)
        tr.write(str(yv), align="right", font=("Arial", 10, "normal"))


def draw_series_graph(x_min: float, x_max: float, steps: int = 800) -> None:
    """Строит график функции sh(x) по точкам ряда Тейлора."""
    tr.color("crimson")
    tr.width(3)
    dx = (x_max - x_min) / steps
    tr.up()
    for i in range(steps + 1):
        x = x_min + i * dx
        y = calc_sinh_series(x, EPS)
        tr.goto(x, y)
        if i == 0:
            tr.down()
    tr.up()


def main() -> None:
    """Строит график ряда Тейлора для sh(x) на отрезке [-2.5, 2.5]."""
    x_bounds = (-3.0, 3.0)
    y_bounds = (-7.0, 7.0)
    setup_window(x_bounds, y_bounds, "ЛР № 7, задание 3 — График sh(x) (ряд Тейлора, eps = 1e-3)")

    draw_axes(x_bounds, y_bounds)
    tr.goto(-2.8, 6.2)
    tr.write("Вариант 21: y = sh(x) = sum(x^(2n+1)/(2n+1)!), eps = 1e-3", font=("Arial", 12, "bold"))

    draw_series_graph(-2.5, 2.5)
    tr.update()
    tr.mainloop()


if __name__ == "__main__":
    main()
