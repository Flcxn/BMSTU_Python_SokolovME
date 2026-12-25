"""Лабораторная работа № 3, задание 3 (Вариант 21).

Табулирование гиперболического синуса sh(x) через разложение в ряд Тейлора:
    sh(x) = sum_{n=0}^{inf} x^(2n+1) / (2n+1)!,  x^2 < inf
с заданной точностью Eps.
"""

EPS_STEP = 1e-9


def calc_sinh_series(x: float, eps: float) -> tuple[float, int]:
    """Вычисляет сумму ряда Тейлора для sh(x) и количество просуммированных членов."""
    term = x
    total = term
    n = 0
    while True:
        n += 1
        term *= (x ** 2) / ((2 * n) * (2 * n + 1))
        total += term
        if abs(term) < eps:
            break
    return total, n + 1


def main() -> None:
    """Запрашивает параметры табулирования и выводит таблицу X, Y, N."""
    x_beg = float(input("Введите Xbeg = "))
    x_end = float(input("Введите Xend = "))
    dx = float(input("Введите Dx = "))
    eps = float(input("Введите Eps = "))

    if dx <= 0.0 or x_beg > x_end or eps <= 0.0:
        print("Ошибка: требуются Dx > 0, Eps > 0 и Xbeg <= Xend.")
        return

    lines = [
        f"Xbeg = {x_beg:6.2f}  Xend = {x_end:6.2f}  Dx = {dx:6.2f}  Eps = {eps:g}",
        "+---------+-----------+-----+",
        "|    X    |     Y     |  N  |",
        "+---------+-----------+-----+",
    ]

    xt = x_beg
    while xt <= x_end + EPS_STEP:
        y_val, count = calc_sinh_series(xt, eps)
        lines.append(f"| {xt:7.2f} | {y_val:9.4f} | {count:3d} |")
        xt += dx

    lines.append("+---------+-----------+-----+")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
