"""Лабораторная работа № 8 (Вариант 1 из 20; для № 21 по списку: (21-1) % 20 + 1 = 1).

Объектно-ориентированное GUI-приложение на базе модуля tkinter для построения
двух графиков на интервале [Xmin, Xmax] при |x| > 1:
    y(x) = 2 * sum_{n=0}^{inf} 1 / ((2n + 1) * x^(2n + 1))   (ряд Тейлора, точность eps)
    z(x) = ln((x + 1) / (x - 1)) + b                         (аналитическая со смещением b)
"""

from math import log
from tkinter import Button, Canvas as TkCanvas, E, END, Entry, Label, Tk, W
from tkinter.messagebox import askyesno, showwarning


class Window:
    """Главное окно приложения (обёртка над tkinter.Tk)."""

    def __init__(self, title: str = "Графики функций — Вариант 1") -> None:
        self._root = Tk()
        self._root.title(title)
        self._root.resizable(False, False)
        self._root.protocol("WM_DELETE_WINDOW", self.close_request)

    @property
    def tk(self) -> Tk:
        """Возвращает корневой объект Tk."""
        return self._root

    def screen_width(self) -> int:
        """Возвращает ширину экрана пользователя в пикселях."""
        return self._root.winfo_screenwidth()

    def screen_height(self) -> int:
        """Возвращает высоту экрана пользователя в пикселях."""
        return self._root.winfo_screenheight()

    def add_label(self, text: str, row: int, column: int, width: int = 10) -> Label:
        """Создаёт и размещает текстовую метку в сетке grid."""
        lbl = Label(self._root, text=text, width=width, fg="navy", font=("Arial", 10))
        lbl.grid(row=row, column=column, sticky=E, padx=2, pady=2)
        return lbl

    def add_entry(self, row: int, column: int, value: str = "", width: int = 8) -> Entry:
        """Создаёт поле ввода со значением по умолчанию."""
        ent = Entry(self._root, width=width, font=("Arial", 10))
        ent.grid(row=row, column=column, sticky=W, padx=2, pady=2)
        ent.insert(0, value)
        return ent

    def add_button(self, text: str, row: int, column: int, command) -> Button:
        """Создаёт кнопку управления."""
        btn = Button(self._root, text=text, width=14, bg="#dce6f2", command=command)
        btn.grid(row=row, column=column, columnspan=2, padx=4, pady=4)
        return btn

    def close_request(self) -> None:
        """Запрашивает подтверждение перед закрытием окна."""
        if askyesno("Выход", "Завершить работу программы?"):
            self._root.destroy()

    def mainloop(self) -> None:
        """Запускает главный цикл обработки событий GUI."""
        self._root.mainloop()


class PlotCanvas:
    """Полотно рисования с пересчётом мировых координат в пиксели и обратно."""

    def __init__(self, window: Window, width: int, height: int, columnspan: int = 10) -> None:
        self.width = width
        self.height = height
        self._cv = TkCanvas(window.tk, width=width, height=height, bg="white")
        self._cv.grid(row=0, column=0, columnspan=columnspan, padx=6, pady=6)
        self.x_min = -6.0
        self.x_max = 6.0
        self.y_min = -5.0
        self.y_max = 5.0
        self.kx = 1.0
        self.ky = 1.0
        self.update_scale()

    def update_scale(self) -> None:
        """Пересчитывает коэффициенты масштабирования Kx и Ky."""
        self.kx = self.width / abs(self.x_max - self.x_min)
        self.ky = self.height / abs(self.y_max - self.y_min)

    def to_pixel_x(self, x: float) -> float:
        """Переводит мировую координату X в пиксель."""
        return (x - self.x_min) * self.kx

    def to_pixel_y(self, y: float) -> float:
        """Переводит мировую координату Y в пиксель."""
        return self.height - (y - self.y_min) * self.ky

    def to_world_x(self, px: float) -> float:
        """Переводит пиксельную координату X в мировую."""
        return self.x_min + px / self.kx

    def to_world_y(self, py: float) -> float:
        """Переводит пиксельную координату Y в мировую."""
        return self.y_max - py / self.ky

    def clear(self) -> None:
        """Очищает холст."""
        self._cv.delete("all")

    def bind_click(self, handler) -> None:
        """Привязывает обработчик клика левой кнопкой мыши."""
        self._cv.bind("<Button-1>", handler)

    @property
    def raw(self) -> TkCanvas:
        """Доступ к базовому виджету Canvas."""
        return self._cv


