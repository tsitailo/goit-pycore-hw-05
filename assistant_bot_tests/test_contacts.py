"""
Тести для модуля contacts.py
"""

import pytest
from assistant_bot.contacts import ContactBook


class TestContactBook:
    """Тести для класу ContactBook."""

    @pytest.fixture
    def contact_book(self):
        """Fixture для створення нової книги контактів перед кожним тестом."""
        return ContactBook()

    @pytest.fixture
    def filled_contact_book(self):
        """Fixture для створення заповненої книги контактів."""
        book = ContactBook()
        book.contacts = {
            "John": "1234567890",
            "Alice": "0987654321",
            "Bob": "5555555555"
        }
        return book

    # Тести для __init__
    def test_init_creates_empty_dict(self):
        """Тест: ініціалізація створює порожній словник."""
        book = ContactBook()
        assert book.contacts == {}
        assert isinstance(book.contacts, dict)

    # Тести для add()
    def test_add_new_contact(self, contact_book):
        """Тест: додавання нового контакту."""
        contact_book.add("John", "1234567890")
        assert "John" in contact_book.contacts
        assert contact_book.contacts["John"] == "1234567890"

    def test_add_multiple_contacts(self, contact_book):
        """Тест: додавання декількох контактів."""
        contact_book.add("John", "1234567890")
        contact_book.add("Alice", "0987654321")
        assert len(contact_book.contacts) == 2
        assert contact_book.contacts["John"] == "1234567890"
        assert contact_book.contacts["Alice"] == "0987654321"

    def test_add_existing_contact_raises_value_error(self, contact_book):
        """Тест: додавання існуючого контакту викликає ValueError."""
        contact_book.add("John", "1234567890")

        with pytest.raises(ValueError) as exc_info:
            contact_book.add("John", "0000000000")

        assert "already exists" in str(exc_info.value)
        # Перевіряємо, що оригінальний номер не змінився
        assert contact_book.contacts["John"] == "1234567890"

    def test_add_existing_contact_error_message(self, contact_book):
        """Тест: перевірка точного повідомлення про помилку."""
        contact_book.add("John", "1234567890")

        with pytest.raises(ValueError) as exc_info:
            contact_book.add("John", "9999999999")

        assert "Contact 'John' already exists" in str(exc_info.value)

    def test_add_contact_with_empty_name(self, contact_book):
        """Тест: додавання контакту з порожнім ім'ям."""
        contact_book.add("", "1234567890")
        assert "" in contact_book.contacts
        assert contact_book.contacts[""] == "1234567890"

    def test_add_contact_with_empty_phone(self, contact_book):
        """Тест: додавання контакту з порожнім телефоном."""
        contact_book.add("John", "")
        assert contact_book.contacts["John"] == ""

    def test_add_contact_with_special_characters(self, contact_book):
        """Тест: додавання контакту зі спеціальними символами."""
        contact_book.add("John-Doe", "+380-50-123-45-67")
        assert contact_book.contacts["John-Doe"] == "+380-50-123-45-67"

    def test_add_contact_with_unicode_characters(self, contact_book):
        """Тест: додавання контакту з Unicode символами."""
        contact_book.add("Іван", "+380501234567")
        assert contact_book.contacts["Іван"] == "+380501234567"

    # Тести для change()
    def test_change_existing_contact(self, filled_contact_book):
        """Тест: зміна існуючого контакту."""
        result = filled_contact_book.change("John", "9999999999")
        assert result is True
        assert filled_contact_book.contacts["John"] == "9999999999"

    def test_change_non_existing_contact(self, filled_contact_book):
        """Тест: зміна неіснуючого контакту."""
        result = filled_contact_book.change("NonExistent", "9999999999")
        assert result is False
        assert "NonExistent" not in filled_contact_book.contacts

    def test_change_in_empty_book(self, contact_book):
        """Тест: зміна контакту в порожній книзі."""
        result = contact_book.change("John", "1234567890")
        assert result is False
        assert len(contact_book.contacts) == 0

    def test_change_to_empty_phone(self, filled_contact_book):
        """Тест: зміна телефону на порожній."""
        result = filled_contact_book.change("John", "")
        assert result is True
        assert filled_contact_book.contacts["John"] == ""

    def test_change_preserves_other_contacts(self, filled_contact_book):
        """Тест: зміна одного контакту не впливає на інші."""
        original_alice = filled_contact_book.contacts["Alice"]
        original_bob = filled_contact_book.contacts["Bob"]

        filled_contact_book.change("John", "9999999999")

        assert filled_contact_book.contacts["Alice"] == original_alice
        assert filled_contact_book.contacts["Bob"] == original_bob

    def test_change_returns_boolean(self, filled_contact_book):
        """Тест: change завжди повертає bool."""
        result1 = filled_contact_book.change("John", "123")
        result2 = filled_contact_book.change("NonExistent", "456")

        assert isinstance(result1, bool)
        assert isinstance(result2, bool)

    # Тести для get_phone()
    def test_get_phone_existing_contact(self, filled_contact_book):
        """Тест: отримання телефону існуючого контакту."""
        phone = filled_contact_book.get_phone("John")
        assert phone == "1234567890"

    def test_get_phone_non_existing_contact(self, filled_contact_book):
        """Тест: отримання телефону неіснуючого контакту."""
        phone = filled_contact_book.get_phone("NonExistent")
        assert phone is None

    def test_get_phone_from_empty_book(self, contact_book):
        """Тест: отримання телефону з порожньої книги."""
        phone = contact_book.get_phone("John")
        assert phone is None

    def test_get_phone_case_sensitive(self, filled_contact_book):
        """Тест: пошук чутливий до регістру."""
        phone = filled_contact_book.get_phone("john")  # lowercase
        assert phone is None

    def test_get_phone_returns_correct_type(self, filled_contact_book):
        """Тест: get_phone повертає str або None."""
        phone1 = filled_contact_book.get_phone("John")
        phone2 = filled_contact_book.get_phone("NonExistent")

        assert isinstance(phone1, str) or phone1 is None
        assert phone2 is None

    def test_get_phone_with_empty_name(self, contact_book):
        """Тест: пошук контакту з порожнім ім'ям."""
        contact_book.add("", "1234567890")
        phone = contact_book.get_phone("")
        assert phone == "1234567890"

    # Тести для get_all()
    def test_get_all_returns_dict(self, filled_contact_book):
        """Тест: get_all повертає словник."""
        all_contacts = filled_contact_book.get_all()
        assert isinstance(all_contacts, dict)

    def test_get_all_returns_all_contacts(self, filled_contact_book):
        """Тест: get_all повертає всі контакти."""
        all_contacts = filled_contact_book.get_all()
        assert len(all_contacts) == 3
        assert "John" in all_contacts
        assert "Alice" in all_contacts
        assert "Bob" in all_contacts

    def test_get_all_empty_book(self, contact_book):
        """Тест: get_all для порожньої книги."""
        all_contacts = contact_book.get_all()
        assert all_contacts == {}
        assert isinstance(all_contacts, dict)

    def test_get_all_returns_same_reference(self, filled_contact_book):
        """Тест: get_all повертає посилання на оригінальний словник."""
        all_contacts = filled_contact_book.get_all()
        all_contacts["NewContact"] = "1111111111"
        # Перевіряємо, що зміни відображаються в оригіналі
        assert "NewContact" in filled_contact_book.contacts

    def test_get_all_content_is_correct(self, filled_contact_book):
        """Тест: вміст словника правильний."""
        all_contacts = filled_contact_book.get_all()
        assert all_contacts["John"] == "1234567890"
        assert all_contacts["Alice"] == "0987654321"
        assert all_contacts["Bob"] == "5555555555"

    # Тести для is_empty()
    def test_is_empty_true_for_new_book(self, contact_book):
        """Тест: нова книга порожня."""
        assert contact_book.is_empty() is True

    def test_is_empty_false_for_filled_book(self, filled_contact_book):
        """Тест: заповнена книга не порожня."""
        assert filled_contact_book.is_empty() is False

    def test_is_empty_after_adding_contact(self, contact_book):
        """Тест: is_empty після додавання контакту."""
        assert contact_book.is_empty() is True
        contact_book.add("John", "1234567890")
        assert contact_book.is_empty() is False

    def test_is_empty_after_clearing_contacts(self, filled_contact_book):
        """Тест: is_empty після очищення контактів."""
        filled_contact_book.contacts.clear()
        assert filled_contact_book.is_empty() is True

    def test_is_empty_returns_boolean(self, contact_book):
        """Тест: is_empty повертає bool."""
        result = contact_book.is_empty()
        assert isinstance(result, bool)

    def test_is_empty_with_single_contact(self, contact_book):
        """Тест: is_empty з одним контактом."""
        contact_book.add("John", "123")
        assert contact_book.is_empty() is False

    # Інтеграційні тести
    def test_full_workflow(self, contact_book):
        """Тест: повний робочий процес."""
        # Перевіряємо, що книга порожня
        assert contact_book.is_empty() is True

        # Додаємо контакти
        contact_book.add("John", "1111111111")
        contact_book.add("Alice", "2222222222")

        # Перевіряємо, що не порожня
        assert contact_book.is_empty() is False

        # Змінюємо контакт
        result = contact_book.change("John", "3333333333")
        assert result is True

        # Перевіряємо зміни
        assert contact_book.get_phone("John") == "3333333333"

        # Перевіряємо всі контакти
        all_contacts = contact_book.get_all()
        assert len(all_contacts) == 2
        assert all_contacts["John"] == "3333333333"
        assert all_contacts["Alice"] == "2222222222"

    def test_add_change_get_workflow(self, contact_book):
        """Тест: послідовність add -> change -> get."""
        contact_book.add("Test", "111")
        assert contact_book.get_phone("Test") == "111"

        contact_book.change("Test", "222")
        assert contact_book.get_phone("Test") == "222"

    def test_multiple_add_attempts_with_exception(self, contact_book):
        """Тест: кілька спроб додати той самий контакт."""
        contact_book.add("John", "111")

        # Перша спроба - має викинути ValueError
        with pytest.raises(ValueError):
            contact_book.add("John", "222")

        # Друга спроба - теж має викинути ValueError
        with pytest.raises(ValueError):
            contact_book.add("John", "333")

        # Перевіряємо, що номер залишився оригінальним
        assert contact_book.get_phone("John") == "111"

    # Стрес-тести
    def test_large_number_of_contacts(self, contact_book):
        """Тест: велика кількість контактів."""
        for i in range(1000):
            contact_book.add(f"Contact{i}", f"{i:010d}")

        assert len(contact_book.get_all()) == 1000
        assert contact_book.get_phone("Contact500") == "0000000500"

    def test_long_contact_name(self, contact_book):
        """Тест: дуже довге ім'я контакту."""
        long_name = "A" * 1000
        contact_book.add(long_name, "123")
        assert contact_book.get_phone(long_name) == "123"

    def test_long_phone_number(self, contact_book):
        """Тест: дуже довгий номер телефону."""
        long_phone = "1" * 1000
        contact_book.add("John", long_phone)
        assert contact_book.get_phone("John") == long_phone

    # Параметризовані тести
    @pytest.mark.parametrize("name,phone", [
        ("John", "1234567890"),
        ("Alice", "0987654321"),
        ("Іван", "+380501234567"),
        ("John-Doe", "+1-234-567-8900"),
        ("Test_User", "555-5555"),
        ("123", "456"),
        ("", "empty_name"),
        ("empty_phone", ""),
    ])
    def test_add_various_contacts(self, contact_book, name, phone):
        """Параметризований тест додавання різних контактів."""
        contact_book.add(name, phone)
        assert contact_book.get_phone(name) == phone

    @pytest.mark.parametrize("initial_phone,new_phone", [
        ("111", "222"),
        ("0987654321", "1234567890"),
        ("+380501234567", "+380509876543"),
        ("", "filled"),
        ("filled", ""),
    ])
    def test_change_various_phones(self, contact_book, initial_phone, new_phone):
        """Параметризований тест зміни різних номерів."""
        contact_book.add("Test", initial_phone)
        result = contact_book.change("Test", new_phone)
        assert result is True
        assert contact_book.get_phone("Test") == new_phone