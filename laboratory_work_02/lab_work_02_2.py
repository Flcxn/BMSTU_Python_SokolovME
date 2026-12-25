"""Лабораторная работа № 2, задание 2 (Вариант 21).

Проверка попадания точки (x, y) в заштрихованную область:
    - I и III четверти: четверти круга радиуса R с центром в (0, 0);
    - II и IV четверти: квадраты со стороной R.
Точки на границе принадлежат области.
"""


def is_in_region(x: float, y: float, radius: float) -> bool:
    """Возвращает True, если точка (x, y) попадает в область для заданного R."""
    in_q1_q3 = (x * y >= 0.0) and (x ** 2 + y ** 2 <= radius ** 2)
    in_q2_q4 = (x * y <= 0.0) and (abs(x) <= radius) and (abs(y) <= radius)
    return in_q1_q3 or in_q2_q4


def main() -> None:
    """Считывает радиус R и координаты (x, y), выводит результат проверки."""
    radius = float(input("Введите радиус R (> 0): "))
    if radius <= 0.0:
        print("Ошибка: радиус R должен быть положительным числом.")
        return

    x = float(input("Введите координату X = "))
    y = float(input("Введите координату Y = "))
    status = "попадает" if is_in_region(x, y, radius) else "не попадает"
    print(f"Точка X = {x:.2f} Y = {y:.2f} {status} в область (R = {radius:.2f}).")


if __name__ == "__main__":
    main()
