"""Лабораторная работа № 6, задание 1 (Вариант 21).

Файловая версия ЛР № 1 (задание 2): чтение значений аргумента a из текстового
файла input_06_1.txt, вычисление z1(a) и z2(a) и запись таблицы результатов
в файл output_06_1.txt.
"""

from math import cos, sin, tan
from pathlib import Path

EPS = 1e-12


def calc_z1(a: float) -> float:
    """Вычисляет значение функции z1(a)."""
    cos_a = cos(a)
    if abs(cos_a) < EPS:
        raise ValueError("cos(a) = 0")
    return (1.0 + sin(-a) ** 4 - cos(-a) ** 4) / (cos_a ** 2)


def calc_z2(a: float) -> float:
    """Вычисляет значение функции z2(a)."""
    if abs(cos(a)) < EPS:
        raise ValueError("cos(a) = 0")
    return 2.0 * (tan(a) ** 2)


def process_file(input_path: Path, output_path: Path) -> None:
    """Читает аргументы из input_path и сохраняет таблицу результатов в output_path."""
    lines = [
        "Результаты вычисления функций z1(a) и z2(a) (Вариант 21)",
        "+------------+--------------+--------------+",
        "|     a      |      z1      |      z2      |",
        "+------------+--------------+--------------+",
    ]

    with input_path.open("r", encoding="utf-8") as fin:
        for raw_line in fin:
            stripped = raw_line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            a = float(stripped)
            try:
                z1 = calc_z1(a)
                z2 = calc_z2(a)
                lines.append(f"| {a:10.4f} | {z1:12.4f} | {z2:12.4f} |")
            except ValueError:
                lines.append(f"| {a:10.4f} |   вне ОДЗ    |   вне ОДЗ    |")

    lines.append("+------------+--------------+--------------+")
    output_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    """Точка входа программы."""
    base_dir = Path(__file__).resolve().parent
    in_file = base_dir / "input_06_1.txt"
    out_file = base_dir / "output_06_1.txt"
    process_file(in_file, out_file)
    print(f"Обработка завершена. Результаты записаны в {out_file.name}.")


if __name__ == "__main__":
    main()
