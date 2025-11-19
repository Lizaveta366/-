import pandas as pd
import numpy as np
import warnings

warnings.filterwarnings('ignore')


class DataLoader:
    """Класс для загрузки и обработки данных"""

    def __init__(self):
        self.prolongations = None
        self.financial_data = None
        self.financial_clean = None

    def load_data(self, prolongations_path, financial_data_path):
        """Загрузка данных из CSV файлов"""
        try:
            self.prolongations = pd.read_csv(prolongations_path)
            self.financial_data = pd.read_csv(financial_data_path)
            print("✅ Данные успешно загружены")
            print(f"📊 Пролонгации: {len(self.prolongations)} записей")
            print(f"💰 Финансовые данные: {len(self.financial_data)} записей")
            return True
        except Exception as e:
            print(f"❌ Ошибка загрузки данных: {e}")
            return False

    def clean_financial_data(self):
        """Очистка и подготовка финансовых данных"""
        if self.financial_data is None:
            print("❌ Данные не загружены")
            return False

        self.financial_clean = self.financial_data.copy()

        # Находим все месячные колонки
        month_columns = self._get_month_columns()
        print(f"📅 Найдено месячных колонок: {len(month_columns)}")

        # Очищаем данные
        for col in month_columns:
            self.financial_clean[col] = self.financial_clean[col].apply(self._clean_value)

        # Группируем по ID (суммируем дубликаты)
        financial_grouped = self.financial_clean.groupby('id')[month_columns].sum().reset_index()

        # Добавляем информацию о менеджере
        manager_info = self.financial_clean[['id', 'Account']].drop_duplicates('id')
        self.financial_clean = financial_grouped.merge(manager_info, on='id', how='left')

        print("✅ Финансовые данные очищены и сгруппированы")
        return True

    def _get_month_columns(self):
        """Получение списка месячных колонок"""
        month_names = ['январь', 'февраль', 'март', 'апрель', 'май', 'июнь',
                       'июль', 'август', 'сентябрь', 'октябрь', 'ноябрь', 'декабрь']

        month_columns = []
        for col in self.financial_data.columns:
            if any(month in col.lower() for month in month_names):
                month_columns.append(col)

        return month_columns

    def _clean_value(self, value):
        """Очистка одного значения"""
        if pd.isna(value) or value == '':
            return 0
        if isinstance(value, str):
            if 'стоп' in value.lower() or 'в ноль' in value.lower():
                return 0
            value = value.replace(' ', '').replace(',', '.')
            try:
                return float(value)
            except:
                return 0
        return float(value)

    def get_processed_data(self):
        """Получение обработанных данных"""
        return self.prolongations, self.financial_clean