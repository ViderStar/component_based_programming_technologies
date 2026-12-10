"""Checkable scenarios of Lab 10: interfaces, adapters and the component registry (zope.interface)."""

from __future__ import annotations

import contextlib
import io
from collections.abc import Callable

from zope.interface.exceptions import BrokenImplementation, BrokenMethodImplementation, DoesNotImplement, Invalid, MultipleInvalid
from zope.interface.interfaces import ComponentLookupError
from zope.interface.verify import verifyClass, verifyObject

from lab10 import lab_notifications as notifications
from lab10 import lecture, users
from lab10.lab_notifications import (
    EmailNotifier,
    ILegacyMessenger,
    ILegacySMS,
    INotifier,
    LegacyMessenger,
    LegacyMessengerAdapter,
    LegacySMS,
    LegacySMSAdapter,
)

# The outputs printed in the handout (screenshots of zope1.py, zope3.py, zope4.py; the transcript of zope5.py).
LAB_EXPECTED = """\
Проверка LegacySMS: True
Проверка объекта: True
Проверка адаптера: True
SMS на номер +7-900-123-45-67: Привет!
"""

ZOPE1_EXPECTED = "Для Аня: Привет!\n"

ZOPE3_EXPECTED = """\
Алексей
Гость Stranger99
Мария Иванова
Ожидаемая ошибка: Объект str не предоставляет IUser и не может быть адаптирован
"""

ZOPE4_EXPECTED = """\
Здравствуйте, Алексей! Ваше имя в системе: Мария Иванова.
Успешно найден через queryAdapter: Здравствуйте, Иван! Ваше имя в системе: Мария Иванова.
Адаптер для AnonymousGuest не найден (queryAdapter вернул None).
Перехвачено ожидаемое исключение ComponentLookupError при вызове getAdapter.
"""

ZOPE5_EXPECTED = """\
--- 1. Проверка соответствия контрактам (verifyObject) ---
LegacyToUserAdapter соответствует IUser: True

--- 2. Единая точка входа print_user (прямые объекты + реестр) ---
[Вывод профиля]: Алексей
[Вывод профиля]: Гость Stranger99
[Вывод профиля]: Мария Иванова

--- 3. Получение специализированного интерфейса IGreeter из реестра ---
Здравствуйте, Алексей! Ваше имя в системе: мария иванова.

--- 4. Обработка отсутствующих адаптеров (queryAdapter vs getAdapter) ---
queryAdapter: Адаптер IGreeter для ExternalBot не найден (вернул None).
getAdapter: Перехвачено исключение ComponentLookupError для ExternalBot.
print_user: Объект типа 'ExternalBot' не предоставляет IUser и для него не зарегистрирован адаптер.
"""


def capture(function: Callable[[], object]) -> str:
    """Everything `function` prints to stdout."""
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        function()
    return buffer.getvalue()


def expect(actual: str, expected: str, what: str) -> None:
    if actual != expected:
        raise AssertionError(f"{what}: expected\n{expected!r}\ngot\n{actual!r}")


def contract_and_component() -> str:
    """zope1.py: INotifier, ConsoleNotifier; a client that knows only the contract."""
    expect(capture(lecture.zope1), ZOPE1_EXPECTED, "zope1")
    storage = lecture.MemoryStorage()
    lecture.save_profile(storage, 7, {"name": "Анна"})
    if storage.load(7) != {"name": "Анна"}:
        raise AssertionError("MemoryStorage lost the profile")
    try:
        lecture.save_profile({}, 7, {})
    except TypeError:
        pass
    else:
        raise AssertionError("save_profile accepted a dict")
    return "Для Аня: Привет!; save_profile(MemoryStorage) works, save_profile({}) -> TypeError"


