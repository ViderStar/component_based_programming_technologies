# Lab 10 report

**Institution**  
Belarusian State University of Informatics and Radioelectronics

Faculty of Computer Systems and Networks (FCSN), POIT, group PI

**Lab 10 report**  
Course: Component-Based Programming Technologies

**Topic:** Interfaces and adapters with zope.interface: contracts, adapters, a component registry

| | |
| --- | --- |
| Author | Artsem Lebiadzevich, year-2 MSc, FCSN, POIT, PI |
| Supervisor | Oleg German, PhD, Associate Professor |
| Minsk | 2026 |

---

## 1. Goal

Describe a contract with `Interface`, declare that a class provides it with `@implementer`, check the declaration with `verifyClass` and `verifyObject`, wrap a legacy class in an adapter, register the adapter in `Components` and get it back by interface.

## 2. Work done

1. [`lab10/lab_notifications.py`](../lab10/lab_notifications.py): the handout's task. `INotifier.send`, `ILegacySMS.deliver`, `LegacySMS`, `LegacySMSAdapter`, a `Components` registry with `registerAdapter(..., required=(ILegacySMS,), provided=INotifier)`, `getAdapter`, `send_notification` unchanged, `verifyClass`/`verifyObject`. `python -m lab10.lab_notifications` prints the four expected lines.
2. The same module, extra tasks: `EmailNotifier` provides `INotifier` itself; `ILegacyMessenger.send_text(number, body)` with `LegacyMessenger` and `LegacyMessengerAdapter`, registered in the same registry; `getAdapter` for an unknown object raises `ComponentLookupError`, `queryAdapter` returns `None`.
3. [`lab10/users.py`](../lab10/users.py): the extended example (`zope5.py`): `IUser`, `ILegacyUser`, `IGreeter`, two adapters, `setup_registry`, `print_user`; the scalability point: `BotToUserAdapter` for `ExternalBot` and `register_bot`, one `registerAdapter` line.
4. [`lab10/lecture.py`](../lab10/lecture.py): the lecture examples `zope1.py`, `zope3.py`, `zope4.py`, `IStorage`, `BrokenUser`, `providedBy`/`implementedBy`/`alsoProvides`, interface inheritance, and the table of adapter kinds (named, multi, subscription).
5. [`lab10/cases.py`](../lab10/cases.py): 14 scenarios; the outputs of the handout (four lines of the lab, `zope1`, `zope3`, `zope4` from its screenshots, the whole `zope5` transcript) are compared byte for byte. [`tests/test_lab10.py`](../tests/test_lab10.py): 12 tests.
6. Window `python main.py --lab 10 --gui`: pick a service object, recipient and message; Send looks the adapter up in the registry (`getAdapter` or `queryAdapter`), calls `send_notification` and logs which adapter was chosen or the error; a table of `registeredAdapters()`; a button that removes and restores the `send_text` rule at run time; the 14 cases.

Theory: [`labs_info/lab10_theory.md`](../labs_info/lab10_theory.md). Handout: `TASKS/Лекция_LAB26АдаптерыExten_10DEC.docx`.

![Lab 10 window](screenshots/lab10.png)

## 3. Differences from the handout

