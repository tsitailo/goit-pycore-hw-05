"""
Тести для модуля handlers.py з правильною перевіркою exceptions
"""

import pytest
from assistant_bot.contacts import ContactBook
from assistant_bot.handlers import (
    add_contact,
    change_contact,
    show_phone,
    show_all,
    input_error
)


class TestInputErrorDecorator:
    """Тести для декоратора input_error."""

    def test_decorator_catches_index_error(self):
        """Тест: декоратор ловить IndexError."""
        @input_error
        def test_func(args):
            return args[0]  # Викличе IndexError якщо список порожній

        result = test_func([])
        assert result == "Enter the argument for the command"

    def test_decorator_catches_value_error_from_unpacking(self):
        """Тест: декоратор ловить ValueError при unpacking."""
        @input_error
        def test_func(args):
            name, phone = args  # Викличе ValueError якщо недостатньо елементів
            return name

        result = test_func([])
        assert result == "Give me name and phone please."

    def test_decorator_catches_value_error_from_unpacking_one_arg(self):
        """Тест: декоратор ловить ValueError при unpacking з одним аргументом."""
        @input_error
        def test_func(args):
            name, phone = args
            return name

        result = test_func(["OnlyOne"])
        assert result == "Give me name and phone please."

    def test_decorator_catches_key_error(self):
        """Тест: декоратор ловить KeyError."""
        @input_error
        def test_func(contacts):
            raise KeyError("test_contact")

        result = test_func({})
        assert result == "Contact not found."

    def test_decorator_catches_value_error(self):
        """Тест: декоратор ловить ValueError."""
        @input_error
        def test_func():
            raise ValueError("test error")

        result = test_func()
        assert result == "Give me name and phone please."

    def test_decorator_catches_generic_exception(self):
        """Тест: декоратор ловить загальні винятки."""
        @input_error
        def test_func():
            raise Exception("Custom error")

        result = test_func()
        assert "Error:" in result
        assert "Custom error" in result

    def test_decorator_returns_function_result_on_success(self):
        """Тест: декоратор повертає результат при успіху."""
        @input_error
        def test_func():
            return "Success"

        result = test_func()
        assert result == "Success"

    def test_decorator_preserves_function_name(self):
        """Тест: декоратор зберігає ім'я функції (через @wraps)."""
        @input_error
        def test_function():
            pass

        assert test_function.__name__ == "test_function"

    def test_decorator_with_args_and_kwargs(self):
        """Тест: декоратор працює з args та kwargs."""
        @input_error
        def test_func(*args, **kwargs):
            if not args:
                raise IndexError("No args")
            return args[0]

        result = test_func()
        assert result == "Enter the argument for the command"

    def test_decorator_passes_through_successful_execution(self):
        """Тест: декоратор не втручається при успішному виконанні."""
        @input_error
        def test_func(a, b):
            return a + b

        result = test_func(2, 3)
        assert result == 5


