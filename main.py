

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

from Analysis.data_cleaning import load_xls, clean_data
from Analysis.rfm import create_RFM, analyse_RFM
from Analysis.segmentation import Segmentation
from Analysis.statistics import segment_stats
from visualization.visualization import create_segment_charts

COLOR_BACKGROUND = "#101114"
COLOR_PANEL = "#191C23"
COLOR_CARD = "#202631"
COLOR_BLUE = "#2563EB"
COLOR_BLUE_HOVER = "#1D4ED8"
COLOR_RED = "#DC2626"
COLOR_RED_HOVER = "#B91C1C"
COLOR_WHITE = "#F8FAFC"
COLOR_MUTED = "#AAB4C3"
COLOR_BORDER = "#303846"


class RFMApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("RFM Analysis — анализ клиентской базы")
        self.geometry("1280x820")
        self.minsize(1050, 700)
        self.configure(fg_color=COLOR_BACKGROUND)

        self.file_path: Path | None = None
        self.cleaned_data = None
        self.rfm_data = None
        self.segmented_data = None
        self.statistics = None
        self.chart_canvases = []
        self.chart_figures = []

        self._build_interface()


    def _build_interface(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_main_area()

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self,
            width=205,
            corner_radius=0,
            fg_color=COLOR_PANEL,
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(5, weight=1)

        ctk.CTkLabel(
            sidebar,
            text="RFM ANALYSIS",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color=COLOR_WHITE,
        ).grid(row=0, column=0, padx=20, pady=(30, 5), sticky="w")

        ctk.CTkLabel(
            sidebar,
            text="АНАЛИЗ КЛИЕНТСКОЙ БАЗЫ",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=COLOR_MUTED,
        ).grid(row=1, column=0, padx=20, pady=(0, 30), sticky="w")

    def _build_main_area(self):
        main = ctk.CTkFrame(self, fg_color="transparent", corner_radius=0)
        main.grid(row=0, column=1, sticky="nsew", padx=22, pady=18)
        main.grid_columnconfigure(0, weight=1)
        main.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(main, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 16))
        header.grid_columnconfigure(0, weight=1)

        title_area = ctk.CTkFrame(header, fg_color="transparent")
        title_area.grid(row=0, column=0, sticky="w")

        ctk.CTkLabel(
            title_area,
            text="Анализ клиентской базы",
            font=ctk.CTkFont(size=25, weight="bold"),
            text_color=COLOR_WHITE,
        ).pack(anchor="w")

        self.file_label = ctk.CTkLabel(
            title_area,
            text="Файл не выбран",
            font=ctk.CTkFont(size=12),
            text_color=COLOR_MUTED,
        )
        self.file_label.pack(anchor="w", pady=(4, 0))

        actions = ctk.CTkFrame(header, fg_color="transparent")
        actions.grid(row=0, column=1, sticky="e", padx=(12, 0))

        self.load_button = ctk.CTkButton(
            actions,
            text="Загрузить Excel",
            width=145,
            height=38,
            fg_color=COLOR_BLUE,
            hover_color=COLOR_BLUE_HOVER,
            command=self._choose_file,
        )
        self.load_button.grid(row=0, column=0, padx=(0, 9))

        self.run_button = ctk.CTkButton(
            actions,
            text="Начать анализ",
            width=145,
            height=38,
            fg_color=COLOR_RED,
            hover_color=COLOR_RED_HOVER,
            command=self._run_analysis,
        )
        self.run_button.grid(row=0, column=1)

        self.tabview = ctk.CTkTabview(
            main,
            fg_color=COLOR_PANEL,
            segmented_button_fg_color=COLOR_CARD,
            segmented_button_selected_color=COLOR_BLUE,
            segmented_button_selected_hover_color=COLOR_BLUE_HOVER,
            segmented_button_unselected_color=COLOR_CARD,
            segmented_button_unselected_hover_color=COLOR_BORDER,
            text_color=COLOR_WHITE,
        )
        self.tabview.grid(row=1, column=0, sticky="nsew")

        self.tabview.add("Обзор")
        self.tabview.add("Сегменты")
        self.tabview.add("Визуализация")

        self._build_overview_tab()
        self._build_segments_tab()
        self._build_visualization_tab()

        footer = ctk.CTkFrame(main, fg_color="transparent")
        footer.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        footer.grid_columnconfigure(0, weight=1)

        self.status_label = ctk.CTkLabel(
            footer,
            text="Выберите Excel-файл и нажмите «Начать анализ». ",
            anchor="w",
            font=ctk.CTkFont(size=11),
            text_color=COLOR_MUTED,
        )
        self.status_label.grid(row=0, column=0, sticky="ew")

    def _build_overview_tab(self):
        tab = self.tabview.tab("Обзор")
        tab.grid_columnconfigure((0, 1), weight=1)
        tab.grid_rowconfigure(1, weight=1)

        self.card_values = {}
        card_definitions = [
            ("customers", "Всего клиентов", "—", "Клиенты в итоговой RFM-модели"),
            ("segments", "Количество сегментов", "—", "Выделенные группы покупателей"),
            ("frequency", "Среднее число заказов", "—", "Frequency по клиентской базе"),
            ("monetary", "Средний Monetary", "—", "Сумма в фунтах стерлингов (£)"),
        ]

        for index, (key, title, initial_value, note) in enumerate(card_definitions):
            row, column = divmod(index, 2)
            card = ctk.CTkFrame(
                tab,
                fg_color=COLOR_CARD,
                corner_radius=12,
                border_width=1,
                border_color=COLOR_BORDER,
            )
            card.grid(row=row, column=column, sticky="nsew", padx=10, pady=10)
            card.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                card,
                text=title,
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color=COLOR_MUTED,
            ).grid(row=0, column=0, padx=18, pady=(16, 5), sticky="w")

            value_label = ctk.CTkLabel(
                card,
                text=initial_value,
                font=ctk.CTkFont(size=30, weight="bold"),
                text_color=COLOR_WHITE,
            )
            value_label.grid(row=1, column=0, padx=18, pady=2, sticky="w")
            self.card_values[key] = value_label

            ctk.CTkLabel(
                card,
                text=note,
                font=ctk.CTkFont(size=11),
                text_color=COLOR_MUTED,
            ).grid(row=2, column=0, padx=18, pady=(2, 16), sticky="w")

        info = ctk.CTkFrame(tab, fg_color=COLOR_PANEL, corner_radius=10)
        info.grid(row=2, column=0, columnspan=2, sticky="ew", padx=10, pady=(12, 8))
        info.grid_columnconfigure(0, weight=1)


    def _build_segments_tab(self):
        tab = self.tabview.tab("Сегменты")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            tab,
            text="Статистика клиентских сегментов",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLOR_WHITE,
        ).grid(row=0, column=0, padx=12, pady=(12, 8), sticky="w")

        self.segment_table = ctk.CTkScrollableFrame(
            tab,
            fg_color=COLOR_PANEL,
            corner_radius=8,
        )
        self.segment_table.grid(row=1, column=0, sticky="nsew", padx=8, pady=8)
        self.segment_table.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

        self._render_empty_table()

    def _render_empty_table(self):
        headers = ["Сегмент", "Клиенты", "Доля", "Средний R", "Средний F", "Средний M"]
        for column, header in enumerate(headers):
            ctk.CTkLabel(
                self.segment_table,
                text=header,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=COLOR_BLUE,
            ).grid(row=0, column=column, padx=7, pady=9, sticky="ew")

        ctk.CTkLabel(
            self.segment_table,
            text="Сначала выполните анализ данных.",
            text_color=COLOR_MUTED,
        ).grid(row=1, column=0, columnspan=6, padx=10, pady=24)

    def _build_visualization_tab(self):
        tab = self.tabview.tab("Визуализация")
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(0, weight=1)

        self.charts_container = ctk.CTkScrollableFrame(
            tab,
            fg_color=COLOR_PANEL,
            corner_radius=8,
        )
        self.charts_container.grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
        self.charts_container.grid_columnconfigure((0, 1), weight=1)
        self.charts_container.grid_rowconfigure((0, 1), weight=1)

        self.charts_placeholder = ctk.CTkLabel(
            self.charts_container,
            text="Графики появятся после выполнения анализа.",
            font=ctk.CTkFont(size=14),
            text_color=COLOR_MUTED,
        )
        self.charts_placeholder.grid(row=0, column=0, columnspan=2, padx=20, pady=40)


    def _choose_file(self):
        selected_file = filedialog.askopenfilename(
            title="Выберите файл с данными о продажах",
            filetypes=[("Excel files", "*.xlsx *.xls *.xlsb"), ("All files", "*.*")],
        )
        if not selected_file:
            return

        self.file_path = Path(selected_file)
        self.file_label.configure(text=f"Выбран файл: {self.file_path.name}")
        self.status_label.configure(
            text="Файл выбран. Нажмите «Начать анализ».",
            text_color=COLOR_MUTED,
        )

    def _run_analysis(self):
        if self.file_path is None:
            messagebox.showwarning("Файл не выбран", "Сначала выберите Excel-файл.")
            return

        self.run_button.configure(state="disabled", text="Выполняется...")
        self.load_button.configure(state="disabled")
        self.status_label.configure(text="Загрузка и анализ данных...", text_color=COLOR_BLUE)
        self.update_idletasks()

        try:
            raw_data = load_xls(self.file_path)
            self.cleaned_data = clean_data(raw_data)
            self.rfm_data = create_RFM(self.cleaned_data)
            scored_rfm = analyse_RFM(self.rfm_data)
            self.segmented_data = Segmentation(scored_rfm)
            self.statistics = segment_stats(self.segmented_data)

            self._update_overview()
            self._update_segment_table()
            self._update_charts()

            self.status_label.configure(
                text=(
                    f"Анализ завершён. В модели {len(self.segmented_data):,} клиентов, "
                    f"выделено сегментов: {len(self.statistics)}."
                ).replace(",", " "),
                text_color=COLOR_WHITE,
            )
            self.tabview.set("Обзор")

        except Exception as error:
            messagebox.showerror(
                "Ошибка анализа",
                "Не удалось выполнить анализ данных.\n\n"
                f"Подробности: {error}\n\n"
                "Проверьте формат Excel-файла и наличие необходимых столбцов.",
            )
            self.status_label.configure(text="Во время анализа возникла ошибка.", text_color=COLOR_RED)

        finally:
            self.run_button.configure(state="normal", text="Начать анализ")
            self.load_button.configure(state="normal")


    def _update_overview(self):
        total_customers = len(self.segmented_data)
        number_of_segments = self.segmented_data["Segment"].nunique()
        average_frequency = self.segmented_data["Frequency"].mean()
        average_monetary = self.segmented_data["Monetary"].mean()

        self.card_values["customers"].configure(text=f"{total_customers:,}".replace(",", " "))
        self.card_values["segments"].configure(text=str(number_of_segments))
        self.card_values["frequency"].configure(text=f"{average_frequency:.2f}")
        self.card_values["monetary"].configure(text=f"£{average_monetary:,.2f}")

    def _update_segment_table(self):
        for widget in self.segment_table.winfo_children():
            widget.destroy()

        headers = ["Сегмент", "Клиенты", "Доля", "Средний R", "Средний F", "Средний M"]
        for column, header in enumerate(headers):
            ctk.CTkLabel(
                self.segment_table,
                text=header,
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color=COLOR_BLUE,
            ).grid(row=0, column=column, padx=7, pady=9, sticky="ew")

        for row_number, (segment, values) in enumerate(self.statistics.iterrows(), start=1):
            row_color = COLOR_CARD if row_number % 2 else COLOR_PANEL
            row_frame = ctk.CTkFrame(self.segment_table, fg_color=row_color, corner_radius=6)
            row_frame.grid(row=row_number, column=0, columnspan=6, sticky="ew", padx=2, pady=2)
            row_frame.grid_columnconfigure((0, 1, 2, 3, 4, 5), weight=1)

            row_values = [
                str(segment).strip(),
                f"{int(values['Customers']):,}".replace(",", " "),
                f"{values['Percentage']:.1f}%",
                f"{values['Avg_Recency']:.1f}",
                f"{values['Avg_Frequency']:.2f}",
                f"£{values['Avg_Monetary']:,.2f}",
            ]

            for column, value in enumerate(row_values):
                ctk.CTkLabel(
                    row_frame,
                    text=value,
                    font=ctk.CTkFont(size=11, weight="bold" if column == 0 else "normal"),
                    text_color=COLOR_WHITE if column == 0 else COLOR_MUTED,
                    anchor="w" if column == 0 else "center",
                ).grid(row=0, column=column, padx=7, pady=10, sticky="ew")

    def _update_charts(self):
        for canvas in self.chart_canvases:
            canvas.get_tk_widget().destroy()
        self.chart_canvases.clear()

        for figure in self.chart_figures:
            plt.close(figure)
        self.chart_figures.clear()

        for widget in self.charts_container.winfo_children():
            widget.destroy()

        charts = create_segment_charts(self.statistics)
        chart_titles = {
            "distribution": "Клиенты по сегментам",
            "monetary": "Денежная ценность",
            "frequency": "Частота покупок",
            "recency": "Давность последней покупки",
        }

        for index, (key, figure) in enumerate(charts.items()):
            row, column = divmod(index, 2)
            panel = ctk.CTkFrame(
                self.charts_container,
                fg_color=COLOR_CARD,
                corner_radius=8,
            )
            panel.grid(row=row, column=column, sticky="nsew", padx=7, pady=7)

            ctk.CTkLabel(
                panel,
                text=chart_titles[key],
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=COLOR_WHITE,
            ).pack(anchor="w", padx=10, pady=(8, 0))

            canvas = FigureCanvasTkAgg(figure, master=panel)
            canvas.draw()
            canvas.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)

            self.chart_canvases.append(canvas)
            self.chart_figures.append(figure)

    def run(self):
        self.mainloop()



def main():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = RFMApp()
    app.mainloop()


if __name__ == "__main__":
    main()