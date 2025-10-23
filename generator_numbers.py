import pytest
import re
from typing import Callable, Generator


def generator_numbers(text: str) -> Generator[float, None, None]:
    """
    Генератор для ідентифікації дійсних чисел у тексті.

    Знаходить числа, які чітко відокремлені пробілами з обох боків.
    """
    pattern = r'(?<!\S)(-?\d+\.?\d*|\.\d+)(?!\S)'

    matches = re.finditer(pattern, text)

    for match in matches:
        yield float(match.group(1))


def sum_profit(text: str, func: Callable[[str], Generator[float, None, None]]) -> float:
    """
    Підсумовує всі числа, знайдені генератором у тексті.
    """
    total = 0.0

    for number in func(text):
        total += number

    return total


def test_sum_profit_basic():
    text = "Дохід: 100 200 300"
    assert sum_profit(text, generator_numbers) == 600.0


def test_sum_profit_empty():
    assert sum_profit("", generator_numbers) == 0.0


def test_sum_profit_no_numbers():
    text = "Текст без чисел"
    assert sum_profit(text, generator_numbers) == 0.0


def test_sum_profit_float():
    text = "Числа 10.5 20.7 30.3"
    assert sum_profit(text, generator_numbers) == 61.5


def test_sum_profit_invalid_generator():
    with pytest.raises(TypeError):
        sum_profit("test", None)


def test_sum_profit_complex_text():
    text = "Загальний дохід працівника складається з декількох частин: 1000.01 як основний дохід, доповнений додатковими надходженнями 27.45 і 324.00 доларів."
    assert sum_profit(text, generator_numbers) == 1351.46


if __name__ == "__main__":
    pytest.main([__file__])