class TestAddContact:
    """Тести для функції add_contact."""

    @pytest.fixture
    def contact_book(self):
        """Fixture для створення нової книги контактів."""
        return ContactBook()

    # Успішні сценарії
    def test_add_contact_success(self, contact_book):
        """Тест: успішне додавання контакту."""
        result = add_contact(["John", "1234567890"], contact_book)
        assert result == "Contact added."
        assert contact_book.get_phone("John") == "1234567890"

    def test_add_multiple_contacts(self, contact_book):
        """Тест: додавання декількох контактів."""
        result1 = add_contact(["John", "1111111111"], contact_book)
        result2 = add_contact(["Alice", "2222222222"], contact_book)

        assert result1 == "Contact added."
        assert result2 == "Contact added."
        assert len(contact_book.get_all()) == 2

    def test_add_contact_with_long_phone(self, contact_book):
        """Тест: додавання контакту з довгим номером."""
        result = add_contact(["John", "+380501234567890"], contact_book)
        assert result == "Contact added."
        assert contact_book.get_phone("John") == "+380501234567890"

    def test_add_contact_with_special_chars(self, contact_book):
        """Тест: додавання контакту зі спеціальними символами."""
        result = add_contact(["John-Doe", "+380-50-123-45-67"], contact_book)
        assert result == "Contact added."

    # Помилкові сценарії - ValueError (при unpacking)
    def test_add_contact_no_arguments(self, contact_book):
        """Тест: виклик без аргументів викликає ValueError при unpacking."""
        result = add_contact([], contact_book)
        # name, phone = [] викликає ValueError: not enough values to unpack
        assert result == "Give me name and phone please."
        assert len(contact_book.get_all()) == 0

    def test_add_contact_one_argument(self, contact_book):
        """Тест: виклик з одним аргументом викликає ValueError при unpacking."""
        result = add_contact(["John"], contact_book)
        # name, phone = ["John"] викликає ValueError: not enough values to unpack
        assert result == "Give me name and phone please."
        assert len(contact_book.get_all()) == 0

    # Помилкові сценарії - ValueError (існуючий контакт)
    def test_add_existing_contact_raises_value_error(self, contact_book):
        """Тест: додавання існуючого контакту викликає ValueError через декоратор."""
        add_contact(["John", "1234567890"], contact_book)
        result = add_contact(["John", "0987654321"], contact_book)

        assert result == "Give me name and phone please."
        # Перевіряємо, що номер не змінився
        assert contact_book.get_phone("John") == "1234567890"

    def test_add_duplicate_contact_multiple_times(self, contact_book):
        """Тест: кілька спроб додати той самий контакт."""
        add_contact(["John", "111"], contact_book)

        result1 = add_contact(["John", "222"], contact_book)
        result2 = add_contact(["John", "333"], contact_book)

        assert result1 == "Give me name and phone please."
        assert result2 == "Give me name and phone please."
        assert contact_book.get_phone("John") == "111"

    # Крайні випадки
    def test_add_contact_empty_name(self, contact_book):
        """Тест: додавання контакту з порожнім ім'ям."""
        result = add_contact(["", "1234567890"], contact_book)
        assert result == "Contact added."
        assert contact_book.get_phone("") == "1234567890"

    def test_add_contact_empty_phone(self, contact_book):
        """Тест: додавання контакту з порожнім телефоном."""
        result = add_contact(["John", ""], contact_book)
        assert result == "Contact added."
        assert contact_book.get_phone("John") == ""

    def test_add_contact_with_spaces_in_args(self, contact_book):
        """Тест: аргументи з пробілами обробляються окремо."""
        result = add_contact(["John", "Doe"], contact_book)
        assert result == "Contact added."
        # "John" - ім'я, "Doe" - "телефон"
        assert contact_book.get_phone("John") == "Doe"

    def test_add_contact_too_many_arguments(self, contact_book):
        """Тест: зайві аргументи викликають ValueError при unpacking."""
        result = add_contact(["John", "123", "extra", "args"], contact_book)
        # name, phone = ["John", "123", "extra", "args"]
        # викликає ValueError: too many values to unpack
        assert result == "Give me name and phone please."

    # Перевірка стану після помилки
    def test_add_contact_book_unchanged_after_error(self, contact_book):
        """Тест: книга контактів не змінюється після помилки."""
        add_contact(["John", "123"], contact_book)
        original_size = len(contact_book.get_all())

        # Спроба додати існуючий контакт
        add_contact(["John", "456"], contact_book)

        assert len(contact_book.get_all()) == original_size
        assert contact_book.get_phone("John") == "123"