def declared_is_not_checked() -> str:
    """@implementer declares; verifyClass/verifyObject check the structure; neither checks the meaning."""
    broken = lecture.BrokenUser()
    if not lecture.IUser.providedBy(broken):
        raise AssertionError("providedBy must be True for a declared class")
    try:
        verifyObject(lecture.IUser, broken)
    except MultipleInvalid as error:  # two members are missing: the errors come together
        missing = [type(e).__name__ for e in error.exceptions]
    else:
        raise AssertionError("verifyObject accepted BrokenUser")
    if missing != ["BrokenImplementation", "BrokenImplementation"]:
        raise AssertionError(missing)

    class IPing(lecture.Interface):  # the handout's single-member case raises BrokenImplementation itself
        def ping():
            """ping"""

    @lecture.implementer(IPing)
    class BrokenPing:
        pass

    try:
        verifyObject(IPing, BrokenPing())
    except BrokenImplementation as error:
        single = f"{error.name.__name__}() was not provided"
    else:
        raise AssertionError("verifyObject accepted BrokenPing")
    try:
        verifyClass(lecture.IUser, lecture.WrongSignatureUser)
    except BrokenMethodImplementation:
        pass
    except Invalid as error:
        raise AssertionError(f"unexpected {type(error).__name__}") from error
    else:
        raise AssertionError("verifyClass accepted a wrong signature")
    duck = lecture.DuckUser()
    try:
        verifyObject(lecture.IUser, duck)
    except DoesNotImplement:
        pass
    else:
        raise AssertionError("verifyObject must demand the declaration, not only the members")
    if lecture.IUser.providedBy(duck) or verifyObject(lecture.IUser, duck, tentative=True) is not True:
        raise AssertionError("a duck has the members, but did not declare the interface")
    return (
        "BrokenUser: providedBy True, verifyObject -> 2 x BrokenImplementation (name, get_display_name); "
        f"one missing method -> BrokenImplementation ({single}); wrong signature -> BrokenMethodImplementation; "
        "a duck with all members: providedBy False, verifyObject -> DoesNotImplement (True only with tentative=True)"
    )


def declarations() -> str:
    """providedBy, implementedBy, extending an interface, alsoProvides on one object, Attribute."""
    info = lecture.declarations()
    if info["provided_by_instance"] != ["IUser"] or info["implemented_by_class"] != ["IUser"] or info["string"] != []:
        raise AssertionError(info)
    if info["duck_before"] or not info["duck_after"] or info["other_duck"]:
        raise AssertionError(info)
    if not info["admin_extends_user"] or info["iface_names"] != ["get_display_name", "name"]:
        raise AssertionError(info)
    if hasattr(lecture.BrokenUser(), "name"):
        raise AssertionError("an Attribute declaration must not create the attribute")
    return "providedBy(User('а')) = [IUser]; implementedBy(User) = [IUser]; IAdmin extends IUser; names() = get_display_name, name; alsoProvides(duck, IUser) affects that object only; Attribute declares, creates nothing"


def lab_output() -> str:
    """The task: the four lines of the handout, byte for byte."""
    expect(capture(notifications.main), LAB_EXPECTED, "lab_notifications")
    components = notifications.build_registry()
    sms = LegacySMS()
    adapter = components.getAdapter(sms, INotifier)
    if not (verifyClass(INotifier, LegacySMSAdapter) and verifyObject(INotifier, adapter) and verifyClass(ILegacySMS, LegacySMS)):
        raise AssertionError("verify failed")
    if INotifier.providedBy(sms) or not INotifier.providedBy(adapter) or adapter.sms is not sms:
        raise AssertionError("the adapter must wrap the very object and LegacySMS itself must not provide INotifier")
    return "4 lines equal the handout; getAdapter(sms, INotifier) -> LegacySMSAdapter wrapping the same object; LegacySMS itself is not an INotifier"


def send_needs_the_contract() -> str:
    """Why the adapter: send_notification depends on INotifier, not on LegacySMS."""
    try:
        notifications.send_notification(LegacySMS(), "+7-900-123-45-67", "Привет!")
    except TypeError as error:
        refusal = str(error)
    else:
        raise AssertionError("send_notification accepted a LegacySMS directly")
    return f"send_notification(LegacySMS(), ...) -> TypeError: {refusal}"


