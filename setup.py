import os


def create_structure():
    folders = [
        'src',
        'data',
        'outputs/charts',
        'outputs/reports'
    ]

    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"📁 Создана папка: {folder}")

    with open('src/__init__.py', 'w') as f:
        f.write('# Package initialization\n')

    print("\n✅ Структура проекта создана!")


if __name__ == "__main__":
    create_structure()