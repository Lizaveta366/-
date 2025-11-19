# -*- coding: utf-8 -*-
import pandas as pd
import os
from datetime import datetime


def generate_prolongation_report(metrics, output_path):
    """Генерирует отчет по пролонгациям"""
    print(f"Генерация отчета в {output_path}")

    # Создаем отчет с правильной кодировкой
    report_content = f"""
ОТЧЕТ ПО ПРОЛОНГАЦИЯМ СОТРУДНИКОВ
Дата генерации: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

ОБЩАЯ СТАТИСТИКА:
- Общее количество пролонгаций: {metrics.get('total_prolongations', 'N/A')}
- Количество финансовых записей: {metrics.get('total_financial', 'N/A')}

АНАЛИЗ ПО МЕНЕДЖЕРАМ:
"""

    # Добавляем информацию по менеджерам
    if 'manager' in metrics:
        for manager in metrics['manager']:
            report_content += f"""
Менеджер: {manager['manager']}
- Коэффициент 1: {manager['yearly_coeff_first']:.2f}
- Коэффициент 2: {manager['yearly_coeff_second']:.2f}
- Количество проектов: {manager['total_projects']}
"""

    report_content += "\nОтчет сгенерирован автоматически."

    # Сохраняем отчет
    report_file = os.path.join(output_path, 'prolongation_report.txt')
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(report_content)

    print(f"✅ Отчет сохранен: {report_file}")
    return report_content