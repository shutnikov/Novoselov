import tkinter as tk
from tkinter import messagebox, filedialog
from tkinter import ttk
import json
import datetime

try:
    from tkcalendar import DateEntry
except ImportError:
    # Если не установлен tkcalendar, можно использовать обычный Entry с проверкой формата
    DateEntry = None

# Основной класс приложения
class WeatherDiary:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather Diary")
        self.records = []

        self.filtered_records = []

        # Создаем интерфейс
        self.create_widgets()

    def create_widgets(self):
        # Поля ввода
        frame_inputs = ttk.Frame(self.root)
        frame_inputs.pack(padx=10, pady=10, fill='x')

        # Дата
        ttk.Label(frame_inputs, text="Дата:").grid(row=0, column=0, sticky='w')
        if DateEntry:
            self.date_var = tk.StringVar()
            self.date_entry = DateEntry(frame_inputs, textvariable=self.date_var, date_pattern='yyyy-mm-dd')
        else:
            self.date_var = tk.StringVar()
            self.date_entry = ttk.Entry(frame_inputs, textvariable=self.date_var)
            self.date_var.set(str(datetime.date.today()))
        self.date_entry.grid(row=0, column=1, padx=5, pady=5)

        # Температура
        ttk.Label(frame_inputs, text="Температура (°C):").grid(row=0, column=2, sticky='w')
        self.temp_var = tk.StringVar()
        ttk.Entry(frame_inputs, textvariable=self.temp_var, width=10).grid(row=0, column=3, padx=5)

        # Описание
        ttk.Label(frame_inputs, text="Описание:").grid(row=1, column=0, sticky='w')
        self.desc_var = tk.StringVar()
        ttk.Entry(frame_inputs, textvariable=self.desc_var, width=40).grid(row=1, column=1, columnspan=3, padx=5, pady=5, sticky='we')

        # Осадки
        self.rain_var = tk.BooleanVar()
        ttk.Checkbutton(frame_inputs, text="Осадки", variable=self.rain_var).grid(row=2, column=0, sticky='w')

        # Кнопки для добавления
        btn_frame = ttk.Frame(self.root)
        btn_frame.pack(pady=5)

        ttk.Button(btn_frame, text="Добавить запись", command=self.add_record).grid(row=0, column=0, padx=5)
        ttk.Button(btn_frame, text="Сохранить в JSON", command=self.save_to_json).grid(row=0, column=1, padx=5)
        ttk.Button(btn_frame, text="Загрузить из JSON", command=self.load_from_json).grid(row=0, column=2, padx=5)
        ttk.Button(btn_frame, text="Фильтровать", command=self.filter_records).grid(row=0, column=3, padx=5)
        ttk.Button(btn_frame, text="Очистить фильтр", command=self.show_all).grid(row=0, column=4, padx=5)

        # Таблица для отображения записей
        columns = ("Дата", "Температура", "Описание", "Осадки")
        self.tree = ttk.Treeview(self.root, columns=columns, show='headings')
        for col in columns:
            self.tree.heading(col, text=col)
        self.tree.pack(padx=10, pady=10, fill='both', expand=True)

    def add_record(self):
        date_str = self.date_var.get()
        temp_str = self.temp_var.get()
        desc = self.desc_var.get()
        rain = self.rain_var.get()

        # Валидация
        try:
            date_obj = datetime.datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            if DateEntry:
                date_obj = datetime.datetime.strptime(self.date_entry.get(), '%Y-%m-%d')
                date_str = self.date_entry.get()
            else:
                messagebox.showerror("Ошибка", "Некорректный формат даты. Используйте ГГГГ-ММ-ДД.")
                return

        try:
            temp = float(temp_str)
        except ValueError:
            messagebox.showerror("Ошибка", "Температура должна быть числом.")
            return

        if not desc.strip():
            messagebox.showerror("Ошибка", "Описание не должно быть пустым.")
            return

        record = {
            "date": date_str,
            "temperature": temp,
            "description": desc,
            "rain": rain
        }
        self.records.append(record)
        self.update_tree()
        self.clear_inputs()

    def clear_inputs(self):
        if DateEntry:
            self.date_entry.set_date(datetime.date.today())
        else:
            self.date_var.set(str(datetime.date.today()))
        self.temp_var.set("")
        self.desc_var.set("")
        self.rain_var.set(False)

    def update_tree(self, records=None):
        for i in self.tree.get_children():
            self.tree.delete(i)

        if records is None:
            records = self.records

        for rec in records:
            rain_text = "Да" if rec["rain"] else "Нет"
            self.tree.insert("", "end", values=(rec["date"], rec["temperature"], rec["description"], rain_text))

    def save_to_json(self):
        filename = filedialog.asksaveasfilename(defaultextension=".json",
                                                filetypes=[("JSON files", "*.json")])
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.records, f, ensure_ascii=False, indent=4)
                messagebox.showinfo("Готово", "Данные сохранены.")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def load_from_json(self):
        filename = filedialog.askopenfilename(filetypes=[("JSON files", "*.json")])
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    self.records = json.load(f)
                self.show_all()
                messagebox.showinfo("Готово", "Данные загружены.")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))

    def filter_records(self):
        # Можно добавить поля для фильтров, для простоты фильтруем по температуре и дате вручную
        self.filtered_records = self.records

        # Фильтр по дате (например, за выбранную дату)
        filter_date = self.date_var.get()
        self.filtered_records = [rec for rec in self.filtered_records if rec["date"] == filter_date]

        # Фильтр по температуре выше +10°C (или любую другую логику)
        # Можно расширить, добавив поля для фильтрации
        # Здесь фиксируем для всех выше +10
        self.filtered_records = [rec for rec in self.filtered_records if rec["temperature"] > 10]

        self.update_tree(self.filtered_records)

    def show_all(self):
        self.update_tree()

# Запуск приложения
if __name__ == "__main__":
    root = tk.Tk()
    app = WeatherDiary(root)
    root.mainloop()