class TestChangeContact:
    """Тести для функції change_contact."""

    @pytest.fixture
    def contact_book(self):
        """Fixture для створення книги з контактами."""
        book = ContactBook()
        book.add("John", "1234567890")
        book.add("Alice", "0987654321")
        return book

    # Успішні сценарії
    def test_change_existing_contact(self, contact_book):
        """Тест: зміна існуючого контакту."""
        result = change_contact(["John", "5555555555"], contact_book)
        assert result == "Contact updated."
        assert contact_book.get_phone("John") == "5555555555"

    def test_change_preserves_other_contacts(self, contact_book):
        """Тест: зміна не впливає на інші контакти."""
        original_phone = contact_book.get_phone("Alice")
        change_contact(["John", "5555555555"], contact_book)
        assert contact_book.get_phone("Alice") == original_phone

    def test_change_contact_multiple_times(self, contact_book):
        """Тест: кілька змін одного контакту."""
        change_contact(["John", "111"], contact_book)
        assert contact_book.get_phone("John") == "111"

        change_contact(["John", "222"], contact_book)
        assert contact_book.get_phone("John") == "222"

        change_contact(["John", "333"], contact_book)
        assert contact_book.get_phone("John") == "333"

    # Помилкові сценарії - KeyError
    def test_change_non_existing_contact_raises_key_error(self, contact_book):
        """Тест: зміна неіснуючого контакту викликає KeyError через декоратор."""
        result = change_contact(["Bob", "5555555555"], contact_book)
        assert result == "Contact not found."
        assert contact_book.get_phone("Bob") is None

    def test_change_contact_case_sensitive(self, contact_book):
        """Тест: пошук чутливий до регістру - викликає KeyError."""
        result = change_contact(["john", "5555555555"], contact_book)
        assert result == "Contact not found."
        # Оригінальний контакт не змінився
        assert contact_book.get_phone("John") == "1234567890"

    # Помилкові сценарії - ValueError (при unpacking)
    def test_change_contact_no_arguments(self, contact_book):
        """Тест: виклик без аргументів викликає ValueError при unpacking."""
        result = change_contact([], contact_book)
        assert result == "Give me name and phone please."

    def test_change_contact_one_argument(self, contact_book):
        """Тест: виклик з одним аргументом викликає ValueError при unpacking."""
        result = change_contact(["John"], contact_book)
        assert result == "Give me name and phone please."

    # Порожня книга
    def test_change_contact_empty_book(self):
        """Тест: зміна контакту в порожній книзі викликає KeyError."""
        empty_book = ContactBook()
        result = change_contact(["John", "1234567890"], empty_book)
        assert result == "Contact not found."

    # Крайні випадки
    def test_change_to_empty_phone(self, contact_book):
        """Тест: зміна телефону на порожній."""
        result = change_contact(["John", ""], contact_book)
        assert result == "Contact updated."
        assert contact_book.get_phone("John") == ""

    def test_change_empty_name_contact(self, contact_book):
        """Тест: зміна контакту з порожнім ім'ям."""
        contact_book.add("", "999")
        result = change_contact(["", "888"], contact_book)
        assert result == "Contact updated."
        assert contact_book.get_phone("") == "888"

    def test_change_with_extra_arguments(self, contact_book):
        """Тест: зайві аргументи викликають ValueError при unpacking."""
        result = change_contact(["John", "999", "extra"], contact_book)
        # name, phone = ["John", "999", "extra"]
        # викликає ValueError: too many values to unpack
        assert result == "Give me name and phone please."


class TestShowPhone:
    """Тести для функції show_phone."""

    @pytest.fixture
    def contact_book(self):
        """Fixture для створення книги з контактами."""
        book = ContactBook()
        book.add("John", "1234567890")
        book.add("Alice", "0987654321")
        return book

    # Успішні сценарії
    def test_show_phone_existing_contact(self, contact_book):
        """Тест: показ телефону існуючого контакту."""
        result = show_phone(["John"], contact_book)
        assert result == "1234567890"

    def test_show_phone_another_contact(self, contact_book):
        """Тест: показ телефону іншого контакту."""
        result = show_phone(["Alice"], contact_book)
        assert result == "0987654321"

    def test_show_phone_returns_string(self, contact_book):
        """Тест: функція повертає рядок."""
        result = show_phone(["John"], contact_book)
        assert isinstance(result, str)

    # Помилкові сценарії - KeyError
    def test_show_phone_non_existing_contact_raises_key_error(self, contact_book):
        """Тест: показ телефону неіснуючого контакту викликає KeyError."""
        result = show_phone(["Bob"], contact_book)
        assert result == "Contact not found."

    def test_show_phone_case_sensitive(self, contact_book):
        """Тест: пошук чутливий до регістру - викликає KeyError."""
        result = show_phone(["john"], contact_book)
        assert result == "Contact not found."

    # Помилкові сценарії - IndexError
    def test_show_phone_no_arguments(self, contact_book):
        """Тест: виклик без аргументів викликає IndexError."""
        result = show_phone([], contact_book)
        assert result == "Enter the argument for the command"

    # Порожня книга
    def test_show_phone_empty_book(self):
        """Тест: показ телефону в порожній книзі викликає KeyError."""
        empty_book = ContactBook()
        result = show_phone(["John"], empty_book)
        assert result == "Contact not found."

    # Крайні випадки
    def test_show_phone_empty_name(self, contact_book):
        """Тест: показ телефону контакту з порожнім ім'ям."""
        contact_book.add("", "999")
        result = show_phone([""], contact_book)
        assert result == "999"

    def test_show_phone_with_multiple_arguments(self, contact_book):
        """Тест: виклик з декількома аргументами (використовує перший)."""
        result = show_phone(["John", "extra", "args"], contact_book)
        assert result == "1234567890"

    def test_show_phone_empty_phone_number(self, contact_book):
        """Тест: показ порожнього номера телефону."""
        contact_book.add("Empty", "")
        result = show_phone(["Empty"], contact_book)
        assert result == ""


