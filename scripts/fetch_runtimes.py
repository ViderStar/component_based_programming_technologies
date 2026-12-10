#!/usr/bin/env python3
"""Prepare the runtimes for Labs 3-5 and 7.

* Brython: `brython.js` and `brython_stdlib.js` are copied from the installed `brython` package into
  `lab3/site/`, so the page works without a CDN (the handout recommends a local installation).
* Jython: the standalone jar is downloaded from Maven Central into `tools/` and checked against the
  SHA-1 that Maven publishes next to it.
* Tomcat (Lab 5): Tomcat 9 (still `javax.servlet`, like the handout) is unpacked into `tools/` after a
  SHA-512 check. Tomcat 8.5 starts on JDK 17, but its JSP compiler (ecj 4.5/4.6) cannot read some JDK 17
  classes, for example `java.lang.System`.
* .NET SDK (Lab 7): the latest SDK of the LTS channel is unpacked into `tools/dotnet/` after a SHA-512 check
  against Microsoft's release metadata; nothing is installed system-wide.
"""

from __future__ import annotations

import hashlib
import json
import platform
import shutil
import sys
import tarfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from configs.cfg import TOOLS_DIR  # noqa: E402

JYTHON_VERSION = "2.7.3"
JYTHON_URL = f"https://repo1.maven.org/maven2/org/python/jython-standalone/{JYTHON_VERSION}/jython-standalone-{JYTHON_VERSION}.jar"
SITE = ROOT / "lab3" / "site"
TOMCAT_VERSION = "9.0.122"
TOMCAT_PATH = f"tomcat/tomcat-9/v{TOMCAT_VERSION}/bin/apache-tomcat-{TOMCAT_VERSION}.tar.gz"
# the CDN keeps only current releases and is fast; the archive keeps every release but is slow
TOMCAT_MIRRORS = ("https://dlcdn.apache.org/", "https://archive.apache.org/dist/")
DOTNET_CHANNEL = "10.0"  # LTS
DOTNET_METADATA = f"https://builds.dotnet.microsoft.com/dotnet/release-metadata/{DOTNET_CHANNEL}/releases.json"


def fetch_brython() -> None:
    import brython

    data = Path(brython.__file__).parent / "data"
    SITE.mkdir(parents=True, exist_ok=True)
    for name in ("brython.js", "brython_stdlib.js"):
        shutil.copyfile(data / name, SITE / name)
        print("brython ->", SITE / name)


def fetch_jython() -> None:
    TOOLS_DIR.mkdir(parents=True, exist_ok=True)
    target = TOOLS_DIR / f"jython-standalone-{JYTHON_VERSION}.jar"
    with urllib.request.urlopen(JYTHON_URL + ".sha1", timeout=30) as response:
        expected = response.read().decode("ascii").split()[0]
    if target.exists() and hashlib.sha1(target.read_bytes()).hexdigest() == expected:
        print("jython up to date ->", target)
        return
    with urllib.request.urlopen(JYTHON_URL, timeout=300) as response:
        payload = response.read()
    actual = hashlib.sha1(payload).hexdigest()
    if actual != expected:
        raise SystemExit(f"SHA-1 mismatch for {JYTHON_URL}: {actual} != {expected}")
    target.write_bytes(payload)
    print(f"jython {JYTHON_VERSION} ({len(payload) // 1024} KiB, sha1 ok) ->", target)


def fetch_tomcat() -> None:
    target = TOOLS_DIR / f"apache-tomcat-{TOMCAT_VERSION}"
    if (target / "bin" / "bootstrap.jar").exists():
        print("tomcat up to date ->", target)
        return
    for mirror in TOMCAT_MIRRORS:
        url = mirror + TOMCAT_PATH
        try:
            with urllib.request.urlopen(url + ".sha512", timeout=30) as response:
                expected = response.read().decode("ascii").split()[0]
            with urllib.request.urlopen(url, timeout=600) as response:
                payload = response.read()
            break
        except OSError as exc:
            print(f"tomcat: {url} failed ({exc})")
    else:
        raise SystemExit("Tomcat could not be downloaded from any mirror")
    if hashlib.sha512(payload).hexdigest() != expected:
        raise SystemExit(f"SHA-512 mismatch for {url}")
    archive = TOOLS_DIR / f"apache-tomcat-{TOMCAT_VERSION}.tar.gz"
    archive.write_bytes(payload)
    with tarfile.open(archive) as tar:
        tar.extractall(TOOLS_DIR, filter="data")
    archive.unlink()
    print(f"tomcat {TOMCAT_VERSION} ({len(payload) // 1024} KiB, sha512 ok) ->", target)


def _dotnet_rid() -> str:
    system = {"Darwin": "osx", "Linux": "linux", "Windows": "win"}[platform.system()]
    arch = {"arm64": "arm64", "aarch64": "arm64", "x86_64": "x64", "AMD64": "x64"}[platform.machine()]
    return f"{system}-{arch}"


def fetch_dotnet() -> None:
    target = TOOLS_DIR / "dotnet"
    with urllib.request.urlopen(DOTNET_METADATA, timeout=30) as response:
        metadata = json.load(response)
    version = metadata["latest-sdk"]
    if (target / "sdk" / version).is_dir():
        print("dotnet up to date ->", target)
        return
    release = next(item for item in metadata["releases"] if item["sdk"]["version"] == version)
    rid = _dotnet_rid()
    suffix = ".zip" if rid.startswith("win") else ".tar.gz"
    entry = next(item for item in release["sdk"]["files"] if item["rid"] == rid and item["name"].endswith(suffix))
    with urllib.request.urlopen(entry["url"], timeout=900) as response:
        payload = response.read()
    if hashlib.sha512(payload).hexdigest() != entry["hash"].lower():
        raise SystemExit(f"SHA-512 mismatch for {entry['url']}")
    target.mkdir(parents=True, exist_ok=True)
    archive = TOOLS_DIR / f"dotnet-sdk-{version}{suffix}"
    archive.write_bytes(payload)
    if suffix == ".zip":
        import zipfile

        with zipfile.ZipFile(archive) as bundle:
            bundle.extractall(target)
    else:
        with tarfile.open(archive) as tar:
            tar.extractall(target, filter="tar")  # keeps the executable bits of dotnet and its host libraries
    archive.unlink()
    print(f"dotnet SDK {version} {rid} ({len(payload) // 1024 // 1024} MiB, sha512 ok) ->", target)


def main() -> None:
    fetch_brython()
    fetch_jython()
    fetch_tomcat()
    fetch_dotnet()


if __name__ == "__main__":
    main()