def email_notifier() -> str:
    """Extra 1: EmailNotifier provides INotifier itself; send_notification is unchanged."""
    email = EmailNotifier()
    if not (verifyClass(INotifier, EmailNotifier) and verifyObject(INotifier, email)):
        raise AssertionError("EmailNotifier does not match INotifier")
    printed = capture(lambda: notifications.send_notification(email, "student@example.com", "Привет!"))
    expect(printed, "Email для student@example.com: Привет!\n", "email")
    return printed.strip()


def second_legacy_api() -> str:
    """Extra 2: send_text(number, body) gets its own adapter in the same registry; the client code is the same."""
    components = notifications.build_registry()
    messenger = LegacyMessenger()
    sms = LegacySMS()
    if not (verifyClass(ILegacyMessenger, LegacyMessenger) and verifyClass(INotifier, LegacyMessengerAdapter)):
        raise AssertionError("verify failed")
    printed = capture(
        lambda: [
            notifications.send_notification(components.getAdapter(messenger, INotifier), "+7-900-111-22-33", "Привет!"),
            notifications.send_notification(components.getAdapter(sms, INotifier), "+7-900-111-22-33", "Привет!"),
            notifications.send_notification(notifications.notifier_for(components, EmailNotifier()), "student@example.com", "Привет!"),
        ]
    )
    expected = "Мессенджер +7-900-111-22-33: Привет!\nSMS на номер +7-900-111-22-33: Привет!\nEmail для student@example.com: Привет!\n"
    expect(printed, expected, "three services")
    kinds = {type(components.getAdapter(messenger, INotifier)).__name__, type(components.getAdapter(sms, INotifier)).__name__}
    registered = {(r.required[0].__name__, r.factory.__name__) for r in components.registeredAdapters()}
    if kinds != {"LegacyMessengerAdapter", "LegacySMSAdapter"} or len(registered) != 2:
        raise AssertionError((kinds, registered))
    return "one registry, two rules: ILegacySMS -> LegacySMSAdapter, ILegacyMessenger -> LegacyMessengerAdapter; SMS, messenger and email through the same send_notification"


def missing_adapter() -> str:
    """Extra 3: no adapter for an object -> ComponentLookupError from getAdapter, None from queryAdapter."""
    components = notifications.build_registry()
    stranger = object()
    try:
        components.getAdapter(stranger, INotifier)
    except ComponentLookupError as error:
        error_type = type(error).__name__
    else:
        raise AssertionError("getAdapter found an adapter for object()")
    if components.queryAdapter(stranger, INotifier) is not None:
        raise AssertionError("queryAdapter must return None")
    default = components.queryAdapter(stranger, INotifier, default="no adapter")
    only_sms = notifications.build_registry(messenger=False)
    if only_sms.queryAdapter(LegacyMessenger(), INotifier) is not None:
        raise AssertionError("a registry without the rule must not adapt the messenger")
    try:
        notifications.notifier_for(components, stranger)
    except ComponentLookupError:
        pass
    else:
        raise AssertionError("notifier_for accepted object()")
    return f"getAdapter(object(), INotifier) -> {error_type}; queryAdapter -> None (or default={default!r}); a registry without the send_text rule gives None for LegacyMessenger"


def registry_is_data() -> str:
    """A Components object is a plain value: rules can be added, removed, and two registries do not see each other."""
    first, second = notifications.build_registry(), notifications.build_registry(messenger=False)
    messenger = LegacyMessenger()
    if second.queryAdapter(messenger, INotifier) is not None or first.queryAdapter(messenger, INotifier) is None:
        raise AssertionError("registries must be independent")
    second.registerAdapter(LegacyMessengerAdapter, required=(ILegacyMessenger,), provided=INotifier)
    if second.queryAdapter(messenger, INotifier) is None:
        raise AssertionError("a registered rule was not found")
    if not first.unregisterAdapter(LegacyMessengerAdapter, required=(ILegacyMessenger,), provided=INotifier):
        raise AssertionError("unregisterAdapter did not remove the rule")
    if first.queryAdapter(messenger, INotifier) is not None or second.queryAdapter(messenger, INotifier) is None:
        raise AssertionError("removing a rule in one registry changed the other")
    return "registerAdapter adds a rule, unregisterAdapter removes it; the other Components() is not affected"


