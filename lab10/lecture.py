"""Examples of the lecture part of the handout (zope1.py ... zope4.py) and the adapter kinds from its table.

The handout registers adapters with zope.component (`@adapter`, `getGlobalSiteManager`, `IUser(obj, None)`).
That package is not needed: `Components` of zope.interface does the lookup, and `IUser(obj, None)`
works once the registry's lookup is put into `adapter_hooks`, which is what zope.component does for its global registry.
"""

from __future__ import annotations

from contextlib import contextmanager

from zope.interface import Attribute, Interface, alsoProvides, implementedBy, implementer, providedBy
from zope.interface.interface import adapter_hooks
from zope.interface.registry import Components

from lab10.lab_notifications import INotifier
from lab10.users import IGreeter, ILegacyUser, LegacyToGreeterAdapter, LegacyUser as LegacyUserWithInterface


# zope1.py: the contract and one component

@implementer(INotifier)
class ConsoleNotifier:
    def send(self, recipient, message):
        print(f"Для {recipient}: {message}")


def notify(notifier):
    notifier.send("Аня", "Привет!")


def zope1():
    notify(ConsoleNotifier())


# "Интерфейсы и зависимости": the storage can be replaced

class IStorage(Interface):
    def save(key, value):
        """Сохраняет значение."""

    def load(key):
        """Загружает значение по ключу."""


@implementer(IStorage)
class MemoryStorage:
    def __init__(self):
        self.data = {}

    def save(self, key, value):
        self.data[key] = value

    def load(self, key):
        return self.data[key]


def save_profile(storage, user_id, profile):
    if not IStorage.providedBy(storage):
        raise TypeError("Хранилище должно предоставлять IStorage")

    storage.save(user_id, profile)


# "Реализация интерфейса": a declared contract is not a checked one

class IUser(Interface):
    """Пользователь системы."""

    name = Attribute("Имя пользователя")

    def get_display_name():
        """Возвращает имя для отображения."""


@implementer(IUser)
class User:
    def __init__(self, name):
        self.name = name

    def get_display_name(self):
        return self.name.title()


@implementer(IUser)
class GuestUser:
    def __init__(self, nickname):
        self.name = nickname

    def get_display_name(self):
        return f"Гость {self.name}"


@implementer(IUser)
class BrokenUser:
    """Declares IUser, implements nothing."""


class DuckUser:
    """Has the right members, declares nothing: providedBy is False, unlike duck typing."""

    name = "утка"

    def get_display_name(self):
        return "Утка"


@implementer(IUser)
class WrongSignatureUser:
    name = "x"

    def get_display_name(self, extra):  # the contract takes no argument
        return extra


class IAdmin(IUser):
    """An interface may extend another: whoever provides IAdmin provides IUser."""

    def ban(user):
        """Блокирует пользователя."""


# zope3.py: print_user(user) adapts a LegacyUser by IUser(obj, None)

class LegacyUser:
    """Класс без интерфейса: пример из лекции."""

    def __init__(self, full_name):
        self.full_name = full_name


@implementer(IUser)
class LegacyUserAdapter:
    def __init__(self, legacy_user):
        self.legacy_user = legacy_user

    @property
    def name(self):
        return self.legacy_user.full_name

    def get_display_name(self):
        return self.legacy_user.full_name.title()


def lecture_registry() -> Components:
    components = Components()
    components.registerAdapter(LegacyUserAdapter, required=(LegacyUser,), provided=IUser)
    return components


@contextmanager
def adapting_through(components: Components):
    """While inside, IUser(obj, None) asks `components`; this is what zope.component installs for the global registry."""
    hook = components.adapters.adapter_hook
    adapter_hooks.append(hook)
    try:
        yield
    finally:
        adapter_hooks.remove(hook)


def print_user(user):
    user_interface = IUser(user, None)

    if user_interface is None:
        raise TypeError(f"Объект {type(user).__name__} не предоставляет IUser и не может быть адаптирован")

    print(user_interface.get_display_name())


def zope3():
    with adapting_through(lecture_registry()):
        print_user(User("Алексей"))
        print_user(GuestUser("Stranger99"))
        print_user(LegacyUser("мария иванова"))
        try:
            print_user("Просто строка")
        except TypeError as e:
            print(f"Ожидаемая ошибка: {e}")


# zope4.py: the registry, getAdapter / queryAdapter

class AnonymousGuest:
    pass