class Pen:
    """Набор графических примитивов для рисования на PlotCanvas."""

    def __init__(self, canvas: PlotCanvas) -> None:
        self.canvas = canvas

    def draw_frame_and_axes(self, tick_step: float) -> None:
        """Рисует рамку, оси координат, метки и заголовок."""
        cv = self.canvas.raw
        w, h = self.canvas.width, self.canvas.height
        cv.create_rectangle(4, 4, w - 4, h - 4, outline="darkgreen", width=2)

        # Координатные оси (если 0 попадает в диапазон)
        if self.canvas.y_min <= 0.0 <= self.canvas.y_max:
            y0 = self.canvas.to_pixel_y(0.0)
            cv.create_line(4, y0, w - 4, y0, fill="#666666", width=1, dash=(4, 2))
            cv.create_text(w - 18, y0 - 12, text="X", font=("Arial", 10, "bold"))
        if self.canvas.x_min <= 0.0 <= self.canvas.x_max:
            x0 = self.canvas.to_pixel_x(0.0)
            cv.create_line(x0, 4, x0, h - 4, fill="#666666", width=1, dash=(4, 2))
            cv.create_text(x0 + 12, 16, text="Y", font=("Arial", 10, "bold"))

        # Засечки по оси X
        x = self.canvas.x_min
        while x <= self.canvas.x_max + 1e-9:
            px = self.canvas.to_pixel_x(x)
            cv.create_line(px, h - 4, px, h - 14, fill="black", width=1)
            cv.create_line(px, 4, px, 14, fill="black", width=1)
            if 20 < px < w - 20:
                cv.create_text(px, h - 22, text=f"{x:.1f}", font=("Arial", 8))
            x += tick_step

        # Засечки по оси Y
        y = self.canvas.y_min
        while y <= self.canvas.y_max + 1e-9:
            py = self.canvas.to_pixel_y(y)
            cv.create_line(4, py, 14, py, fill="black", width=1)
            cv.create_line(w - 4, py, w - 14, py, fill="black", width=1)
            if 20 < py < h - 20:
                cv.create_text(22, py, text=f"{y:.1f}", anchor=W, font=("Arial", 8))
            y += tick_step

        cv.create_text(
            w / 2,
            24,
            text="y(x) = 2·Σ 1/((2n+1)x^(2n+1)) [зелёный]  |  z(x) = ln((x+1)/(x-1)) + b [красный], |x| > 1",
            font=("Arial", 10, "bold"),
            fill="navy",
        )

    def draw_segments(self, segments: list[list[tuple[float, float]]], color: str) -> None:
        """Отрисовывает набор непрерывных ветвей графика."""
        cv = self.canvas.raw
        for seg in segments:
            if len(seg) < 2:
                continue
            coords: list[float] = []
            for x, y in seg:
                coords.extend([self.canvas.to_pixel_x(x), self.canvas.to_pixel_y(y)])
            cv.create_line(*coords, fill=color, width=2, smooth=False)

    def draw_crosshair(self, px: float, py: float) -> None:
        """Рисует пунктирное перекрестие в точке клика мыши."""
        cv = self.canvas.raw
        cv.delete("crosshair")
        cv.create_line(4, py, self.canvas.width - 4, py, fill="gray", dash=(3, 3), tags="crosshair")
        cv.create_line(px, 4, px, self.canvas.height - 4, fill="gray", dash=(3, 3), tags="crosshair")


class Function:
    """Базовый класс математической функции для построения на PlotCanvas."""

    def evaluate(self, x: float) -> float | None:
        """Возвращает значение функции в точке x или None вне ОДЗ."""
        raise NotImplementedError

    def sample_segments(self, canvas: PlotCanvas) -> list[list[tuple[float, float]]]:
        """Вычисляет непрерывные ветви графика с шагом в 1 пиксель."""
        step = 1.0 / canvas.kx
        segments: list[list[tuple[float, float]]] = []
        current: list[tuple[float, float]] = []

        x = canvas.x_min
        while x <= canvas.x_max + 1e-12:
            y = self.evaluate(x)
            if y is None or not (canvas.y_min <= y <= canvas.y_max):
                if current:
                    segments.append(current)
                    current = []
            else:
                current.append((x, y))
            x += step

        if current:
            segments.append(current)
        return segments


class TaylorArtanhFunction(Function):
    """Функция y(x) = 2 * sum_{n=0}^{inf} 1 / ((2n + 1) * x^(2n + 1)), |x| > 1."""

    def __init__(self, eps: float = 1e-4, max_iter: int = 10000) -> None:
        self.eps = eps
        self.max_iter = max_iter

    def evaluate(self, x: float) -> float | None:
        if abs(x) <= 1.01:
            return None
        term = 1.0 / x
        total = term
        inv_x2 = 1.0 / (x * x)
        for n in range(1, self.max_iter + 1):
            term *= (2 * n - 1) / (2 * n + 1) * inv_x2
            total += term
            if abs(2.0 * term) < self.eps:
                break
        return 2.0 * total