def automatic_adaptation() -> str:
    """zope3.py: IUser(obj, None) with the registry in adapter_hooks (what zope.component does)."""
    expect(capture(lecture.zope3), ZOPE3_EXPECTED, "zope3")
    from zope.interface.interface import adapter_hooks

    before = len(adapter_hooks)
    with lecture.adapting_through(lecture.lecture_registry()):
        adapted = lecture.IUser(lecture.LegacyUser("мария иванова"), None)
        plain = lecture.IUser(object(), None)
    if adapted is None or plain is not None or len(adapter_hooks) != before:
        raise AssertionError("the hook must work inside and be removed after")
    return "IUser(LegacyUser, None) -> LegacyUserAdapter, IUser(object(), None) -> None; the output equals zope3.py; no zope.component needed"


def registry_greeter() -> str:
    """zope4.py: getAdapter / queryAdapter with ILegacyUser -> IGreeter."""
    expect(capture(lecture.zope4), ZOPE4_EXPECTED, "zope4")
    return "4 lines equal the output of zope4.py"


def adapter_kinds() -> str:
    """The table of the lecture: single, named, multi- and subscription adapters."""
    kinds = lecture.adapter_kinds()
    if kinds["named"] != ["Здравствуйте, уважаемый(ая) Анна!", "Привет, Анна!"] or not kinds["no_default"]:
        raise AssertionError(kinds)
    if kinds["multi"] != "[email] Анна, добро пожаловать!":
        raise AssertionError(kinds)
    if kinds["subscription"] != ["имя КАПСОМ"] or kinds["validators"] != 2:
        raise AssertionError(kinds)
    return "named: 'formal' and 'casual' for one pair of interfaces (no name -> None); multi: (user, channel) -> greeting; subscription: 2 validators for one user, all of them returned"


def extended_example() -> str:
    """zope5.py: its printed transcript equals the one in the handout."""
    expect(capture(users.main), ZOPE5_EXPECTED, "zope5")
    registry = users.setup_registry()
    legacy = users.LegacyUser("мария иванова")
    if not (
        verifyObject(users.IUser, registry.getAdapter(legacy, users.IUser))
        and verifyObject(users.IGreeter, registry.getAdapter(legacy, users.IGreeter))
    ):
        raise AssertionError("an adapter from the registry does not match its interface")
    if users.IUser.providedBy(legacy):
        raise AssertionError("LegacyUser must not provide IUser")
    return "the transcript of zope5.py (4 sections) is reproduced exactly; both adapters of ILegacyUser verified (IUser, IGreeter)"


def scalability() -> str:
    """The handout's point: ExternalBot is taught with a new adapter and one registerAdapter line, print_user is untouched."""
    registry = users.setup_registry()
    bot = users.ExternalBot("bot-42")
    try:
        users.print_user(bot, registry)
    except TypeError:
        pass
    else:
        raise AssertionError("print_user accepted a bot before the adapter was registered")
    users.register_bot(registry)  # the single added line
    printed = capture(lambda: users.print_user(bot, registry))
    expect(printed, "[Вывод профиля]: Бот bot-42\n", "bot")
    if not verifyObject(users.IUser, registry.getAdapter(bot, users.IUser)):
        raise AssertionError("BotToUserAdapter does not match IUser")
    printed_legacy = capture(lambda: users.print_user(users.LegacyUser("мария иванова"), registry))
    expect(printed_legacy, "[Вывод профиля]: Мария Иванова\n", "legacy after the bot")
    return "print_user(bot): TypeError before, '[Вывод профиля]: Бот bot-42' after registry.registerAdapter(BotToUserAdapter, (ExternalBot,), IUser); print_user and ExternalBot unchanged"
