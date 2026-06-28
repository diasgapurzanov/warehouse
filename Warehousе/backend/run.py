import subprocess
import sys
import os

def check_install(package):
    """Проверяет, установлен ли пакет"""
    try:
        __import__(package)
        return True
    except ImportError:
        return False

def install_packages():
    """Устанавливает необходимые пакеты"""
    packages = [
        "fastapi",
        "uvicorn",
        "sqlalchemy",
        "python-jose",
        "passlib",
        "bcrypt",
        "python-multipart"
    ]
    
    print("📦 Проверка и установка пакетов...")
    
    for package in packages:
        # Упрощенное имя для импорта
        import_name = package.replace("-", "_")
        if package == "python-jose":
            import_name = "jose"
        elif package == "python-multipart":
            import_name = "multipart"
        
        if not check_install(import_name):
            print(f"📥 Установка {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        else:
            print(f"✅ {package} уже установлен")
    
    print("✅ Все пакеты установлены!")

def run_server():
    """Запускает сервер"""
    print("\n🚀 Запуск сервера...")
    print("📍 Сервер будет доступен по адресу: http://localhost:8000")
    print("📚 Документация API: http://localhost:8000/docs")
    print("🔑 Логин: admin | Пароль: admin123")
    print("\n" + "="*50 + "\n")
    
    # Запускаем uvicorn
    subprocess.run([sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"])

if __name__ == "__main__":
    # Меняем директорию на папку с main.py
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    print("📦 Система управления складом")
    print("="*50)
    
    # Устанавливаем пакеты
    install_packages()
    
    # Запускаем сервер
    run_server()