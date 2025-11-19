import matplotlib.pyplot as plt
import os
import numpy as np

class DataVisualizer:
    def __init__(self):
        self.colors = ["#2E86AB", "#A23B72", "#F18F01"]
    
    def create_manager_comparison_chart(self, manager_data, output_path):
        try:
            print("Создание графика менеджеров...")
            
            # Извлекаем данные
            managers = [m["manager"] for m in manager_data]
            yearly_coeff_first = [m["yearly_coeff_first"] for m in manager_data]
            total_projects = [m["total_projects"] for m in manager_data]
            
            # Создаем график
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
            
            # График коэффициентов
            ax1.bar(managers, yearly_coeff_first, color=self.colors[0], alpha=0.7)
            ax1.set_xticklabels(managers, rotation=45)
            ax1.set_title("Коэффициенты по менеджерам")
            
            # График количества проектов
            ax2.bar(managers, total_projects, color=self.colors[1], alpha=0.7)
            ax2.set_xticklabels(managers, rotation=45)
            ax2.set_title("Количество проектов по менеджерам")
            
            plt.tight_layout()
            
            # Сохраняем
            os.makedirs(output_path, exist_ok=True)
            file_path = os.path.join(output_path, "manager_comparison.png")
            plt.savefig(file_path)
            plt.close()
            
            if os.path.exists(file_path):
                print(f"График сохранен: {file_path}")
                return file_path
            else:
                print("Ошибка: файл не создан")
                return None
                
        except Exception as e:
            print(f"Ошибка: {e}")
            return None
    
    def create_monthly_trend_chart(self, monthly_data, output_path):
        print("Месячный график временно отключен")
        return None
    
    def create_heatmap(self, metrics, output_path):
        print("Heatmap временно отключен")
        return None
    
    def create_summary_dashboard(self, metrics, output_path):
        print("Дашборд временно отключен")
        return None
