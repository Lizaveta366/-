import pandas as pd
import numpy as np
from datetime import datetime


class ProlongationCalculator:
    """Класс для расчета коэффициентов пролонгации"""

    def __init__(self):
        self.months_2023 = [
            'Январь 2023', 'Февраль 2023', 'Март 2023', 'Апрель 2023',
            'Май 2023', 'Июнь 2023', 'Июль 2023', 'Август 2023',
            'Сентябрь 2023', 'Октябрь 2023', 'Ноябрь 2023', 'Декабрь 2023'
        ]

        self.next_month_map = {
            'Январь 2023': 'Февраль 2023',
            'Февраль 2023': 'Март 2023',
            'Март 2023': 'Апрель 2023',
            'Апрель 2023': 'Май 2023',
            'Май 2023': 'Июнь 2023',
            'Июнь 2023': 'Июль 2023',
            'Июль 2023': 'Август 2023',
            'Август 2023': 'Сентябрь 2023',
            'Сентябрь 2023': 'Октябрь 2023',
            'Октябрь 2023': 'Ноябрь 2023',
            'Ноябрь 2023': 'Декабрь 2023',
            'Декабрь 2023': 'Январь 2024'
        }

    def calculate_monthly_coefficients(self, prolongations_df, financial_df):
        """Расчет коэффициентов по месяцам"""
        results = []

        for month in self.months_2023:
            if month not in self.next_month_map:
                continue

            next_month = self.next_month_map[month]

            # 1. Коэффициент пролонгации в первый месяц
            coeff_first, first_data = self._calculate_first_month_coefficient(
                prolongations_df, financial_df, month, next_month
            )

            # 2. Коэффициент пролонгации во второй месяц
            coeff_second, second_data = self._calculate_second_month_coefficient(
                prolongations_df, financial_df, month
            )

            results.append({
                'month': month,
                'coeff_first_month': coeff_first,
                'coeff_second_month': coeff_second,
                'total_completed_amount': first_data['total_amount'],
                'prolonged_first_month_amount': first_data['prolonged_amount'],
                'total_not_prolonged_amount': second_data['total_amount'],
                'prolonged_second_month_amount': second_data['prolonged_amount'],
                'completed_projects_count': first_data['project_count'],
                'prolonged_projects_count': first_data['prolonged_count']
            })

        return pd.DataFrame(results)

    def _calculate_first_month_coefficient(self, prolongations_df, financial_df, month, next_month):
        """Расчет коэффициента пролонгации в первый месяц"""
        completed_projects = prolongations_df[prolongations_df['month'] == month]

        total_amount = 0
        prolonged_amount = 0
        project_count = len(completed_projects)
        prolonged_count = 0

        for _, project in completed_projects.iterrows():
            project_id = project['id']
            project_financial = financial_df[financial_df['id'] == project_id]

            if len(project_financial) == 0:
                continue

            last_month_amount = project_financial[month].iloc[0] if month in project_financial.columns else 0
            next_month_amount = project_financial[next_month].iloc[0] if next_month in project_financial.columns else 0

            total_amount += last_month_amount

            if next_month_amount > 0:
                prolonged_amount += next_month_amount
                prolonged_count += 1

        coefficient = prolonged_amount / total_amount if total_amount > 0 else 0

        return coefficient, {
            'total_amount': total_amount,
            'prolonged_amount': prolonged_amount,
            'project_count': project_count,
            'prolonged_count': prolonged_count
        }

    def _calculate_second_month_coefficient(self, prolongations_df, financial_df, month):
        """Расчет коэффициента пролонгации во второй месяц"""
        # Находим предыдущий месяц
        prev_month = None
        for m, next_m in self.next_month_map.items():
            if next_m == month:
                prev_month = m
                break

        if not prev_month:
            return 0, {'total_amount': 0, 'prolonged_amount': 0}

        prev_completed = prolongations_df[prolongations_df['month'] == prev_month]

        total_amount = 0
        prolonged_amount = 0

        for _, project in prev_completed.iterrows():
            project_id = project['id']
            project_financial = financial_df[financial_df['id'] == project_id]

            if len(project_financial) == 0:
                continue

            first_month_after = self.next_month_map[prev_month]
            first_month_amount = project_financial[first_month_after].iloc[
                0] if first_month_after in project_financial.columns else 0

            # Если в первый месяц не было отгрузки
            if first_month_amount == 0:
                last_month_amount = project_financial[prev_month].iloc[
                    0] if prev_month in project_financial.columns else 0
                second_month_amount = project_financial[month].iloc[0] if month in project_financial.columns else 0

                total_amount += last_month_amount
                if second_month_amount > 0:
                    prolonged_amount += second_month_amount

        coefficient = prolonged_amount / total_amount if total_amount > 0 else 0

        return coefficient, {
            'total_amount': total_amount,
            'prolonged_amount': prolonged_amount
        }

    def calculate_manager_coefficients(self, prolongations_df, financial_df):
        """Расчет коэффициентов по менеджерам"""
        managers = prolongations_df['AM'].unique()
        manager_results = []

        for manager in managers:
            if pd.isna(manager) or manager == 'без А/М':
                continue

            manager_data = self._calculate_single_manager_coefficients(
                prolongations_df, financial_df, manager
            )
            manager_results.append(manager_data)

        return manager_results

    def _calculate_single_manager_coefficients(self, prolongations_df, financial_df, manager):
        """Расчет коэффициентов для одного менеджера"""
        manager_projects = prolongations_df[prolongations_df['AM'] == manager]

        total_first_numerator = 0
        total_first_denominator = 0
        total_second_numerator = 0
        total_second_denominator = 0

        monthly_coefficients = []

        for month in self.months_2023:
            if month not in self.next_month_map:
                continue

            next_month = self.next_month_map[month]

            # Коэффициент первого месяца
            month_first_data = self._calculate_manager_month_coefficient(
                manager_projects, financial_df, month, next_month, 'first'
            )

            # Коэффициент второго месяца
            month_second_data = self._calculate_manager_month_coefficient(
                manager_projects, financial_df, month, next_month, 'second'
            )

            total_first_numerator += month_first_data['numerator']
            total_first_denominator += month_first_data['denominator']
            total_second_numerator += month_second_data['numerator']
            total_second_denominator += month_second_data['denominator']

            monthly_coefficients.append({
                'month': month,
                'coeff_first': month_first_data['coefficient'],
                'coeff_second': month_second_data['coefficient'],
                'projects_count': month_first_data['project_count']
            })

        # Годовые коэффициенты
        yearly_coeff_first = total_first_numerator / total_first_denominator if total_first_denominator > 0 else 0
        yearly_coeff_second = total_second_numerator / total_second_denominator if total_second_denominator > 0 else 0

        return {
            'manager': manager,
            'yearly_coeff_first': yearly_coeff_first,
            'yearly_coeff_second': yearly_coeff_second,
            'total_projects': len(manager_projects),
            'monthly_data': monthly_coefficients,
            'total_first_numerator': total_first_numerator,
            'total_first_denominator': total_first_denominator,
            'total_second_numerator': total_second_numerator,
            'total_second_denominator': total_second_denominator
        }

    def _calculate_manager_month_coefficient(self, manager_projects, financial_df, month, next_month, coeff_type):
        """Расчет коэффициента для менеджера за конкретный месяц"""
        if coeff_type == 'first':
            completed_projects = manager_projects[manager_projects['month'] == month]

            numerator = 0
            denominator = 0

            for _, project in completed_projects.iterrows():
                project_id = project['id']
                project_financial = financial_df[financial_df['id'] == project_id]

                if len(project_financial) == 0:
                    continue

                last_month_amount = project_financial[month].iloc[0] if month in project_financial.columns else 0
                next_month_amount = project_financial[next_month].iloc[
                    0] if next_month in project_financial.columns else 0

                denominator += last_month_amount
                if next_month_amount > 0:
                    numerator += next_month_amount

            coefficient = numerator / denominator if denominator > 0 else 0

            return {
                'numerator': numerator,
                'denominator': denominator,
                'coefficient': coefficient,
                'project_count': len(completed_projects)
            }

        else:  # second month coefficient
            prev_month = None
            for m, next_m in self.next_month_map.items():
                if next_m == month:
                    prev_month = m
                    break

            if not prev_month:
                return {'numerator': 0, 'denominator': 0, 'coefficient': 0, 'project_count': 0}

            prev_completed = manager_projects[manager_projects['month'] == prev_month]

            numerator = 0
            denominator = 0

            for _, project in prev_completed.iterrows():
                project_id = project['id']
                project_financial = financial_df[financial_df['id'] == project_id]

                if len(project_financial) == 0:
                    continue

                first_month_after = self.next_month_map[prev_month]
                first_month_amount = project_financial[first_month_after].iloc[
                    0] if first_month_after in project_financial.columns else 0

                if first_month_amount == 0:
                    last_month_amount = project_financial[prev_month].iloc[
                        0] if prev_month in project_financial.columns else 0
                    second_month_amount = project_financial[month].iloc[0] if month in project_financial.columns else 0

                    denominator += last_month_amount
                    if second_month_amount > 0:
                        numerator += second_month_amount

            coefficient = numerator / denominator if denominator > 0 else 0

            return {
                'numerator': numerator,
                'denominator': denominator,
                'coefficient': coefficient,
                'project_count': len(prev_completed)
            }