class ExactLogFunction(Function):
    """Функция z(x) = ln((x + 1) / (x - 1)) + b, |x| > 1."""

    def __init__(self, offset_b: float = 0.5) -> None:
        self.offset_b = offset_b

    def evaluate(self, x: float) -> float | None:
        if abs(x) <= 1.01:
            return None
        return log((x + 1.0) / (x - 1.0)) + self.offset_b


class GraphApp:
    """Главный контроллер GUI-приложения лабораторной работы № 8."""

    def __init__(self) -> None:
        self.window = Window("ЛР № 8 — Графики функций (Вариант 1, ООП)")
        w = int(self.window.screen_width() * 0.68)
        h = int(self.window.screen_height() * 0.60)
        self.canvas = PlotCanvas(self.window, width=w, height=h, columnspan=10)
        self.pen = Pen(self.canvas)

        # Поля ввода параметров
        self.window.add_label("Xmin:", 1, 0)
        self.ent_xmin = self.window.add_entry(1, 1, "-6.0")
        self.window.add_label("Xmax:", 1, 2)
        self.ent_xmax = self.window.add_entry(1, 3, "6.0")
        self.window.add_label("Ymin:", 1, 4)
        self.ent_ymin = self.window.add_entry(1, 5, "-5.0")
        self.window.add_label("Ymax:", 1, 6)
        self.ent_ymax = self.window.add_entry(1, 7, "5.0")

        self.window.add_label("Шаг меток:", 2, 0)
        self.ent_step = self.window.add_entry(2, 1, "1.0")
        self.window.add_label("Смещение b:", 2, 2)
        self.ent_b = self.window.add_entry(2, 3, "0.5")
        self.window.add_label("Точность ε:", 2, 4)
        self.ent_eps = self.window.add_entry(2, 5, "0.0001")

        self.window.add_label("Клик X:", 3, 0)
        self.ent_click_x = self.window.add_entry(3, 1, "0.00")
        self.window.add_label("Клик Y:", 3, 2)
        self.ent_click_y = self.window.add_entry(3, 3, "0.00")

        self.window.add_button("Рисовать", 2, 6, self.redraw)
        self.window.add_button("Выход", 2, 8, self.window.close_request)

        self.canvas.bind_click(self.on_canvas_click)
        self.redraw()

    def on_canvas_click(self, event) -> None:
        """Отображает мировые координаты точки клика и перекрестие."""
        wx = self.canvas.to_world_x(event.x)
        wy = self.canvas.to_world_y(event.y)
        self.ent_click_x.delete(0, END)
        self.ent_click_x.insert(0, f"{wx:.3f}")
        self.ent_click_y.delete(0, END)
        self.ent_click_y.insert(0, f"{wy:.3f}")
        self.pen.draw_crosshair(event.x, event.y)

    def redraw(self) -> None:
        """Считывает параметры из полей интерфейса, валидирует и строит графики."""
        try:
            x_min = float(self.ent_xmin.get())
            x_max = float(self.ent_xmax.get())
            y_min = float(self.ent_ymin.get())
            y_max = float(self.ent_ymax.get())
            tick_step = float(self.ent_step.get())
            offset_b = float(self.ent_b.get())
            eps = float(self.ent_eps.get())
        except ValueError:
            showwarning("Ошибка ввода", "Все параметры должны быть числами.")
            return

        if x_min >= x_max or y_min >= y_max or tick_step <= 0.0 or eps <= 0.0:
            showwarning(
                "Ошибка задания границ",
                "Должны выполняться условия:\nXmax > Xmin; Ymax > Ymin; Шаг > 0; ε > 0.",
            )
            return

        self.canvas.x_min = x_min
        self.canvas.x_max = x_max
        self.canvas.y_min = y_min
        self.canvas.y_max = y_max
        self.canvas.update_scale()

        self.canvas.clear()
        self.pen.draw_frame_and_axes(tick_step)

        f_taylor = TaylorArtanhFunction(eps=eps)
        f_exact = ExactLogFunction(offset_b=offset_b)
        self.pen.draw_segments(f_taylor.sample_segments(self.canvas), color="forestgreen")
        self.pen.draw_segments(f_exact.sample_segments(self.canvas), color="crimson")

    def run(self) -> None:
        """Запускает приложение."""
        self.window.mainloop()


def main() -> None:
    """Точка входа приложения."""
    app = GraphApp()
    app.run()


if __name__ == "__main__":
    main()
