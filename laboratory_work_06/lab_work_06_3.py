"""Лабораторная работа № 6, задание 3 (Вариант 21).

Файловая версия ЛР № 5: чтение квадратной целочисленной матрицы из файла
input_06_3.txt, вычисление суммы элементов строк без отрицательных чисел
и минимума среди сумм параллельных главной диагоналей с записью в output_06_3.txt.
"""

from pathlib import Path


def read_matrix(input_path: Path) -> list[list[int]]:
    """Читает целочисленную матрицу из текстового файла."""
    matrix: list[list[int]] = []
    with input_path.open("r", encoding="utf-8") as fin:
        for line in fin:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            row = [int(tok) for tok in stripped.split()]
            matrix.append(row)
    return matrix


def format_matrix(matrix: list[list[int]]) -> str:
    """Возвращает форматированное табличное представление матрицы."""
    return "\n".join(" ".join(f"{val:4d}" for val in row) for row in matrix)


def sum_non_negative_rows(matrix: list[list[int]]) -> tuple[list[tuple[int, int]], int]:
    """Возвращает суммы строк без отрицательных элементов и общую сумму."""
    results: list[tuple[int, int]] = []
    total = 0
    for r_idx in range(len(matrix)):
        has_neg = False
        r_sum = 0
        for val in matrix[r_idx]:
            if val < 0:
                has_neg = True
                break
            r_sum += val
        if not has_neg:
            results.append((r_idx + 1, r_sum))
            total += r_sum
    return results, total


def min_parallel_diagonal_sum(matrix: list[list[int]]) -> tuple[int, list[tuple[int, int]]]:
    """Вычисляет минимум среди сумм диагоналей, параллельных главной (d != 0)."""
    size = len(matrix)
    diag_sums: list[tuple[int, int]] = []
    for offset in range(-(size - 1), size):
        if offset == 0:
            continue
        d_sum = 0
        for r_idx in range(size):
            c_idx = r_idx + offset
            if 0 <= c_idx < size:
                d_sum += matrix[r_idx][c_idx]
        diag_sums.append((offset, d_sum))

    min_val = diag_sums[0][1]
    for idx in range(1, len(diag_sums)):
        if diag_sums[idx][1] < min_val:
            min_val = diag_sums[idx][1]
    return min_val, diag_sums


def main() -> None:
    """Читает матрицу из файла, выполняет расчёт и записывает отчёт в output_06_3.txt."""
    base_dir = Path(__file__).resolve().parent
    in_file = base_dir / "input_06_3.txt"
    out_file = base_dir / "output_06_3.txt"

    matrix = read_matrix(in_file)
    size = len(matrix)
    if size < 2 or any(len(row) != size for row in matrix):
        out_file.write_text("Ошибка: ожидается квадратная матрица размера >= 2.\n", encoding="utf-8")
        print("Ошибка формата матрицы.")
        return

    row_sums, total_non_neg = sum_non_negative_rows(matrix)
    min_diag, all_diags = min_parallel_diagonal_sum(matrix)

    lines = [
        f"Результаты обработки квадратной матрицы {size}x{size} (Вариант 21)",
        "Исходная матрица:",
        format_matrix(matrix),
        "",
        "1. Строки без отрицательных элементов:",
    ]
    if not row_sums:
        lines.append("   Таких строк нет (сумма = 0).")
    else:
        for row_num, r_sum in row_sums:
            lines.append(f"   Строка {row_num}: сумма = {r_sum}")
        lines.append(f"   Общая сумма: {total_non_neg}")

    lines.append("2. Суммы диагоналей, параллельных главной (d = j - i):")
    for offset, d_sum in all_diags:
        lines.append(f"   d = {offset:+d}: сумма = {d_sum}")
    lines.append(f"   Минимальная сумма параллельной диагонали: {min_diag}")

    out_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Обработка завершена. Результаты записаны в {out_file.name}.")


if __name__ == "__main__":
    main()