def zope4():
    from zope.interface.interfaces import ComponentLookupError
    from zope.interface.verify import verifyObject

    components = Components()
    components.registerAdapter(LegacyToGreeterAdapter, required=(ILegacyUser,), provided=IGreeter)
    legacy = LegacyUserWithInterface("Мария Иванова")

    greeter = components.getAdapter(legacy, IGreeter)
    assert verifyObject(IGreeter, greeter) is True
    print(greeter.greet("Алексей"))

    result = components.queryAdapter(legacy, IGreeter)
    if result is not None:
        print("Успешно найден через queryAdapter:", result.greet("Иван"))

    guest = AnonymousGuest()
    if components.queryAdapter(guest, IGreeter) is None:
        print("Адаптер для AnonymousGuest не найден (queryAdapter вернул None).")

    try:
        components.getAdapter(guest, IGreeter)
    except ComponentLookupError:
        print("Перехвачено ожидаемое исключение ComponentLookupError при вызове getAdapter.")


# The table of adapter kinds: named, multi, subscription

class IGreeting(Interface):
    def say_hello():
        """Возвращает строку приветствия."""


class IChannel(Interface):
    """Канал доставки, второй объект для мульти-адаптера."""

    title = Attribute("Название канала")


class IValidator(Interface):
    def problems():
        """Возвращает список замечаний к объекту."""


@implementer(IChannel)
class Channel:
    def __init__(self, title):
        self.title = title


@implementer(IGreeting)
class FormalGreeting:
    def __init__(self, user):
        self.user = user

    def say_hello(self):
        return f"Здравствуйте, уважаемый(ая) {self.user.name}!"


@implementer(IGreeting)
class CasualGreeting:
    def __init__(self, user):
        self.user = user

    def say_hello(self):
        return f"Привет, {self.user.name}!"


@implementer(IGreeting)
class ChannelGreeting:
    """A multi-adapter: built from two objects, the user and the channel."""

    def __init__(self, user, channel):
        self.user, self.channel = user, channel

    def say_hello(self):
        return f"[{self.channel.title}] {self.user.name}, добро пожаловать!"


@implementer(IValidator)
class NameNotEmpty:
    def __init__(self, user):
        self.user = user

    def problems(self):
        return [] if self.user.name else ["пустое имя"]


@implementer(IValidator)
class NameNotShouting:
    def __init__(self, user):
        self.user = user

    def problems(self):
        return ["имя КАПСОМ"] if self.user.name.isupper() else []


def adapter_kinds() -> dict[str, object]:
    """Named adapters ('formal', 'casual'), a multi-adapter (user, channel), subscription adapters (every validator)."""
    components = Components()
    components.registerAdapter(FormalGreeting, required=(IUser,), provided=IGreeting, name="formal")
    components.registerAdapter(CasualGreeting, required=(IUser,), provided=IGreeting, name="casual")
    components.registerAdapter(ChannelGreeting, required=(IUser, IChannel), provided=IGreeting)
    components.registerSubscriptionAdapter(NameNotEmpty, required=(IUser,), provided=IValidator)
    components.registerSubscriptionAdapter(NameNotShouting, required=(IUser,), provided=IValidator)

    user = User("Анна")
    shouting = User("ВАСЯ")
    return {
        "named": [components.getAdapter(user, IGreeting, name=n).say_hello() for n in ("formal", "casual")],
        "multi": components.getMultiAdapter((user, Channel("email")), IGreeting).say_hello(),
        "no_default": components.queryAdapter(user, IGreeting) is None,
        "subscription": sorted(p for v in components.subscribers((shouting,), IValidator) for p in v.problems()),
        "validators": len(components.subscribers((user,), IValidator)),
    }


def declarations() -> dict[str, object]:
    """providedBy, implementedBy, extending an interface, declaring an interface on one object."""
    marker = DuckUser()
    before = IUser.providedBy(marker)
    alsoProvides(marker, IUser)  # the declaration is made for this object only
    return {
        "provided_by_instance": [i.__name__ for i in providedBy(User("а"))],
        "implemented_by_class": [i.__name__ for i in implementedBy(User)],
        "string": list(providedBy("текст")),
        "duck_before": before,
        "duck_after": IUser.providedBy(marker),
        "other_duck": IUser.providedBy(DuckUser()),
        "admin_extends_user": IAdmin.isOrExtends(IUser) and IUser.isOrExtends(IAdmin) is False,
        "iface_names": sorted(IUser.names()),
        "name_info": IUser["name"].getDoc(),
    }


if __name__ == "__main__":
    for example in (zope1, zope3, zope4):
        print(f"--- {example.__name__} ---")
        example()
