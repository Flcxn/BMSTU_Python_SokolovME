"""Лабораторная работа № 5 (Вариант 21).

Обработка целочисленной квадратной матрицы на чистом Python (вложенные списки)
с декомпозицией на функции, без глобальных переменных и скрывающих алгоритм
встроенных функций:
    1. Сумма элементов в строках, не содержащих отрицательных элементов.
    2. Минимум среди сумм элементов диагоналей, параллельных главной диагонали.
"""

from random import randint


def create_matrix(size: int, low: int = -3, high: int = 12) -> list[list[int]]:
    """Генерирует квадратную матрицу size x size из случайных целых чисел."""
    matrix: list[list[int]] = []
    for _ in range(size):
        row: list[int] = []
        for _ in range(size):
            row.append(randint(low, high))
        matrix.append(row)
    return matrix


def format_matrix(matrix: list[list[int]]) -> str:
    """Форматирует двумерную матрицу в выровненную таблицу."""
    rows: list[str] = []
    for row in matrix:
        rows.append(" ".join(f"{val:4d}" for val in row))
    return "\n".join(rows)


def sum_non_negative_rows(matrix: list[list[int]]) -> tuple[list[tuple[int, int]], int]:
    """Находит суммы элементов в строках без отрицательных чисел.

    Возвращает список пар (номер_строки_с_1, сумма) и общую сумму.
    """
    row_results: list[tuple[int, int]] = []
    total_sum = 0

    for row_idx in range(len(matrix)):
        has_negative = False
        row_sum = 0
        for val in matrix[row_idx]:
            if val < 0:
                has_negative = True
                break
            row_sum += val
        if not has_negative:
            row_results.append((row_idx + 1, row_sum))
            total_sum += row_sum

    return row_results, total_sum


def min_parallel_diagonal_sum(matrix: list[list[int]]) -> tuple[int, list[tuple[int, int]]]:
    """Вычисляет минимум среди сумм диагоналей, параллельных главной (смещение d != 0).

    Возвращает (минимальная_сумма, список пар (смещение_d, сумма_диагонали)).
    """
    size = len(matrix)
    diag_sums: list[tuple[int, int]] = []

    for offset in range(-(size - 1), size):
        if offset == 0:
            continue
        diag_sum = 0
        for row_idx in range(size):
            col_idx = row_idx + offset
            if 0 <= col_idx < size:
                diag_sum += matrix[row_idx][col_idx]
        diag_sums.append((offset, diag_sum))

    min_val = diag_sums[0][1]
    for idx in range(1, len(diag_sums)):
        if diag_sums[idx][1] < min_val:
            min_val = diag_sums[idx][1]

    return min_val, diag_sums


def main() -> None:
    """Запрашивает размер матрицы N, запускает обработку и выводит результаты."""
    size = int(input("Введите размер квадратной матрицы N (2 <= N <= 15): "))
    if size < 2:
        print("Ошибка: для наличия параллельных диагоналей требуется N >= 2.")
        return
    if size > 15:
        size = 15

    matrix = create_matrix(size)
    row_sums, total_non_neg = sum_non_negative_rows(matrix)
    min_diag, all_diags = min_parallel_diagonal_sum(matrix)

    lines = [
        f"Исходная матрица ({size} x {size}):",
        format_matrix(matrix),
        "",
        "1. Строки без отрицательных элементов:",
    ]

    if not row_sums:
        lines.append("   Таких строк в матрице нет (сумма = 0).")
    else:
        for row_num, r_sum in row_sums:
            lines.append(f"   Строка {row_num}: сумма = {r_sum}")
        lines.append(f"   Общая сумма по строкам без отрицательных элементов: {total_non_neg}")

    lines.append("2. Суммы диагоналей, параллельных главной (смещение d = j - i):")
    for offset, d_sum in all_diags:
        lines.append(f"   d = {offset:+d}: сумма = {d_sum}")
    lines.append(f"   Минимум среди сумм параллельных диагоналей: {min_diag}")

    print("\n".join(lines))


if __name__ == "__main__":
    main()
