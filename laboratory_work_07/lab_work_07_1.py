"""Лабораторная работа № 7, задание 1 (Вариант 21).

Построение графика кусочно-заданной функции из ЛР № 3 (задание 1)
средствами модуля turtle с адаптивным масштабированием под экран:
    -4 <= x <= 0:  y = sqrt(4 - (x + 2)^2)
     0 < x < 2:    y = ln(x) / x
     2 <= x <= 4:  y = 1
"""

from math import log, sqrt
import turtle as tr

Y_MIN_LIMIT = -4.0
Y_MAX_LIMIT = 3.5


def calc_function(x: float) -> float | None:
    """Возвращает значение кусочной функции или None вне ОДЗ / за пределом Y."""
    if -4.0 <= x <= 0.0:
        return sqrt(max(0.0, 4.0 - (x + 2.0) ** 2))
    if 0.0 < x < 2.0:
        val = log(x) / x
        if Y_MIN_LIMIT <= val <= Y_MAX_LIMIT:
            return val
        return None
    if 2.0 <= x <= 4.0:
        return 1.0
    return None


def setup_window(
    x_bounds: tuple[float, float],
    y_bounds: tuple[float, float],
    title: str,
) -> None:
    """Настраивает окно turtle пропорционально области координат и размеру экрана."""
    screen = tr.Screen()
    scr_w = screen.window_width()
    scr_h = screen.window_height()
    root = screen.getcanvas().winfo_toplevel()
    max_w = int(root.winfo_screenwidth() * 0.75)
    max_h = int(root.winfo_screenheight() * 0.75)

    aspect = (x_bounds[1] - x_bounds[0]) / (y_bounds[1] - y_bounds[0])
    win_w = max_w
    win_h = int(win_w / aspect)
    if win_h > max_h:
        win_h = max_h
        win_w = int(win_h * aspect)

    if win_w <= 0 or win_h <= 0:
        win_w, win_h = scr_w, scr_h

    tr.setup(width=win_w, height=win_h)
    tr.reset()
    tr.setworldcoordinates(x_bounds[0], y_bounds[0], x_bounds[1], y_bounds[1])
    tr.title(title)
    tr.hideturtle()
    tr.tracer(0, 0)


def draw_axis(min_val: float, max_val: float, axis: str = "X") -> None:
    """Отрисовывает координатную ось X или Y."""
    tr.up()
    if axis == "X":
        tr.goto(min_val, 0.0)
        tr.down()
        tr.goto(max_val, 0.0)
    else:
        tr.goto(0.0, min_val)
        tr.down()
        tr.goto(0.0, max_val)
    tr.up()


def draw_marks(min_val: int, max_val: int, axis: str = "X") -> None:
    """Наносит засечки и числовые подписи вдоль оси."""
    tick = 0.12
    for val in range(min_val, max_val + 1):
        if val == 0:
            continue
        tr.up()
        if axis == "X":
            tr.goto(val, -tick)
            tr.down()
            tr.goto(val, tick)
            tr.up()
            tr.goto(val, -0.45)
            tr.write(str(val), align="center", font=("Arial", 10, "normal"))
        else:
            tr.goto(-tick, val)
            tr.down()
            tr.goto(tick, val)
            tr.up()
            tr.goto(-0.35, val - 0.12)
            tr.write(str(val), align="right", font=("Arial", 10, "normal"))
    tr.up()


def draw_arrow(max_val: float, axis: str = "X") -> None:
    """Рисует стрелку и обозначение координатной оси."""
    tr.up()
    if axis == "X":
        tr.goto(max_val - 0.25, 0.15)
        tr.down()
        tr.goto(max_val, 0.0)
        tr.goto(max_val - 0.25, -0.15)
        tr.up()
        tr.goto(max_val - 0.15, 0.25)
        tr.write("X", font=("Arial", 12, "bold"))
    else:
        tr.goto(-0.15, max_val - 0.25)
        tr.down()
        tr.goto(0.0, max_val)
        tr.goto(0.15, max_val - 0.25)
        tr.up()
        tr.goto(0.25, max_val - 0.25)
        tr.write("Y", font=("Arial", 12, "bold"))
    tr.up()


def draw_function(x_min: float, x_max: float, steps: int = 1600) -> None:
    """Отрисовывает график кусочной функции с корректной обработкой разрывов."""
    tr.color("darkgreen")
    tr.width(3)
    dx = (x_max - x_min) / steps
    prev_y: float | None = None
    pen_down = False

    for i in range(steps + 1):
        x = x_min + i * dx
        y = calc_function(x)
        if y is None or (prev_y is not None and abs(y - prev_y) > 0.5):
            tr.up()
            pen_down = False
            if y is not None:
                tr.goto(x, y)
                tr.down()
                pen_down = True
        else:
            if not pen_down:
                tr.up()
                tr.goto(x, y)
                tr.down()
                pen_down = True
            else:
                tr.goto(x, y)
        prev_y = y
    tr.up()


def main() -> None:
    """Строит график кусочной функции варианта 21."""
    x_bounds = (-5.0, 5.0)
    y_bounds = (-4.0, 3.5)
    setup_window(x_bounds, y_bounds, "ЛР № 7, задание 1 (Вариант 21)")

    tr.color("navy")
    tr.width(2)
    draw_axis(x_bounds[0], x_bounds[1], "X")
    draw_marks(-4, 4, "X")
    draw_arrow(x_bounds[1], "X")

    draw_axis(y_bounds[0], y_bounds[1], "Y")
    draw_marks(-3, 3, "Y")
    draw_arrow(y_bounds[1], "Y")

    tr.goto(-4.8, 3.0)
    tr.write("Вариант 21: кусочно-заданная функция y = f(x)", font=("Arial", 13, "bold"))

    draw_function(-4.0, 4.0)
    tr.update()
    tr.mainloop()


if __name__ == "__main__":
    main()