class TestShowAll:
    """Тести для функції show_all."""

    @pytest.fixture
    def contact_book(self):
        """Fixture для створення книги з контактами."""
        book = ContactBook()
        book.add("John", "1234567890")
        book.add("Alice", "0987654321")
        book.add("Bob", "5555555555")
        return book

    # Успішні сценарії
    def test_show_all_with_contacts(self, contact_book):
        """Тест: показ всіх контактів."""
        result = show_all(contact_book)
        assert "John: 1234567890" in result
        assert "Alice: 0987654321" in result
        assert "Bob: 5555555555" in result

    def test_show_all_format(self, contact_book):
        """Тест: формат виведення (кожен контакт на новому рядку)."""
        result = show_all(contact_book)
        lines = result.split("\n")
        assert len(lines) == 3

        for line in lines:
            assert ":" in line
            parts = line.split(":")
            assert len(parts) == 2

    def test_show_all_single_contact(self):
        """Тест: показ єдиного контакту."""
        book = ContactBook()
        book.add("John", "1234567890")
        result = show_all(book)
        assert result == "John: 1234567890"

    def test_show_all_returns_string(self, contact_book):
        """Тест: функція повертає рядок."""
        result = show_all(contact_book)
        assert isinstance(result, str)

    # Порожня книга
    def test_show_all_empty_book(self):
        """Тест: показ порожньої книги."""
        empty_book = ContactBook()
        result = show_all(empty_book)
        assert result == "No contacts saved."

    def test_show_all_empty_book_after_clear(self, contact_book):
        """Тест: показ після очищення книги."""
        contact_book.contacts.clear()
        result = show_all(contact_book)
        assert result == "No contacts saved."

    # Крайні випадки
    def test_show_all_with_empty_values(self):
        """Тест: показ контактів з порожніми значеннями."""
        book = ContactBook()
        book.contacts["John"] = ""
        book.contacts["Alice"] = "123"

        result = show_all(book)
        assert "John: " in result
        assert "Alice: 123" in result
        lines = result.split("\n")
        assert len(lines) == 2

    def test_show_all_large_book(self):
        """Тест: показ великої кількості контактів."""
        book = ContactBook()
        for i in range(100):
            book.add(f"Contact{i}", f"{i:010d}")

        result = show_all(book)
        lines = result.split("\n")
        assert len(lines) == 100

    def test_show_all_special_characters(self):
        """Тест: показ контактів зі спеціальними символами."""
        book = ContactBook()
        book.add("John-Doe", "+380-50-123")
        book.add("Test_User", "555-5555")

        result = show_all(book)
        assert "John-Doe: +380-50-123" in result
        assert "Test_User: 555-5555" in result

    def test_show_all_unicode_characters(self):
        """Тест: показ контактів з Unicode символами."""
        book = ContactBook()
        book.add("Іван", "+380501234567")
        book.add("Марія", "+380509876543")

        result = show_all(book)
        assert "Іван: +380501234567" in result
        assert "Марія: +380509876543" in result


