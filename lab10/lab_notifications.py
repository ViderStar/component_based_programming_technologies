"""The handout's lab_notifications.py: an old SMS service behind the INotifier interface.

`python -m lab10.lab_notifications` prints the four lines of the handout.
The extra tasks live in the same module: EmailNotifier (provides INotifier itself),
a second legacy API `send_text(number, body)` with its own adapter in the same registry,
and a lookup for an object that has no adapter.
"""

from __future__ import annotations

from zope.interface import Interface, implementer
from zope.interface.registry import Components
from zope.interface.verify import verifyClass, verifyObject


class INotifier(Interface):
    """Единый интерфейс отправки уведомлений."""

    def send(recipient, message):
        """Отправляет сообщение получателю."""


class ILegacySMS(Interface):
    """Интерфейс старого SMS-сервиса."""

    def deliver(phone, text):
        """Отправляет SMS по номеру телефона."""


class ILegacyMessenger(Interface):
    """Интерфейс другого старого сервиса: send_text(number, body)."""

    def send_text(number, body):
        """Отправляет текст на номер."""


@implementer(ILegacySMS)
class LegacySMS:
    def deliver(self, phone, text):
        print(f"SMS на номер {phone}: {text}")


@implementer(ILegacyMessenger)
class LegacyMessenger:
    def send_text(self, number, body):
        print(f"Мессенджер {number}: {body}")


@implementer(INotifier)
class LegacySMSAdapter:
    """Показывает LegacySMS как INotifier: send -> deliver."""

    def __init__(self, sms):
        self.sms = sms

    def send(self, recipient, message):
        self.sms.deliver(recipient, message)


@implementer(INotifier)
class LegacyMessengerAdapter:
    """Показывает LegacyMessenger как INotifier: send -> send_text."""

    def __init__(self, messenger):
        self.messenger = messenger

    def send(self, recipient, message):
        self.messenger.send_text(recipient, message)


@implementer(INotifier)
class EmailNotifier:
    """Предоставляет INotifier напрямую, адаптер не нужен."""

    def send(self, recipient, message):
        print(f"Email для {recipient}: {message}")


def send_notification(notifier, recipient, message):
    """Отправляет сообщение через любой объект, предоставляющий INotifier."""
    if not INotifier.providedBy(notifier):
        raise TypeError("Объект не предоставляет INotifier")

    notifier.send(recipient, message)


def build_registry(*, messenger: bool = True) -> Components:
    """One registry for both legacy APIs: ILegacySMS -> INotifier and ILegacyMessenger -> INotifier."""
    components = Components()
    components.registerAdapter(LegacySMSAdapter, required=(ILegacySMS,), provided=INotifier)
    if messenger:
        components.registerAdapter(LegacyMessengerAdapter, required=(ILegacyMessenger,), provided=INotifier)
    return components


def notifier_for(components: Components, service) -> INotifier:
    """INotifier from any service: itself if it already provides the interface, else its adapter (error if none)."""
    if INotifier.providedBy(service):
        return service
    return components.getAdapter(service, INotifier)


def main():
    components = build_registry()

    sms_service = LegacySMS()
    print("Проверка LegacySMS:", verifyClass(ILegacySMS, LegacySMS))
    print("Проверка объекта:", verifyObject(ILegacySMS, sms_service))

    notifier = components.getAdapter(sms_service, INotifier)
    print("Проверка адаптера:", verifyObject(INotifier, notifier))

    send_notification(notifier, "+7-900-123-45-67", "Привет!")


if __name__ == "__main__":
    main()
