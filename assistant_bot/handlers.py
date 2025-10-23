from functools import wraps


def input_error(func):
    """
    Декоратор для обробки помилок введення користувача.

    Обробляє винятки:
    - ValueError: Неправильні значення аргументів
    - KeyError: Контакт не знайдено
    - IndexError: Недостатньо аргументів
    """
    @wraps(func)
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError:
            return "Give me name and phone please."
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Enter the argument for the command"
        except Exception as e:
            return f"Error: {str(e)}"

    return inner


@input_error
def add_contact(args, contact_book):
    """
    Додає новий контакт до книги контактів.

    Args:
        args (list): Список аргументів [ім'я, телефон]
        contact_book (ContactBook): Об'єкт книги контактів

    Returns:
        str: Повідомлення про результат операції

    Raises:
        IndexError: Якщо недостатньо аргументів
        ValueError: Якщо контакт вже існує
    """
    name, phone = args  # Викине IndexError якщо недостатньо аргументів
    contact_book.add(name, phone)
    return "Contact added."


@input_error
def change_contact(args, contact_book):
    """
    Змінює номер телефону для існуючого контакту.

    Args:
        args (list): Список аргументів [ім'я, новий_телефон]
        contact_book (ContactBook): Об'єкт книги контактів

    Returns:
        str: Повідомлення про результат операції

    Raises:
        IndexError: Якщо недостатньо аргументів
        KeyError: Якщо контакт не знайдено
    """
    name, phone = args  # Викине IndexError якщо недостатньо аргументів

    if not contact_book.change(name, phone):
        raise KeyError(name)  # Декоратор обробить

    return "Contact updated."


@input_error
def show_phone(args, contact_book):
    """
    Виводить номер телефону для зазначеного контакту.

    Args:
        args (list): Список аргументів [ім'я]
        contact_book (ContactBook): Об'єкт книги контактів

    Returns:
        str: Номер телефону або повідомлення про помилку

    Raises:
        IndexError: Якщо не вказано ім'я
        KeyError: Якщо контакт не знайдено
    """
    name = args[0]  # Викине IndexError якщо немає аргументів
    phone = contact_book.get_phone(name)

    if phone is None:
        raise KeyError(name)  # Декоратор обробить

    return phone


def show_all(contact_book):
    """
    Повертає всі збережені контакти з номерами телефонів.

    Args:
        contact_book (ContactBook): Об'єкт книги контактів

    Returns:
        str: Відформатований список контактів
    """
    if contact_book.is_empty():
        return "No contacts saved."

    result = []
    for name, phone in contact_book.get_all().items():
        result.append(f"{name}: {phone}")

    return "\n".join(result)