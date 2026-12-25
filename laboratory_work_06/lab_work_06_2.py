"""Лабораторная работа № 6, задание 2 (Вариант 21).

Файловая версия ЛР № 4: чтение одномерного целочисленного массива из файла
input_06_2.txt, вычисление максимума, суммы остатков и ручная сортировка
по возрастанию остатков с записью результатов в output_06_2.txt.
"""

from pathlib import Path


def read_array(input_path: Path) -> list[int]:
    """Считывает целые числа из текстового файла, пропуская комментарии."""
    arr: list[int] = []
    with input_path.open("r", encoding="utf-8") as fin:
        for line in fin:
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            for token in stripped.split():
                arr.append(int(token))
    return arr


def find_max(arr: list[int]) -> int:
    """Находит максимальный элемент массива без встроенной функции max()."""
    max_val = arr[0]
    for i in range(1, len(arr)):
        if arr[i] > max_val:
            max_val = arr[i]
    return max_val


def sum_remainders(arr: list[int], divisor: int) -> int:
    """Вычисляет сумму остатков от деления элементов на divisor."""
    total = 0
    for item in arr:
        total += item % divisor
    return total


def sort_by_remainder(arr: list[int], divisor: int) -> list[int]:
    """Сортирует копию массива вставками по возрастанию остатка."""
    result = arr[:]
    for i in range(1, len(result)):
        key = result[i]
        key_rem = key % divisor
        j = i - 1
        while j >= 0 and (result[j] % divisor) > key_rem:
            result[j + 1] = result[j]
            j -= 1
        result[j + 1] = key
    return result


def format_array(arr: list[int]) -> str:
    """Форматирует целочисленный массив в строку."""
    return " ".join(f"{val:4d}" for val in arr)


def main() -> None:
    """Читает массив из файла, обрабатывает его и сохраняет отчёт в выходной файл."""
    base_dir = Path(__file__).resolve().parent
    in_file = base_dir / "input_06_2.txt"
    out_file = base_dir / "output_06_2.txt"

    arr = read_array(in_file)
    if not arr:
        out_file.write_text("Входной массив пуст.\n", encoding="utf-8")
        print("Входной массив пуст.")
        return

    max_val = find_max(arr)
    lines = [
        "Результаты обработки одномерного массива (Вариант 21)",
        f"Исходный массив (N = {len(arr)}):",
        format_array(arr),
        f"1. Максимальный элемент: {max_val}",
    ]

    if max_val == 0:
        lines.append("2-3. Деление на 0 невозможно.")
    else:
        rem_sum = sum_remainders(arr, max_val)
        sorted_arr = sort_by_remainder(arr, max_val)
        rems = [val % max_val for val in sorted_arr]
        lines.extend([
            f"2. Сумма остатков от деления на {max_val}: {rem_sum}",
            "3. Отсортированный массив по возрастанию остатков:",
            format_array(sorted_arr),
            "   Остатки от деления на максимум:",
            format_array(rems),
        ])

    out_file.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Обработка завершена. Результаты записаны в {out_file.name}.")


if __name__ == "__main__":
    main()
