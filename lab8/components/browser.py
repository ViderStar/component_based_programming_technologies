"""Item 2: a component that starts a Web Browser."""

from __future__ import annotations

import subprocess
import sys
import webbrowser

from lab8.components.base import Component, Plan
from lab8.system import ComponentError, require_mac_app

DEFAULT_URL = "https://www.bsuir.by/"


class Browser(Component):
    name = "browser"
    handout_item = 2
    title = "Web browser"
    description = "Opens a URL in the default browser (webbrowser); option app='Safari' picks a macOS application."
    arg_label = "URL"
    arg_default = DEFAULT_URL

    def _plan(self, arg: str | None, app: str | None = None) -> Plan:
        url = arg or DEFAULT_URL
        if app and sys.platform == "darwin":
            def action():
                require_mac_app(app)
                subprocess.run(["open", "-a", app, url], check=True)
                return f"{app} opened {url}", {"url": url, "app": app}

            return Plan(f"open -a {app!r} {url!r}", action)

        def action():
            if not webbrowser.open(url, new=2):
                raise ComponentError("no web browser could be started")
            return f"default browser opened {url}", {"url": url}

        return Plan(f"webbrowser.open({url!r}, new=2)", action)

    def plan_windows(self, arg: str | None = None, app: str | None = None, **_options) -> Plan:
        return self._plan(arg)

    def plan_mac(self, arg: str | None = None, app: str | None = None, **_options) -> Plan:
        return self._plan(arg, app)

    def plan_linux(self, arg: str | None = None, app: str | None = None, **_options) -> Plan:
        return self._plan(arg)


COMPONENT = Browser()
