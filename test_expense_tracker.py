import unittest
import json
import os
import tempfile
from datetime import datetime
from expense_tracker import ExpenseTracker
import tkinter as tk


class TestExpenseTracker(unittest.TestCase):
    
    def setUp(self):
        """Подготовка к тестам"""
        self.temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        self.temp_file.close()
        
        # Создание экземпляра приложения с временным файлом
        self.root = tk.Tk()
        self.app = ExpenseTracker(self.root)
        self.app.data_file = self.temp_file.name
        self.app.expenses = []
    
    def tearDown(self):
        """Очистка после тестов"""
        self.root.destroy()
        if os.path.exists(self.temp_file.name):
            os.unlink(self.temp_file.name)
    
    def test_validate_amount_positive(self):
        """Тест: положительная сумма"""
        is_valid, result = self.app.validate_amount("100.50")
        self.assertTrue(is_valid)
        self.assertEqual(result, 100.50)
    
    def test_validate_amount_zero(self):
        """Тест: нулевая сумма (негативный)"""
        is_valid, result = self.app.validate_amount("0")
        self.assertFalse(is_valid)
        self.assertIn("положительным", result)
    
    def test_validate_amount_negative(self):
        """Тест: отрицательная сумма (негативный)"""
        is_valid, result = self.app.validate_amount("-50")
        self.assertFalse(is_valid)
        self.assertIn("положительным", result)
    
    def test_validate_amount_invalid_string(self):
        """Тест: некорректная строка (негативный)"""
        is_valid, result = self.app.validate_amount("abc")
        self.assertFalse(is_valid)
        self.assertIn("числом", result)
    
    def test_validate_amount_very_large(self):
        """Тест: слишком большая сумма (граничный)"""
        is_valid, result = self.app.validate_amount("1000000000")
        self.assertFalse(is_valid)
        self.assertIn("слишком большая", result)
    
    def test_validate_date_valid(self):
        """Тест: корректная дата"""
        is_valid, result = self.app.validate_date("2024-12-31")
        self.assertTrue(is_valid)
    
    def test_validate_date_invalid_format(self):
        """Тест: неверный формат даты"""
        is_valid, result = self.app.validate_date("31/12/2024")
        self.assertFalse(is_valid)
        self.assertIn("формат", result)
    
    def test_validate_date_future(self):
        """Тест: дата в будущем (негативный)"""
        future_date = "2099-12-31"
        is_valid, result = self.app.validate_date(future_date)
        self.assertFalse(is_valid)
        self.assertIn("будущем", result)
    
    def test_add_expense_valid(self):
        """Тест: добавление корректного расхода"""
        self.app.amount_entry.insert(0, "150.75")
        self.app.category_var.set("Еда")
        self.app.date_entry.delete(0, tk.END)
        self.app.date_entry.insert(0, "2024-12-15")
        
        self.app.add_expense()
        
        self.assertEqual(len(self.app.expenses), 1)
        self.assertEqual(self.app.expenses[0]["amount"], 150.75)
        self.assertEqual(self.app.expenses[0]["category"], "Еда")
    
    def test_add_expense_invalid_amount(self):
        """Тест: добавление с некорректной суммой"""
        initial_count = len(self.app.expenses)
        self.app.amount_entry.insert(0, "-100")
        self.app.category_var.set("Транспорт")
        self.app.date_entry.delete(0, tk.END)
        self.app.date_entry.insert(0, "2024-12-15")
        
        self.app.add_expense()
        
        self.assertEqual(len(self.app.expenses), initial_count)
    
    def test_delete_expense(self):
        """Тест: удаление расхода"""
        self.app.expenses = [{"id": 1, "amount": 100, "category": "Еда", "date": "2024-12-15"}]
        self.app.refresh_table()
        
        # Получение ID элемента и удаление
        items = self.app.tree.get_children()
        self.app.tree.selection_set(items[0])
        self.app.delete_expense()
        
        self.assertEqual(len(self.app.expenses), 0)
    
    def test_calculate_summary_empty(self):
        """Тест: подсчёт суммы для пустого списка"""
        total = self.app.calculate_summary([])
        # Функция обновляет label, но возвращает None
        self.assertEqual(self.app.summary_label.cget("text"), "Общая сумма: 0.00 ?")
    
    def test_calculate_summary_with_data(self):
        """Тест: подсчёт суммы с данными"""
        expenses = [
            {"id": 1, "amount": 100.50, "category": "Еда", "date": "2024-12-01"},
            {"id": 2, "amount": 200.25, "category": "Транспорт", "date": "2024-12-02"},
            {"id": 3, "amount": 50.00, "category": "Еда", "date": "2024-12-03"}
        ]
        self.app.calculate_summary(expenses)
        self.assertEqual(self.app.summary_label.cget("text"), "Общая сумма: 350.75 ?")
    
    def test_filter_by_category(self):
        """Тест: фильтрация по категории"""
        self.app.expenses = [
            {"id": 1, "amount": 100, "category": "Еда", "date": "2024-12-01"},
            {"id": 2, "amount": 200, "category": "Транспорт", "date": "2024-12-02"},
            {"id": 3, "amount": 150, "category": "Еда", "date": "2024-12-03"}
        ]
        self.app.filter_category_var.set("Еда")
        self.app.apply_filter()
        
        # Проверка отображаемых данных
        items = self.app.tree.get_children()
        self.assertEqual(len(items), 2)
    
    def test_filter_by_date_range(self):
        """Тест: фильтрация по диапазону дат"""
        self.app.expenses = [
            {"id": 1, "amount": 100, "category": "Еда", "date": "2024-12-01"},
            {"id": 2, "amount": 200, "category": "Транспорт", "date": "2024-12-05"},
            {"id": 3, "amount": 150, "category": "Еда", "date": "2024-12-10"}
        ]
        self.app.date_from_entry.insert(0, "2024-12-02")
        self.app.date_to_entry.insert(0, "2024-12-08")
        self.app.apply_filter()
        
        items = self.app.tree.get_children()
        self.assertEqual(len(items), 1)
        self.assertIn("200", self.app.tree.item(items[0])["values"][1])
    
    def test_save_and_load_json(self):
        """Тест: сохранение и загрузка JSON"""
        test_data = [
            {"id": 1, "amount": 100.50, "category": "Еда", "date": "2024-12-01"}
        ]
        
        with open(self.app.data_file, 'w', encoding='utf-8') as f:
            json.dump(test_data, f, ensure_ascii=False, indent=2)
        
        self.app.load_data()
        self.assertEqual(len(self.app.expenses), 1)
        self.assertEqual(self.app.expenses[0]["amount"], 100.50)
    
    def test_reset_filter(self):
        """Тест: сброс фильтров"""
        self.app.filter_category_var.set("Еда")
        self.app.date_from_entry.insert(0, "2024-12-01")
        self.app.date_to_entry.insert(0, "2024-12-31")
        
        self.app.reset_filter()
        
        self.assertEqual(self.app.filter_category_var.get(), "Все")
        self.assertEqual(self.app.date_from_entry.get(), "")
        self.assertEqual(self.app.date_to_entry.get(), "")


if __name__ == "__main__":
    unittest.main()