"""Лабораторная работа № 4 (Вариант 21).

Обработка одномерного целочисленного массива без использования встроенных
функций, скрывающих алгоритм (max, sum, sort, sorted):
    1. Поиск максимального элемента массива.
    2. Вычисление суммы остатков от деления элементов на максимальный элемент.
    3. Сортировка массива по возрастанию остатков от деления на максимум.
"""

from random import randint


def create_array(size: int, low: int = -10, high: int = 25) -> list[int]:
    """Формирует одномерный список из size случайных целых чисел."""
    arr: list[int] = []
    for _ in range(size):
        arr.append(randint(low, high))
    return arr


def find_max(arr: list[int]) -> int:
    """Находит максимальный элемент массива перебором."""
    max_val = arr[0]
    for i in range(1, len(arr)):
        if arr[i] > max_val:
            max_val = arr[i]
    return max_val


def sum_remainders(arr: list[int], divisor: int) -> int:
    """Вычисляет сумму остатков от деления элементов массива на divisor."""
    total = 0
    for item in arr:
        total += item % divisor
    return total


def sort_by_remainder(arr: list[int], divisor: int) -> list[int]:
    """Упорядочивает копию массива по возрастанию остатка (сортировка вставками)."""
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
    """Возвращает отформатированное строковое представление массива."""
    return " ".join(f"{val:4d}" for val in arr)


def main() -> None:
    """Запрашивает размер массива и выводит все результаты обработки."""
    n = int(input("Задайте количество элементов в массиве (5 <= N <= 30): "))
    if n < 5:
        n = 5
    elif n > 30:
        n = 30

    arr = create_array(n)
    max_val = find_max(arr)

    lines = [
        f"Исходный массив (N = {n}):",
        format_array(arr),
        f"1. Максимальный элемент массива: {max_val}",
    ]

    if max_val == 0:
        lines.append("2-3. Деление на 0 невозможно (максимальный элемент равен 0).")
    else:
        rem_sum = sum_remainders(arr, max_val)
        sorted_arr = sort_by_remainder(arr, max_val)
        remainders = [val % max_val for val in sorted_arr]
        lines.extend([
            f"2. Сумма остатков от деления на {max_val}: {rem_sum}",
            "3. Массив, упорядоченный по возрастанию остатков:",
            format_array(sorted_arr),
            "   Соответствующие остатки:",
            format_array(remainders),
        ])

    print("\n".join(lines))


if __name__ == "__main__":
    main()