- Only `zope.interface` is installed (8.7). The lecture's `zope.component` parts are done without it: `@adapter` is replaced by `required=` of `registerAdapter`; `getGlobalSiteManager()` by a local `Components()`; `IUser(obj, None)` works after the lookup of the registry (`components.adapters.adapter_hook`) is appended to `zope.interface.interface.adapter_hooks`, which is exactly what `zope.component` does for its global registry ([`lecture.adapting_through`](../lab10/lecture.py)).
- The handout's `zope5.py` is reproduced as written. `ExternalBot` provides no interface, so its rule uses `required=(ExternalBot,)`: a class is accepted by `registerAdapter` and matches its instances.
- "Проверка адаптера" of the lab is `verifyObject(INotifier, adapter)` for the adapter taken from the registry; `verifyClass(INotifier, LegacySMSAdapter)` is checked in the cases.
- `verifyObject` also demands the declaration: a duck with every member fails with `DoesNotImplement` unless `tentative=True`; a class that lacks several members raises `MultipleInvalid`, not `BrokenImplementation` (the handout's one-method `IUser` gives the latter).
- The handout's screenshots were taken under Windows; the comparison uses the text of the lines, not the prompt.

## 4. Results

`python -m lab10.lab_notifications`:

```
Проверка LegacySMS: True
Проверка объекта: True
Проверка адаптера: True
SMS на номер +7-900-123-45-67: Привет!
```

`python main.py --lab 10` (`run_lab10()`) prints:

```
contract_and_component -> Для Аня: Привет!; save_profile(MemoryStorage) works, save_profile({}) -> TypeError
declared_is_not_checked -> BrokenUser: providedBy True, verifyObject -> 2 x BrokenImplementation (name, get_display_name); one missing method -> BrokenImplementation (ping() was not provided); wrong signature -> BrokenMethodImplementation; a duck with all members: providedBy False, verifyObject -> DoesNotImplement (True only with tentative=True)
declarations -> providedBy(User('а')) = [IUser]; implementedBy(User) = [IUser]; IAdmin extends IUser; names() = get_display_name, name; alsoProvides(duck, IUser) affects that object only; Attribute declares, creates nothing
lab_output -> 4 lines equal the handout; getAdapter(sms, INotifier) -> LegacySMSAdapter wrapping the same object; LegacySMS itself is not an INotifier
send_needs_the_contract -> send_notification(LegacySMS(), ...) -> TypeError: Объект не предоставляет INotifier
email_notifier -> Email для student@example.com: Привет!
second_legacy_api -> one registry, two rules: ILegacySMS -> LegacySMSAdapter, ILegacyMessenger -> LegacyMessengerAdapter; SMS, messenger and email through the same send_notification
missing_adapter -> getAdapter(object(), INotifier) -> ComponentLookupError; queryAdapter -> None (or default='no adapter'); a registry without the send_text rule gives None for LegacyMessenger
registry_is_data -> registerAdapter adds a rule, unregisterAdapter removes it; the other Components() is not affected
automatic_adaptation -> IUser(LegacyUser, None) -> LegacyUserAdapter, IUser(object(), None) -> None; the output equals zope3.py; no zope.component needed
registry_greeter -> 4 lines equal the output of zope4.py
adapter_kinds -> named: 'formal' and 'casual' for one pair of interfaces (no name -> None); multi: (user, channel) -> greeting; subscription: 2 validators for one user, all of them returned
extended_example -> the transcript of zope5.py (4 sections) is reproduced exactly; both adapters of ILegacyUser verified (IUser, IGreeter)
scalability -> print_user(bot): TypeError before, '[Вывод профиля]: Бот bot-42' after registry.registerAdapter(BotToUserAdapter, (ExternalBot,), IUser); print_user and ExternalBot unchanged
```

Tests: `python -m unittest tests.test_lab10` — 12 tests, OK.

| View | Picture |
| --- | --- |
| Window: four services sent through the registry, the unknown object refused, 14/14 cases | [lab10.png](screenshots/lab10.png) |

## 5. Conclusions

An interface separates what the client needs from what a class is: `send_notification` accepts every `INotifier` and refuses `LegacySMS` itself, so an old class is not edited, it is wrapped. The registry makes the choice of the wrapper data: a rule `ILegacySMS -> INotifier` is added or removed at run time, two `Components()` are independent, and a new legacy API (`send_text`, `ExternalBot`) costs one adapter class and one `registerAdapter` line while the client stays unchanged. `@implementer` is only a declaration: `BrokenUser` passes `providedBy` and fails `verifyObject`; and what `verifyObject` passes can still behave wrongly, which tests must catch.

## 6. Control questions

1. **How does an interface differ from the implementing class?**  
   The interface describes what an object can do (methods with signatures, attributes) and has no behaviour; the class does it. An interface is not a base class: the class declares it with `@implementer`, and one class can provide several interfaces, one interface can be provided by many classes.

2. **What does `@implementer` tell the program?**  
   That the class declares to provide the interface: `I.providedBy(obj)` becomes True and the registry can match the object. It creates no methods and checks nothing: `BrokenUser` is declared and empty.

3. **Why is an adapter needed in this lab?**  
   `LegacySMS` has `deliver(phone, text)`, the application works with `INotifier.send(recipient, message)`. The adapter provides `INotifier` and forwards `send` to `deliver`, so the old class stays untouched, and the registry finds the adapter by interface.

4. **Why does `send_notification` depend on `INotifier`, not on `LegacySMS`?**  
   Then any provider works (`EmailNotifier`, adapters of the SMS and `send_text` services, a test double) without changing the function; it depends on the contract, not on a class. `LegacySMS` itself is refused with `TypeError`.

5. **What do `verifyClass` and `verifyObject` check, and what can they not guarantee?**  
   Structure: the declaration, the presence of every method and attribute, compatible signatures (`verifyClass` on the class, `verifyObject` on the instance, so instance attributes are checked too). They do not run the code: that `send` actually sends, the types of attributes and the business meaning need ordinary tests.
