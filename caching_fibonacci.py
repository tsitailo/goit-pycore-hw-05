import pytest


def caching_fibonacci():
    """
    Створює функцію для обчислення чисел Фібоначчі з кешуванням результатів.

    Використовує замикання для збереження стану кешу між викликами,
    що значно оптимізує обчислення за рахунок уникнення повторних розрахунків.

    Returns:
        function: Функція fibonacci(n) для обчислення n-го числа Фібоначчі
    """
    cache = {}

    def fibonacci(n):
        """
        Обчислює n-те число Фібоначчі з використанням кешування.

        Args:
            n (int): Індекс числа Фібоначчі (n >= 0)

        Returns:
            int: n-те число Фібоначчі
        """
        if n <= 0:
            return 0
       
        if n == 1:
            return 1
        
        if n in cache:
            return cache[n]
    
        cache[n] = fibonacci(n - 1) + fibonacci(n - 2)
    
        return cache[n]

    return fibonacci


def test_fibonacci_base_cases():
    fib = caching_fibonacci()
    assert fib(0) == 0
    assert fib(1) == 1


def test_fibonacci_sequence():
    fib = caching_fibonacci()
    assert fib(2) == 1
    assert fib(3) == 2
    assert fib(4) == 3
    assert fib(5) == 5
    assert fib(6) == 8
    assert fib(7) == 13


def test_fibonacci_larger_numbers():
    fib = caching_fibonacci()
    assert fib(10) == 55
    assert fib(15) == 610
    assert fib(20) == 6765


def test_fibonacci_caching():
    fib = caching_fibonacci()
    # First call calculates the value
    result1 = fib(15)
    # Second call should return cached value
    result2 = fib(15)
    assert result1 == result2 == 610


def test_fibonacci_negative():
    fib = caching_fibonacci()
    assert fib(-1) == 0
    assert fib(-5) == 0


if __name__ == "__main__":
    pytest.main([__file__])
