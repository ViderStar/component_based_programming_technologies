"""The handout's extended example (zope5.py): IUser, ILegacyUser, IGreeter and a local registry.

Code and output follow the handout; BotToUserAdapter is its "scalability" point:
ExternalBot gets a new adapter and one registerAdapter line, print_user stays as it is.
"""

from __future__ import annotations

from zope.interface import Attribute, Interface, implementer
from zope.interface.interfaces import ComponentLookupError
from zope.interface.registry import Components
from zope.interface.verify import verifyObject


# ЧАСТЬ 1. ИНТЕРФЕЙСЫ (КОНТРАКТЫ)

class IUser(Interface):
    """Базовый контракт пользователя в системе."""
    name = Attribute("Имя пользователя")

    def get_display_name():
        """Возвращает отформатированное имя для отображения."""


class ILegacyUser(Interface):
    """Контракт устаревшего пользователя из старой подсистемы."""
    full_name = Attribute("Полное имя одной строкой")


class IGreeter(Interface):
    """Контракт компонента, умеющего формировать приветствия."""

    def greet(recipient):
        """Возвращает строку приветствия для адресата."""


# ЧАСТЬ 2. КЛАССЫ ДАННЫХ

@implementer(IUser)
class User:
    def __init__(self, name):
        self.name = name

    def get_display_name(self):
        return self.name


@implementer(IUser)
class GuestUser:
    def __init__(self, nickname):
        self.name = nickname

    def get_display_name(self):
        return f"Гость {self.name}"


@implementer(ILegacyUser)
class LegacyUser:
    """Устаревший класс: реализует ILegacyUser, но НЕ реализует IUser и IGreeter."""
    def __init__(self, full_name):
        self.full_name = full_name


class ExternalBot:
    """Сторонний класс, не реализующий ни один из наших интерфейсов."""
    def __init__(self, bot_id):
        self.bot_id = bot_id


# ЧАСТЬ 3. АДАПТЕРЫ

@implementer(IUser)
class LegacyToUserAdapter:
    """Адаптер: представляет ILegacyUser как IUser."""
    def __init__(self, legacy_user):
        self.legacy_user = legacy_user

    @property
    def name(self):
        return self.legacy_user.full_name

    def get_display_name(self):
        return self.legacy_user.full_name.title()


@implementer(IGreeter)
class LegacyToGreeterAdapter:
    """Адаптер: представляет ILegacyUser как IGreeter."""
    def __init__(self, legacy_user):
        self.legacy_user = legacy_user

    def greet(self, recipient):
        return (
            f"Здравствуйте, {recipient}! "
            f"Ваше имя в системе: {self.legacy_user.full_name}."
        )


@implementer(IUser)
class BotToUserAdapter:
    """Адаптер: представляет ExternalBot как IUser (расширение из раздела «Масштабируемость»)."""
    def __init__(self, bot):
        self.bot = bot

    @property
    def name(self):
        return self.bot.bot_id

    def get_display_name(self):
        return f"Бот {self.bot.bot_id}"


# ЧАСТЬ 4. РЕЕСТР

def setup_registry():
    """Создаёт локальный реестр и регистрирует в нём все правила адаптации."""
    registry = Components()

    # Правило 1: Из ILegacyUser можно получить IUser
    registry.registerAdapter(
        LegacyToUserAdapter,
        required=(ILegacyUser,),
        provided=IUser,
    )

    # Правило 2: Из ILegacyUser можно получить IGreeter
    registry.registerAdapter(
        LegacyToGreeterAdapter,
        required=(ILegacyUser,),
        provided=IGreeter,
    )

    return registry


def register_bot(registry):
    """The whole change for ExternalBot: one line, ExternalBot is matched by its class."""
    registry.registerAdapter(BotToUserAdapter, required=(ExternalBot,), provided=IUser)


# ЧАСТЬ 5. КЛИЕНТСКИЙ КОД

def print_user(obj, registry):
    """
    Универсальная функция вывода пользователя.
    Работает напрямую с IUser или ищет адаптер в реестре.
    """
    if IUser.providedBy(obj):
        user = obj
    else:
        # Пытаемся автоматически адаптировать объект через реестр
        user = registry.queryAdapter(obj, IUser)

    if user is None:
        raise TypeError(
            f"Объект типа '{type(obj).__name__}' не предоставляет IUser "
            f"и для него не зарегистрирован адаптер."
        )

    print(f"[Вывод профиля]: {user.get_display_name()}")


def main():
    components = setup_registry()

    regular = User("Алексей")
    guest = GuestUser("Stranger99")
    legacy = LegacyUser("мария иванова")
    bot = ExternalBot("bot-42")

    print("--- 1. Проверка соответствия контрактам (verifyObject) ---")
    manual_adapter = LegacyToUserAdapter(legacy)
    print("LegacyToUserAdapter соответствует IUser:", verifyObject(IUser, manual_adapter))

    print("\n--- 2. Единая точка входа print_user (прямые объекты + реестр) ---")
    print_user(regular, components)  # Работает напрямую
    print_user(guest, components)    # Работает напрямую
    print_user(legacy, components)   # Адаптируется автоматически через реестр

    print("\n--- 3. Получение специализированного интерфейса IGreeter из реестра ---")
    greeter = components.getAdapter(legacy, IGreeter)
    print(greeter.greet("Алексей"))

    print("\n--- 4. Обработка отсутствующих адаптеров (queryAdapter vs getAdapter) ---")
    # Безопасный поиск (возвращает None)
    bot_greeter = components.queryAdapter(bot, IGreeter)
    if bot_greeter is None:
        print("queryAdapter: Адаптер IGreeter для ExternalBot не найден (вернул None).")

    # Строгий поиск (выбрасывает ComponentLookupError)
    try:
        components.getAdapter(bot, IGreeter)
    except ComponentLookupError:
        print("getAdapter: Перехвачено исключение ComponentLookupError для ExternalBot.")

    # Попытка передать неподдерживаемый объект в клиентскую функцию
    try:
        print_user(bot, components)
    except TypeError as e:
        print(f"print_user: {e}")


if __name__ == "__main__":
    main()
