from abc import ABC, abstractmethod
import pickle
import os

BOOKS_FILE = "books.pkl"
USERS_FILE = "users.pkl"

class Books:
    def __init__(self, name, author, status):
        self._name=name
        self._author=author
        self._status=status

    @property
    def name(self):
        return self._name
    
    @property
    def author(self):
        return self._author
    
    @property
    def status(self):
        return self._status
    
    @status.setter
    def status(self, value):
        valid_statuses = ["В наличии", "Выдана"]
        if value not in valid_statuses:
            raise ValueError(f"Недопустимый статус '{value}'. Допустимые значения: {', '.join(valid_statuses)}")
        self._status = value
    
    def __str__(self):
        return f"{self._name} {self._author} — {self._status}"

class Person(ABC):
    def __init__(self, username):
        if not username:
            raise ValueError("Имя не может быть пустым!")
        self._username = username
    
    @property
    def username(self):
        return self._username
    
    @abstractmethod
    def view_books(self, books):
        pass

class Librarian(Person):
    def __init__(self, username):
        super().__init__(username)
        self._books = []
        self._users = []
        self._load_data()

    @property
    def username(self):
        return self._username
    
    @property
    def books(self):
        return self._books.copy()
    
    @property
    def users(self):
        return self._users.copy()
    
    def _load_data(self):
        if os.path.exists(BOOKS_FILE):
            try:
                with open(BOOKS_FILE, 'rb') as f:
                    self._books = pickle.load(f)
                print(f"Загружено {len(self._books)} книг из файла {BOOKS_FILE}")
            except Exception as e:
                print(f"Ошибка при загрузке книг: {e}")
                self._books = []
        
        if os.path.exists(USERS_FILE):
            try:
                with open(USERS_FILE, 'rb') as f:
                    self._users = pickle.load(f)
                print(f"Загружено {len(self._users)} пользователей из файла {USERS_FILE}")
            except Exception as e:
                print(f"Ошибка при загрузке пользователей: {e}")
                self._users = []
    
    def _save_books(self):
        try:
            with open(BOOKS_FILE, 'wb') as f:
                pickle.dump(self._books, f)
        except Exception as e:
            print(f"Ошибка при сохранении книг: {e}")
    
    def _save_users(self):
        try:
            with open(USERS_FILE, 'wb') as f:
                pickle.dump(self._users, f)
        except Exception as e:
            print(f"Ошибка при сохранении пользователей: {e}")

    def save_all_data(self):
        self._save_books()
        self._save_users()
        print("Все данные успешно сохранены!")            
    
    def view_books(self):
        if not self._books:
            return f"У библиотекаря {self._username} нет книг"
        result = ""
        for i, book in enumerate(self._books, 1):
            result += f"{i}. {book.name} {book.author} — {book.status}\n"
        return result
    
    def add_books(self, name, author, status="В наличии"):
        new_book=Books(name, author, status)
        self._books.append(new_book)
        self._save_books()
        return f"Книга {name} успешно добавлена"
    
    def del_books(self, name, author):
        for i, book in enumerate(self._books):
            if book.name == name and book.author == author:
                removed = self._books.pop(i)
                self._save_books()
                return f"Книга {removed.name} {removed.author} успешно удалена!"
        return f"Книга {name} автора {author} не найдена в библиотеке!"
    
    def add_user(self, username):
        for user in self._users:
            if user.username == username:
                raise ValueError(f"Пользователь '{username}' уже существует!")
            
        new_user = User(username)
        self._users.append(new_user)
        self._save_users()
        return new_user
    
    def view_users(self):
        if not self._users:
            return f"В системе нет зарегистрированных пользователей"
        result = ""
        for i, user in enumerate(self._users, 1):
            result += f"{i}. {user.username}\n"
        return result


class User(Person):
    def __init__(self, username):
        super().__init__(username)
        self._taken_books = []

    @property
    def username(self):
        return self._username
    
    @property
    def taken_books(self):
        return self._taken_books.copy()
    
    def __str__(self):
        return f"Пользователь: {self._username}"

    def view_books(self, books):
        available = []
        for book in books:
            if book.status == "В наличии":
                available.append(book)
        if not available:
            return f"У пользователя {self._username} нет доступных книг"
        result = f"Доступные книги для {self._username}:\n"
        for i, book in enumerate(available, 1):
                result += f"{i}. {book.name} {book.author} — {book.status}\n"
        return result
    
    def take_book(self, name, author, books, librarian=None):
        for book in books:
            if book.name == name and book.author == author:
                if book.status == "В наличии":
                    book.status = "Выдана"
                    self._taken_books.append(book)
                    if librarian:
                        librarian._save_books()
                    return f"Книга {book.name} {book.author} успешно взята пользователем {self.username}!"
                else:
                    return f"Книга {book.name} {book.author} уже выдана!"
        return f"Книга {name} автора {author} не найдена в библиотеке!"
    def return_book(self, name, author, books, librarian=None):
        for book in books:
            if book.name == name and book.author == author:
                if book.status == "Выдана":
                    book.status = "В наличии"
                    if book in self._taken_books:
                        self._taken_books.remove(book)
                    if librarian:
                        librarian._save_books()
                    return f"Книга {book.name} {book.author} успешно возвращена пользователем {self.username}!"
                else:
                    return f"Книгу {book.name} {book.author} нельзя вернуть, она в библиотеке!"
        return f"Книга {name} автора {author} не найдена в библиотеке!"
    
    def view_taken_books(self):
        if not self._taken_books:
            return f"У пользователя {self._username} нет книг"
        result = ""
        for i, book in enumerate(self._taken_books, 1):
            result += f"{i}. {book.name} {book.author} — {book.status}\n"
        return result