class TestIntegration:
    """Інтеграційні тести для всіх handlers з перевіркою exceptions."""

    def test_complete_workflow_with_error_handling(self):
        """Тест: повний робочий процес з обробкою помилок."""
        book = ContactBook()

        # Спроба показати телефон у порожній книзі - KeyError
        result = show_phone(["John"], book)
        assert result == "Contact not found."

        # Спроба змінити контакт у порожній книзі - KeyError
        result = change_contact(["John", "123"], book)
        assert result == "Contact not found."

        # Додаємо контакт успішно
        result = add_contact(["John", "1234567890"], book)
        assert result == "Contact added."

        # Спроба додати той самий контакт - ValueError
        result = add_contact(["John", "0987654321"], book)
        assert result == "Give me name and phone please."

        # Перевіряємо, що оригінальний контакт не змінився
        result = show_phone(["John"], book)
        assert result == "1234567890"

        # Змінюємо контакт успішно
        result = change_contact(["John", "5555555555"], book)
        assert result == "Contact updated."

        # Перевіряємо зміни
        result = show_phone(["John"], book)
        assert result == "5555555555"

    def test_index_error_scenarios(self):
        """Тест: IndexError тільки для show_phone без аргументів."""
        book = ContactBook()

        # phone без аргументів - IndexError
        result = show_phone([], book)
        assert result == "Enter the argument for the command"

    def test_value_error_scenarios(self):
        """Тест: всі сценарії ValueError."""
        book = ContactBook()

        # add без аргументів - ValueError (unpacking)
        result = add_contact([], book)
        assert result == "Give me name and phone please."

        # add з одним аргументом - ValueError (unpacking)
        result = add_contact(["John"], book)
        assert result == "Give me name and phone please."

        # change без аргументів - ValueError (unpacking)
        result = change_contact([], book)
        assert result == "Give me name and phone please."

        # change з одним аргументом - ValueError (unpacking)
        result = change_contact(["John"], book)
        assert result == "Give me name and phone please."

        # add існуючого контакту - ValueError
        book.add("John", "123")
        result = add_contact(["John", "456"], book)
        assert result == "Give me name and phone please."

    def test_key_error_scenarios(self):
        """Тест: всі сценарії KeyError."""
        book = ContactBook()
        book.add("John", "123")

        # phone для неіснуючого контакту
        result = show_phone(["Alice"], book)
        assert result == "Contact not found."

        # change для неіснуючого контакту
        result = change_contact(["Alice", "456"], book)
        assert result == "Contact not found."

    @pytest.mark.parametrize("command,args,expected_error", [
        ("add", [], "Give me name and phone please."),
        ("add", ["John"], "Give me name and phone please."),
        ("change", [], "Give me name and phone please."),
        ("change", ["John"], "Give me name and phone please."),
        ("phone", [], "Enter the argument for the command"),
    ])
    def test_various_error_scenarios(self, command, args, expected_error):
        """Параметризований тест різних помилкових сценаріїв."""
        book = ContactBook()

        handlers = {
            "add": add_contact,
            "change": change_contact,
            "phone": show_phone,
        }

        result = handlers[command](args, book)
        assert result == expected_error

    def test_sequential_operations_with_exceptions(self):
        """Тест: послідовні операції з винятками."""
        book = ContactBook()

        # 1. Спроба без аргументів - ValueError (unpacking)
        assert add_contact([], book) == "Give me name and phone please."

        # 2. Успішне додавання
        assert add_contact(["John", "111"], book) == "Contact added."

        # 3. Спроба додати знову - ValueError
        assert add_contact(["John", "222"], book) == "Give me name and phone please."

        # 4. Успішна зміна
        assert change_contact(["John", "333"], book) == "Contact updated."

        # 5. Спроба змінити неіснуючий - KeyError
        assert change_contact(["Alice", "444"], book) == "Contact not found."

        # 6. Успішний показ
        assert show_phone(["John"], book) == "333"

        # 7. Спроба показати неіснуючий - KeyError
        assert show_phone(["Alice"], book) == "Contact not found."

        # 8. Спроба показати без аргументів - IndexError
        assert show_phone([], book) == "Enter the argument for the command"

        # 9. Показати всі
        result = show_all(book)
        assert "John: 333" in result