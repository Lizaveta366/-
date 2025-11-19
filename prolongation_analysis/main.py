# -*- coding: utf-8 -*-
import os
import sys

sys.path.append("src")

try:
    from data_loader import DataLoader
    from calculator import ProlongationCalculator
    from visualizer import DataVisualizer
    from reporter import generate_prolongation_report

    print("=== АНАЛИЗ ПРОЛОНГАЦИЙ ===")

    # Создаем директории
    if not os.path.exists("outputs"):
        os.makedirs("outputs")
    if not os.path.exists("outputs/charts"):
        os.makedirs("outputs/charts")
    if not os.path.exists("outputs/reports"):
        os.makedirs("outputs/reports")

    print("1. Загрузка данных...")
    loader = DataLoader()

    # Загружаем данные
    loader.load_data('data/prolongations.csv', 'data/financial_data.csv')
    prolongations = loader.prolongations
    financial = loader.financial_data

    print(f"   - Пролонгаций: {len(prolongations)}")
    print(f"   - Финансовых записей: {len(financial)}")

    print("2. Расчет метрик...")
    calculator = ProlongationCalculator()

    # Используем существующие методы
    monthly_metrics = calculator.calculate_monthly_coefficients(prolongations, financial)
    manager_metrics = calculator.calculate_manager_coefficients(prolongations, financial)

    # Создаем общий словарь метрик
    metrics = {
        'monthly': monthly_metrics,
        'manager': manager_metrics,
        'total_prolongations': len(prolongations),
        'total_financial': len(financial)
    }

    print("   - Метрики рассчитаны")

    print("3. Создание графиков...")
    visualizer = DataVisualizer()

    # Создаем графики по одному с обработкой ошибок
    try:
        visualizer.create_monthly_trend_chart(monthly_metrics, "outputs/charts/")
        print("   - График месячного тренда создан")
    except Exception as e:
        print(f"   - Ошибка месячного графика: {e}")

    try:
        visualizer.create_manager_comparison_chart(manager_metrics, "outputs/charts/")
        print("   - График сравнения менеджеров создан")
    except Exception as e:
        print(f"   - Ошибка графика менеджеров: {e}")

    try:
        visualizer.create_heatmap(metrics, "outputs/charts/")
        print("   - Heatmap создан")
    except Exception as e:
        print(f"   - Ошибка heatmap: {e}")

    try:
        visualizer.create_summary_dashboard(metrics, "outputs/charts/")
        print("   - Дашборд создан")
    except Exception as e:
        print(f"   - Ошибка дашборда: {e}")

    print("   - Создание графиков завершено")

    print("4. Генерация отчетов...")
    try:
        generate_prolongation_report(metrics, "outputs/reports/")
        print("   - Отчеты сгенерированы")
    except Exception as e:
        print(f"   - Ошибка отчетов: {e}")

    print("✅ Анализ завершен!")
    print("📊 Результаты в папке outputs/")

except Exception as e:
    print(f"❌ Ошибка: {e}")
    import traceback

    traceback.print_exc()