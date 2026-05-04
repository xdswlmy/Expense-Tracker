import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from tkinter import font as tkfont


class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker - Трекер расходов")
        self.root.geometry("900x600")
        self.root.resizable(True, True)
        
        # Файл для хранения данных
        self.data_file = "expenses.json"
        self.expenses = []
        
        # Категории расходов
        self.categories = ["Еда", "Транспорт", "Развлечения", "Здоровье", 
                          "Жильё", "Одежда", "Образование", "Другое"]
        
        # Загрузка сохранённых данных
        self.load_data()
        
        # Создание интерфейса
        self.setup_ui()
        
        # Обновление таблицы
        self.refresh_table()
    
    def setup_ui(self):
        # Стили
        style = ttk.Style()
        style.theme_use('clam')
        
        # Основной контейнер
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Настройка весов для растягивания
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # === Панель ввода ===
        input_frame = ttk.LabelFrame(main_frame, text="Добавление расхода", padding="10")
        input_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(1, weight=1)
        input_frame.columnconfigure(3, weight=1)
        
        # Сумма
        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.amount_entry = ttk.Entry(input_frame, width=20)
        self.amount_entry.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        # Категория
        ttk.Label(input_frame, text="Категория:").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, 
                                           values=self.categories, width=15, state="readonly")
        self.category_combo.grid(row=0, column=3, sticky=tk.W, padx=5)
        self.category_combo.set(self.categories[0])
        
        # Дата
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.date_entry = ttk.Entry(input_frame, width=20)
        self.date_entry.grid(row=1, column=1, sticky=tk.W, padx=5, pady=5)
        self.date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Кнопка добавления
        self.add_btn = ttk.Button(input_frame, text="? Добавить расход", command=self.add_expense)
        self.add_btn.grid(row=1, column=2, columnspan=2, pady=5)
        
        # === Панель фильтрации ===
        filter_frame = ttk.LabelFrame(main_frame, text="Фильтрация", padding="10")
        filter_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        filter_frame.columnconfigure(1, weight=1)
        filter_frame.columnconfigure(3, weight=1)
        
        # Фильтр по категории
        ttk.Label(filter_frame, text="Категория:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.filter_category_var = tk.StringVar(value="Все")
        self.filter_category_combo = ttk.Combobox(filter_frame, textvariable=self.filter_category_var,
                                                  values=["Все"] + self.categories, width=15, state="readonly")
        self.filter_category_combo.grid(row=0, column=1, sticky=tk.W, padx=5)
        
        # Фильтр по дате (период)
        ttk.Label(filter_frame, text="Дата от:").grid(row=0, column=2, sticky=tk.W, padx=5)
        self.date_from_entry = ttk.Entry(filter_frame, width=12)
        self.date_from_entry.grid(row=0, column=3, sticky=tk.W, padx=5)
        
        ttk.Label(filter_frame, text="Дата до:").grid(row=1, column=2, sticky=tk.W, padx=5)
        self.date_to_entry = ttk.Entry(filter_frame, width=12)
        self.date_to_entry.grid(row=1, column=3, sticky=tk.W, padx=5)
        
        # Кнопки фильтрации
        filter_buttons_frame = ttk.Frame(filter_frame)
        filter_buttons_frame.grid(row=0, column=4, rowspan=2, padx=10)
        
        self.filter_btn = ttk.Button(filter_buttons_frame, text="?? Применить фильтр", command=self.apply_filter)
        self.filter_btn.pack(side=tk.LEFT, padx=2)
        
        self.reset_filter_btn = ttk.Button(filter_buttons_frame, text="? Сбросить", command=self.reset_filter)
        self.reset_filter_btn.pack(side=tk.LEFT, padx=2)
        
        # === Таблица расходов ===
        table_frame = ttk.LabelFrame(main_frame, text="Список расходов", padding="10")
        table_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        table_frame.columnconfigure(0, weight=1)
        table_frame.rowconfigure(0, weight=1)
        
        # Создание Treeview
        columns = ("ID", "Сумма", "Категория", "Дата")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Настройка колонок
        self.tree.heading("ID", text="ID")
        self.tree.heading("Сумма", text="Сумма (?)")
        self.tree.heading("Категория", text="Категория")
        self.tree.heading("Дата", text="Дата")
        
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Сумма", width=120, anchor="center")
        self.tree.column("Категория", width=150, anchor="center")
        self.tree.column("Дата", width=120, anchor="center")
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Кнопка удаления
        delete_btn = ttk.Button(table_frame, text="?? Удалить выбранное", command=self.delete_expense)
        delete_btn.grid(row=1, column=0, pady=5)
        
        # === Панель итогов ===
        summary_frame = ttk.LabelFrame(main_frame, text="Итоги за период", padding="10")
        summary_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))
        summary_frame.columnconfigure(0, weight=1)
        
        self.summary_label = ttk.Label(summary_frame, text="Общая сумма: 0.00 ?", 
                                       font=tkfont.Font(size=12, weight="bold"))
        self.summary_label.pack()
        
        # Привязка событий
        self.filter_category_combo.bind("<<ComboboxSelected>>", lambda e: self.apply_filter())
        self.filter_btn.bind("<Button-1>", lambda e: self.apply_filter())
    
    def validate_amount(self, amount_str):
        """Валидация суммы"""
        try:
            amount = float(amount_str)
            if amount <= 0:
                return False, "Сумма должна быть положительным числом"
            if amount > 999999999:
                return False, "Сумма слишком большая"
            return True, amount
        except ValueError:
            return False, "Сумма должна быть числом"
    
    def validate_date(self, date_str):
        """Валидация даты"""
        try:
            date = datetime.strptime(date_str, "%Y-%m-%d")
            if date > datetime.now():
                return False, "Дата не может быть в будущем"
            return True, date
        except ValueError:
            return False, "Неверный формат даты. Используйте ГГГГ-ММ-ДД"
    
    def add_expense(self):
        """Добавление расхода"""
        amount_str = self.amount_entry.get().strip()
        category = self.category_var.get()
        date_str = self.date_entry.get().strip()
        
        # Валидация
        is_valid_amount, amount_result = self.validate_amount(amount_str)
        if not is_valid_amount:
            messagebox.showerror("Ошибка", amount_result)
            return
        
        is_valid_date, date_result = self.validate_date(date_str)
        if not is_valid_date:
            messagebox.showerror("Ошибка", date_result)
            return
        
        amount = amount_result
        date = date_result
        
        # Создание записи
        expense_id = len(self.expenses) + 1
        expense = {
            "id": expense_id,
            "amount": amount,
            "category": category,
            "date": date_str
        }
        
        self.expenses.append(expense)
        self.save_data()
        self.refresh_table()
        
        # Очистка поля суммы
        self.amount_entry.delete(0, tk.END)
        
        messagebox.showinfo("Успех", "Расход успешно добавлен!")
    
    def delete_expense(self):
        """Удаление выбранного расхода"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите расход для удаления")
            return
        
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите удалить выбранный расход?"):
            for item in selected:
                expense_id = int(self.tree.item(item)["values"][0])
                self.expenses = [e for e in self.expenses if e["id"] != expense_id]
            
            # Перенумерация ID
            for i, expense in enumerate(self.expenses, 1):
                expense["id"] = i
            
            self.save_data()
            self.refresh_table()
            messagebox.showinfo("Успех", "Расход(ы) удалён(ы)")
    
    def apply_filter(self):
        """Применение фильтров"""
        filtered_expenses = self.expenses.copy()
        
        # Фильтр по категории
        filter_category = self.filter_category_var.get()
        if filter_category != "Все":
            filtered_expenses = [e for e in filtered_expenses if e["category"] == filter_category]
        
        # Фильтр по диапазону дат
        date_from_str = self.date_from_entry.get().strip()
        date_to_str = self.date_to_entry.get().strip()
        
        if date_from_str:
            is_valid, date_from = self.validate_date(date_from_str)
            if is_valid:
                filtered_expenses = [e for e in filtered_expenses if e["date"] >= date_from_str]
        
        if date_to_str:
            is_valid, date_to = self.validate_date(date_to_str)
            if is_valid:
                filtered_expenses = [e for e in filtered_expenses if e["date"] <= date_to_str]
        
        self.display_expenses(filtered_expenses)
        self.calculate_summary(filtered_expenses)
    
    def reset_filter(self):
        """Сброс фильтров"""
        self.filter_category_var.set("Все")
        self.date_from_entry.delete(0, tk.END)
        self.date_to_entry.delete(0, tk.END)
        self.refresh_table()
    
    def refresh_table(self):
        """Обновление таблицы (без фильтров)"""
        self.display_expenses(self.expenses)
        self.calculate_summary(self.expenses)
    
    def display_expenses(self, expenses):
        """Отображение расходов в таблице"""
        # Очистка таблицы
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Добавление записей
        for expense in expenses:
            self.tree.insert("", tk.END, values=(
                expense["id"],
                f"{expense['amount']:.2f}",
                expense["category"],
                expense["date"]
            ))
    
    def calculate_summary(self, expenses):
        """Подсчёт общей суммы"""
        total = sum(expense["amount"] for expense in expenses)
        self.summary_label.config(text=f"Общая сумма: {total:.2f} ?")
        
        # Дополнительная статистика в статус-баре (опционально)
        count = len(expenses)
        self.root.title(f"Expense Tracker - {count} записей, всего: {total:.2f} ?")
    
    def load_data(self):
        """Загрузка данных из JSON"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.expenses = json.load(f)
            except (json.JSONDecodeError, FileNotFoundError):
                self.expenses = []
        else:
            self.expenses = []
    
    def save_data(self):
        """Сохранение данных в JSON"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=2)


def main():
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()


if __name__ == "__main__":
    main()