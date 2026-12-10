# Lab 10: Interfaces and adapters with zope.interface

## Terms

| Term | Meaning |
| --- | --- |
| interface | `class INotifier(Interface)`: a contract (methods with signatures, `Attribute`s) with no behaviour; the name starts with `I` by convention; not an abstract base class, nobody inherits behaviour from it |
| `@implementer(I)` | a declaration: the class says it fulfils `I`; creates no methods and checks nothing |
| `I.providedBy(obj)` | True if the object (or its class) declared `I`, directly or through an interface that extends `I`; a duck with the right methods but no declaration gives False |
| `implementedBy(cls)` | what the instances of a class are declared to provide |
| `Attribute("doc")` | declares that an attribute is expected; the text is documentation, the attribute and its type are not checked |
| `verifyClass(I, cls)` / `verifyObject(I, obj)` | structure check: members exist, signatures are compatible, the declaration is there (`tentative=True` skips the declaration); `BrokenImplementation`, `BrokenMethodImplementation`, `DoesNotImplement`, several errors come as `MultipleInvalid`; meaning of methods is not checked |
| adapter | an object that wraps another one and provides the interface the client needs; the wrapped class is not edited |
| `Components` | `zope.interface.registry.Components`: a local registry of adapters, utilities and subscribers; independent instances do not see each other (the global one lives in `zope.component`) |
| `registerAdapter(factory, required=(I1,), provided=I)` | the rule "for an object providing `I1` the factory builds an object providing `I`"; `required` may also be a class (`ExternalBot`), then the rule applies to the instances of that class |
| `getAdapter(obj, I)` | the adapter or `ComponentLookupError` |
| `queryAdapter(obj, I)` | the adapter or `None` (or `default=`) |
| `I(obj, None)` | calling an interface adapts `obj`; returns `obj` itself if it provides `I`, otherwise asks `adapter_hooks`; `zope.component` puts its global registry there, here the hook of `Components` is added by hand |

## The handout

```
INotifier.send(recipient, message)         <- what the application wants
ILegacySMS.deliver(phone, text)            <- what the old class has

LegacySMS (provides ILegacySMS)
   │  Components.registerAdapter(LegacySMSAdapter, required=(ILegacySMS,), provided=INotifier)
   ▼
components.getAdapter(sms, INotifier) ──► LegacySMSAdapter(sms).send(r, m) ──► sms.deliver(r, m)
                                           └─ send_notification(notifier, r, m) checks INotifier.providedBy(notifier)
```

`python -m lab10.lab_notifications` prints the four lines of the handout:

```
Проверка LegacySMS: True
Проверка объекта: True
Проверка адаптера: True
SMS на номер +7-900-123-45-67: Привет!
```

Extra tasks: `EmailNotifier` provides `INotifier` itself (no adapter); a second legacy API `send_text(number, body)` has its own adapter in the same registry; `getAdapter` for an unknown object raises `ComponentLookupError`, `queryAdapter` returns `None`.

## What the interface does and does not give

- `@implementer` is a promise. `BrokenUser` (declared, empty) has `providedBy` = True and fails `verifyObject`.
- `verifyObject` wants the declaration too: a `DuckUser` with the same members fails with `DoesNotImplement` unless `tentative=True`.
- Neither function runs the methods: `save()` that loses data passes. Behaviour is for ordinary tests.
- The client depends on the contract: `send_notification` accepts any `INotifier`, and refuses `LegacySMS` itself with `TypeError`, which is why the adapter is needed.

## Adapter kinds (table of the lecture)

| Kind | Registration | Lookup |
| --- | --- | --- |
| single | `registerAdapter(F, required=(IUser,), provided=IGreeting)` | `getAdapter(user, IGreeting)` |
| named | the same with `name="formal"` | `getAdapter(user, IGreeting, name="formal")` |
| multi | `required=(IUser, IChannel)` | `getMultiAdapter((user, channel), IGreeting)` |
| subscription | `registerSubscriptionAdapter(F, (IUser,), IValidator)` | `subscribers((user,), IValidator)`: all of them |

## Extended example (zope5)

`ILegacyUser` → `IUser` (`LegacyToUserAdapter`) and `ILegacyUser` → `IGreeter` (`LegacyToGreeterAdapter`) in one local registry; `print_user(obj, registry)` prints an `IUser` directly or through `queryAdapter`. The scalability point: `ExternalBot` provides nothing; `BotToUserAdapter` and the line `registry.registerAdapter(BotToUserAdapter, required=(ExternalBot,), provided=IUser)` teach the system to print bots, `print_user` and `ExternalBot` stay as they are.
