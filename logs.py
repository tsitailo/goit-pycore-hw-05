import sys
import pytest
from typing import Dict, List


def parse_log_line(line: str) -> Dict[str, str]:
    """
    Парсить рядок логу та повертає словник з компонентами.

    Args:
        line: Рядок з лог-файлу

    Returns:
        Словник з ключами 'date', 'time', 'level', 'message'
    """
    try:
        parts = line.strip().split(' ', 3)
        if len(parts) >= 4:
            return {
                'date': parts[0],
                'time': parts[1],
                'level': parts[2],
                'message': parts[3]
            }
        return {}
    except Exception as e:
        print(f"Помилка парсингу рядка: {line}. Помилка: {e}")
        return {}


def load_logs(file_path: str) -> List[Dict[str, str]]:
    """
    Завантажує та парсить лог-файл.

    Args:
        file_path: Шлях до лог-файлу

    Returns:
        Список словників з розпарсеними логами
    """
    logs = []

    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            logs = [parse_log_line(line) for line in file if line.strip()]
            logs = list(filter(lambda log: log, logs))

    except FileNotFoundError:
        print(f"Помилка: Файл '{file_path}' не знайдено.")
        sys.exit(1)
    except PermissionError:
        print(f"Помилка: Немає прав доступу до файлу '{file_path}'.")
        sys.exit(1)
    except Exception as e:
        print(f"Помилка при читанні файлу: {e}")
        sys.exit(1)

    return logs


def filter_logs_by_level(logs: List[Dict[str, str]], level: str) -> List[Dict[str, str]]:
    """
    Фільтрує логи за вказаним рівнем логування.

    Args:
        logs: Список логів
        level: Рівень логування для фільтрації

    Returns:
        Відфільтрований список логів
    """
    return list(filter(lambda log: log.get('level', '').upper() == level.upper(), logs))


def count_logs_by_level(logs: List[Dict[str, str]]) -> Dict[str, int]:
    """
    Підраховує кількість записів для кожного рівня логування.

    Args:
        logs: Список логів

    Returns:
        Словник з кількістю записів для кожного рівня
    """
    counts = {}

    for log in logs:
        level = log.get('level', 'UNKNOWN')
        counts[level] = counts.get(level, 0) + 1

    level_order = ['INFO', 'DEBUG', 'ERROR', 'WARNING']
    sorted_counts = {level: counts.get(level, 0) for level in level_order if level in counts}

    for level in counts:
        if level not in sorted_counts:
            sorted_counts[level] = counts[level]

    return sorted_counts


def display_log_counts(counts: Dict[str, int]) -> None:
    """
    Форматує та виводить статистику логів у вигляді таблиці.

    Args:
        counts: Словник з кількістю записів для кожного рівня
    """
    print("\nРівень логування | Кількість")
    print("-----------------|----------")

    for level, count in counts.items():
        print(f"{level:<16} | {count}")


def display_filtered_logs(logs: List[Dict[str, str]], level: str) -> None:
    """
    Виводить детальну інформацію про логи певного рівня.

    Args:
        logs: Список відфільтрованих логів
        level: Рівень логування
    """
    print(f"\nДеталі логів для рівня '{level.upper()}':")

    for log in logs:
        print(f"{log['date']} {log['time']} - {log['message']}")


TEST_LOG_FILE = "test_logs.txt"

def create_test_log_file():
    """Creates a test log file with sample data."""
    test_logs = """2024-01-22 08:30:01 INFO User logged in successfully.
2024-01-22 08:45:23 DEBUG Attempting to connect to the database.
2024-01-22 09:00:45 ERROR Database connection failed.
2024-01-22 09:15:10 INFO Data export completed.
2024-01-22 10:30:55 WARNING Disk usage above 80%.
2024-01-22 11:05:00 DEBUG Starting data backup process.
2024-01-22 11:30:15 ERROR Backup process failed.
2024-01-22 12:00:00 INFO User logged out.
2024-01-22 12:45:05 DEBUG Checking system health.
2024-01-22 13:30:30 INFO Scheduled maintenance."""

    with open(TEST_LOG_FILE, 'w', encoding='utf-8') as f:
        f.write(test_logs)


def test_parse_log_line():
    line = "2024-01-22 08:30:01 INFO User logged in successfully."
    result = parse_log_line(line)
    assert result == {
        'date': '2024-01-22',
        'time': '08:30:01',
        'level': 'INFO',
        'message': 'User logged in successfully.'
    }


def test_load_logs():
    create_test_log_file()
    logs = load_logs(TEST_LOG_FILE)
    assert len(logs) == 10
    assert logs[0]['level'] == 'INFO'
    assert logs[0]['message'] == 'User logged in successfully.'


def test_filter_logs_by_level():
    create_test_log_file()
    logs = load_logs(TEST_LOG_FILE)
    info_logs = filter_logs_by_level(logs, 'INFO')
    assert len(info_logs) == 4
    assert all(log['level'] == 'INFO' for log in info_logs)


def test_count_logs_by_level():
    create_test_log_file()
    logs = load_logs(TEST_LOG_FILE)
    counts = count_logs_by_level(logs)
    assert counts == {
        'INFO': 4,
        'DEBUG': 3,
        'ERROR': 2,
        'WARNING': 1
    }


def get_expected_output(level=None):
    base_output = """\nРівень логування | Кількість
-----------------|----------
INFO             | 4
DEBUG            | 3
ERROR            | 2
WARNING          | 1"""

    if level == 'ERROR':
        base_output += """\n\nДеталі логів для рівня 'ERROR':
2024-01-22 09:00:45 - Database connection failed.
2024-01-22 11:30:15 - Backup process failed."""

    return base_output


def test_main_output_basic(capsys):
    create_test_log_file()
    sys.argv = ['main.py', TEST_LOG_FILE]
    main()
    captured = capsys.readouterr()
    assert captured.out.strip() == get_expected_output().strip()


def test_main_output_with_level(capsys):
    create_test_log_file()
    sys.argv = ['main.py', TEST_LOG_FILE, 'ERROR']
    main()
    captured = capsys.readouterr()
    assert captured.out.strip() == get_expected_output('ERROR').strip()


def main():
    """
    Головна функція скрипта.
    """
    # Перевірка аргументів командного рядка
    if len(sys.argv) < 2:
        print("Використання: python main.py <шлях_до_файлу> [рівень_логування]")
        print("Приклад: python main.py logfile.log")
        print("Приклад: python main.py logfile.log error")
        sys.exit(1)

    file_path = sys.argv[1]
    filter_level = sys.argv[2] if len(sys.argv) > 2 else None

    # Завантаження логів
    logs = load_logs(file_path)

    if not logs:
        print("Лог-файл порожній або не містить валідних записів.")
        sys.exit(1)

    # Підрахунок та відображення статистики
    counts = count_logs_by_level(logs)
    display_log_counts(counts)

    # Якщо вказано рівень для фільтрації
    if filter_level:
        filtered_logs = filter_logs_by_level(logs, filter_level)

        if filtered_logs:
            display_filtered_logs(filtered_logs, filter_level)
        else:
            print(f"\nЗаписів з рівнем '{filter_level.upper()}' не знайдено.")


if __name__ == "__main__":
    main()

if __name__ == "__main__":
    pytest.main([__file__])