def initialize_sample_data(librarian):
    """Инициализирует начальные данные, если файлы не существуют"""
    if not os.path.exists(BOOKS_FILE) and not librarian.books:
        print("\nИнициализация начальных данных...")
        sample_books = [
            ("Преступление и наказание", "Достоевский"),
            ("Война и мир", "Толстой"),
            ("Гранатовый браслет", "Куприн"),
            ("Темные аллеи", "Бунин"),
            ("Чайка", "Чехов"),
            ("Гроза", "Островский")
        ]
        
        for name, author in sample_books:
            librarian.add_books(name, author)
        
        print("Начальные книги добавлены!")


def main():
    print("==========БИБЛИОТЕКА==========")
    print("Введите имя библиотекаря: ")
    print("==============================")

    librarian = Librarian(input())
    
    initialize_sample_data(librarian)

    while True:
        print("ВЫБЕРИТЕ РОЛЬ:")
        print("1 - Библиотекарь")
        print("2 - Пользователь")
        print("0 - Выход из программы")
        
        try:
            choice = int(input("Ваш выбор: "))
        except ValueError:
            print("Ошибка: введите число от 0 до 2!")
            continue
        
        if choice == 0:
            librarian.save_all_data()
            print("\nДо свидания! Спасибо за использование системы")
            break
        
        elif choice == 1:
            while True:
                print("\n" + "=" * 50)
                print(f"МЕНЮ БИБЛИОТЕКАРЯ ({librarian.username})")
                print("1 - Просмотреть все книги")
                print("2 - Добавить книгу")
                print("3 - Удалить книгу")
                print("4 - Добавить пользователя")
                print("5 - Просмотреть пользователей")
                print("0 - Вернуться в главное меню")
                
                try:
                    action = int(input("Ваш выбор: "))
                except ValueError:
                    print("Ошибка: введите число от 0 до 5!")
                    continue
                
                if action == 0:
                    break
                
                elif action == 1:
                    print("\n" + librarian.view_books())
                
                elif action == 2:
                    name = input("Название книги: ")
                    author = input("Автор: ")
                    status = input("Статус (В наличии/Выдана, по умолчанию 'В наличии'): ") or "В наличии"
                    print("\n" + librarian.add_books(name, author, status))
                
                elif action == 3:
                    name = input("Название книги для удаления: ")
                    author = input("Автор книги: ")
                    print("\n" + librarian.del_books(name, author))
                
                elif action == 4:
                    username = input("Имя нового пользователя: ")
                    try:
                        librarian.add_user(username)
                        print(f"\nПользователь «{username}» успешно добавлен!")
                    except ValueError as e:
                        print(f"\nОшибка: {e}")
                
                elif action == 5:
                    print("\n" + librarian.view_users())
                
                else:
                    print("Неверный выбор! Попробуйте снова")
        
        elif choice == 2:
            if not librarian.users:
                print("\nВ системе нет пользователей. Создайте пользователя через меню библиотекаря")
                continue
            
            print("\nВыберите пользователя:")
            for i, user in enumerate(librarian.users, 1):
                print(f"{i}. {user.username}")
            
            try:
                user_idx = int(input("Номер пользователя: ")) - 1
                if 0 <= user_idx < len(librarian.users):
                    current_user = librarian.users[user_idx]
                    print(f"\nВы вошли как пользователь: {current_user.username}")
                else:
                    print("Неверный номер пользователя!")
                    continue
            except ValueError:
                print("Ошибка: введите число!")
                continue
            
            while True:
                print(f"МЕНЮ ПОЛЬЗОВАТЕЛЯ ({current_user.username})")
                print("1 - Просмотреть доступные книги")
                print("2 - Взять книгу")
                print("3 - Вернуть книгу")
                print("4 - Просмотреть мои книги")
                print("0 - Вернуться в главное меню")
                
                try:
                    action = int(input("Ваш выбор: "))
                except ValueError:
                    print("Ошибка: введите число от 0 до 4!")
                    continue
                
                if action == 0:
                    break
                
                elif action == 1:
                    print("\n" + current_user.view_books(librarian.books))
                
                elif action == 2:
                    name = input("Название книги: ")
                    author = input("Автор: ")
                    print("\n" + current_user.take_book(name, author, librarian.books, librarian))
                
                elif action == 3:
                    name = input("Название книги для возврата: ")
                    author = input("Автор: ")
                    print("\n" + current_user.return_book(name, author, librarian.books, librarian))
                
                elif action == 4:
                    print("\n" + current_user.view_taken_books())
                
                else:
                    print("Неверный выбор! Попробуйте снова")
        
        else:
            print("Неверный выбор роли! Введите 0, 1 или 2")

try:
    main()
except Exception as e:
    print(f"\nКритическая ошибка: {e}")