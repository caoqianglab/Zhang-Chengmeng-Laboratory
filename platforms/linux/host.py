"""Linux process integration for the shared research host."""
import argparse
import os
from pathlib import Path
import sys
import threading
import webbrowser

FROZEN = getattr(sys, "frozen", False)
if not FROZEN:
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "app"))

import main


def configure_tls():
    # A bundled interpreter may have been built against a different OpenSSL prefix.
    if "SSL_CERT_FILE" not in os.environ:
        for filename in ("/etc/ssl/certs/ca-certificates.crt",
                         "/etc/pki/tls/certs/ca-bundle.crt",
                         "/etc/ssl/ca-bundle.pem", "/etc/ssl/cert.pem"):
            if Path(filename).is_file():
                os.environ["SSL_CERT_FILE"] = filename
                break


def desktop_entry(install):
    if not FROZEN:
        raise SystemExit("Use the extracted Linux release to create a desktop entry.")
    data = Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local" / "share")
    if not data.is_absolute():
        raise SystemExit("XDG_DATA_HOME must be an absolute path.")
    entry = data / "applications" / "org.caoqianglab.ZCL.desktop"
    root = Path(sys.executable).resolve().parents[1]
    if not install:
        entry.unlink(missing_ok=True)
        print("Removed desktop entry:", entry)
        return
    # Desktop Entry has its own quoting rules. Never run a user-provided shell command.
    executable = str(root / "ZCL")
    if any(ord(ch) < 32 for ch in executable):
        raise SystemExit("Move the extracted application to a folder without control characters.")
    quoted = "".join("\\" + c if c in '\\`"$' else c for c in executable)
    quoted = quoted.replace("\\", "\\\\").replace("%", "%%")
    icon = str(root / "mark.svg").replace("\\", "\\\\")
    entry.parent.mkdir(parents=True, exist_ok=True)
    text = (
        "[Desktop Entry]\nType=Application\n"
        "Name=Zhang Chengmeng’s Laboratory\n"
        "Comment=Local workspace for transgender and gender-diverse health research\n"
        f'Exec="{quoted}"\nIcon={icon}\n'
        "Terminal=false\nCategories=Education;Science;\n"
    )
    entry.write_text(text, encoding="utf-8")
    print("Installed desktop entry:", entry)


def main_linux():
    args = sys.argv[1:]
    if args in (["--install-desktop"], ["--remove-desktop"]):
        return desktop_entry(args[0] == "--install-desktop")
    if args == ["--version"]:
        print(main.VERSION)
        return
    parser = argparse.ArgumentParser(prog="ZCL", allow_abbrev=False,
        description="Zhang Chengmeng’s Laboratory · Linux",
        epilog="Other commands: --version, --install-desktop, --remove-desktop")
    parser.add_argument("--no-browser", action="store_true", help="Print the local URL without launching a browser")
    parser.add_argument("--port", action="append", help="Loopback port (0 for automatic selection)")
    parser.add_argument("--dev", action="store_true", help=argparse.SUPPRESS)
    parsed = parser.parse_args(args)
    if parsed.port:
        port = parsed.port[0]
        if len(parsed.port) != 1 or not port.isascii() or not port.isdigit() or len(port) > 5 or int(port) > 65535:
            parser.error("Specify one port from 0 to 65535. Use 0 for automatic selection.")
        # Normalise --port=NNNN and --port NNNN for the shared launcher.
        sys.argv[1:] = ["--port", port] + [f for f in ("--no-browser", "--dev") if f in args]
    configure_tls()
    # A custom BROWSER command may wait for the page to load before it
    # returns. Start serving requests independently of that command.
    original = webbrowser.open

    def open_browser(url):
        saved = os.environ.get("LD_LIBRARY_PATH")
        try:
            if FROZEN:
                # Desktop browsers need their own libraries.
                os.environ.pop("LD_LIBRARY_PATH", None)
                if "LD_LIBRARY_PATH_ORIG" in os.environ:
                    os.environ["LD_LIBRARY_PATH"] = os.environ["LD_LIBRARY_PATH_ORIG"]
            original(url)
        except (webbrowser.Error, OSError, ValueError):
            print("Open the local address printed above in your browser.", file=sys.stderr)
        finally:
            if FROZEN:
                if saved is None:
                    os.environ.pop("LD_LIBRARY_PATH", None)
                else:
                    os.environ["LD_LIBRARY_PATH"] = saved

    def handoff(url):
        threading.Thread(target=open_browser, args=(url,), daemon=True).start()

    webbrowser.open = handoff
    try:
        main.launch()
    except KeyboardInterrupt:
        pass
    except OSError as exc:
        raise SystemExit("Unable to start the local workspace: " + str(exc)) from exc


if __name__ == "__main__":
    main_linux()
