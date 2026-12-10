"""Lab 10 window: pick a service, send through the registry and send_notification, see which adapter was chosen."""

from __future__ import annotations

import wx
from zope.interface.interfaces import ComponentLookupError

from lab10 import cases
from lab10 import lab_notifications as notifications
from lab10.lab_notifications import (
    EmailNotifier,
    ILegacyMessenger,
    INotifier,
    LegacyMessenger,
    LegacyMessengerAdapter,
    LegacySMS,
)
from ui.cases import CasePanel
from ui.theme import MUTED, PAGE_BG, append_log, apply_window_icon, make_header, make_log, styled_button

# service -> (factory, a typical recipient)
SERVICES = {
    "LegacySMS (deliver)": (LegacySMS, "+7-900-123-45-67"),
    "LegacyMessenger (send_text)": (LegacyMessenger, "+7-900-111-22-33"),
    "EmailNotifier (INotifier)": (EmailNotifier, "student@example.com"),
    "object() (no interface)": (object, "nobody"),
}


def _caption(parent: wx.Window, label: str) -> wx.StaticText:
    caption = wx.StaticText(parent, label=label)
    caption.SetFont(wx.Font(11, wx.FONTFAMILY_SWISS, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD))
    return caption


class SendPanel(wx.Panel):
    """service + recipient + message -> getAdapter / queryAdapter -> send_notification."""

    def __init__(self, parent: wx.Window) -> None:
        super().__init__(parent)
        self.SetBackgroundColour(wx.WHITE)
        self.registry = notifications.build_registry()

        sizer = wx.BoxSizer(wx.VERTICAL)
        sizer.Add(_caption(self, "Service object"), 0, wx.ALL, 10)
        grid = wx.FlexGridSizer(cols=2, vgap=8, hgap=12)
        grid.AddGrowableCol(1)

        grid.Add(wx.StaticText(self, label="Service"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.service = wx.Choice(self, choices=list(SERVICES))
        self.service.SetSelection(0)
        self.service.Bind(wx.EVT_CHOICE, self._on_service)
        grid.Add(self.service, 1, wx.EXPAND)

        grid.Add(wx.StaticText(self, label="Recipient"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.recipient = wx.TextCtrl(self, value=SERVICES["LegacySMS (deliver)"][1])
        grid.Add(self.recipient, 1, wx.EXPAND)

        grid.Add(wx.StaticText(self, label="Message"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.message = wx.TextCtrl(self, value="Привет!")
        grid.Add(self.message, 1, wx.EXPAND)

        grid.Add(wx.StaticText(self, label="Lookup"), 0, wx.ALIGN_CENTER_VERTICAL)
        self.lookup = wx.RadioBox(self, choices=["getAdapter", "queryAdapter"], style=wx.RA_SPECIFY_COLS)
        grid.Add(self.lookup, 1, wx.EXPAND)
        sizer.Add(grid, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 14)

        row = wx.BoxSizer(wx.HORIZONTAL)
        send = styled_button(self, "Send")
        send.Bind(wx.EVT_BUTTON, lambda _e: self.send())
        row.Add(send, 0, wx.RIGHT, 8)
        self.rule = styled_button(self, "Unregister send_text rule", primary=False)
        self.rule.Bind(wx.EVT_BUTTON, lambda _e: self.toggle_messenger_rule())
        row.Add(self.rule, 0)
        sizer.Add(row, 0, wx.ALL, 12)

        self.verdict = wx.StaticText(self, label="Press Send: INotifier is looked up in the registry, then send_notification runs.")
        self.verdict.SetFont(wx.Font(13, wx.FONTFAMILY_SWISS, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL))
        sizer.Add(self.verdict, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 12)

        sizer.Add(_caption(self, "Registered adapters"), 0, wx.LEFT | wx.RIGHT, 10)
        self.table = wx.ListCtrl(self, style=wx.LC_REPORT | wx.LC_SINGLE_SEL, size=(-1, 90))
        for index, (title, width) in enumerate((("required", 150), ("provided", 100), ("adapter", 220), ("name", 60))):
            self.table.InsertColumn(index, title, width=width)
        sizer.Add(self.table, 0, wx.EXPAND | wx.ALL, 10)

        hint = wx.StaticText(self, label="verifyClass / verifyObject, the lookup errors and the other examples of the handout are in the cases on the right.")
        hint.SetForegroundColour(MUTED)
        sizer.Add(hint, 0, wx.LEFT | wx.RIGHT, 12)
        self.log = make_log(self, height=160)
        sizer.Add(self.log, 1, wx.EXPAND | wx.ALL, 10)
        self.SetSizer(sizer)
        self.refresh_rules()

    def _on_service(self, _event: wx.Event) -> None:
        self.recipient.SetValue(list(SERVICES.values())[self.service.GetSelection()][1])

    def refresh_rules(self) -> None:
        self.table.DeleteAllItems()
        for registration in self.registry.registeredAdapters():
            self.table.Append(
                [
                    ", ".join(getattr(spec, "__name__", str(spec)) for spec in registration.required),
                    registration.provided.__name__,
                    registration.factory.__name__,
                    registration.name or "''",
                ]
            )

    def toggle_messenger_rule(self) -> None:
        if any(r.factory is LegacyMessengerAdapter for r in self.registry.registeredAdapters()):
            self.registry.unregisterAdapter(LegacyMessengerAdapter, required=(ILegacyMessenger,), provided=INotifier)
            self.rule.SetLabel("Register send_text rule")
            append_log(self.log, "registry: ILegacyMessenger -> INotifier removed")
        else:
            self.registry.registerAdapter(LegacyMessengerAdapter, required=(ILegacyMessenger,), provided=INotifier)
            self.rule.SetLabel("Unregister send_text rule")
            append_log(self.log, "registry: ILegacyMessenger -> INotifier registered")
        self.refresh_rules()
        self.Layout()

    def send(self) -> None:
        name = self.service.GetStringSelection()
        service = list(SERVICES.values())[self.service.GetSelection()][0]()
        recipient, message = self.recipient.GetValue(), self.message.GetValue()
        strict = self.lookup.GetSelection() == 0
        try:
            if INotifier.providedBy(service):
                notifier, how = service, "provides INotifier, no adapter"
            elif strict:
                notifier, how = self.registry.getAdapter(service, INotifier), "getAdapter"
            else:
                notifier, how = self.registry.queryAdapter(service, INotifier), "queryAdapter"
                if notifier is None:
                    raise LookupError("queryAdapter returned None")
        except (ComponentLookupError, LookupError) as error:
            label = type(error).__name__ if isinstance(error, ComponentLookupError) else "None"
            self.verdict.SetLabel(f"{name}: no adapter ({label})")
            append_log(self.log, f"{name}: {"getAdapter" if strict else "queryAdapter"} -> {label}; nothing was sent")
            self.Layout()
            return
        printed = cases.capture(lambda: notifications.send_notification(notifier, recipient, message))
        self.verdict.SetLabel(printed.strip())
        append_log(self.log, f"{name}: {how} -> {type(notifier).__name__}; send_notification -> {printed.strip()}")
        self.Layout()


class Lab10Frame(wx.Frame):
    def __init__(self, parent: wx.Window | None = None) -> None:
        super().__init__(parent, title="Lab 10", size=(1180, 720))
        apply_window_icon(self)
        root = wx.Panel(self)
        root.SetBackgroundColour(PAGE_BG)
        layout = wx.BoxSizer(wx.VERTICAL)
        layout.Add(make_header(root, "Lab 10  Interfaces and adapters: zope.interface"), 0, wx.EXPAND)

        body = wx.BoxSizer(wx.HORIZONTAL)
        self.send_panel = SendPanel(root)
        body.Add(self.send_panel, 1, wx.EXPAND | wx.ALL, 8)
        self.cases = CasePanel(
            root,
            [
                ("contract + component", cases.contract_and_component),
                ("declared ≠ checked", cases.declared_is_not_checked),
                ("providedBy, implementedBy", cases.declarations),
                ("lab output (4 lines)", cases.lab_output),
                ("why an adapter", cases.send_needs_the_contract),
                ("EmailNotifier", cases.email_notifier),
                ("second legacy API", cases.second_legacy_api),
                ("missing adapter", cases.missing_adapter),
                ("registry is data", cases.registry_is_data),
                ("IUser(obj, None)", cases.automatic_adaptation),
                ("registry + greeter", cases.registry_greeter),
                ("adapter kinds", cases.adapter_kinds),
                ("zope5 transcript", cases.extended_example),
                ("scalability: bot", cases.scalability),
            ],
        )
        body.Add(self.cases, 0, wx.EXPAND | wx.ALL, 8)
        layout.Add(body, 1, wx.EXPAND)
        root.SetSizer(layout)
        self.Centre()
