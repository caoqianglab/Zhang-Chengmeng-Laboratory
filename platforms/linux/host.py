"""Linux process integration for the shared research host."""
import os
from pathlib import Path
import sys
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
    if args == ["--help"]:
        print("ZCL [--no-browser] [--port 1024..65535] | --version | "
              "--install-desktop | --remove-desktop")
        return
    if "--port" in args:
        i = args.index("--port") + 1
        if i >= len(args) or not args[i].isascii() or not args[i].isdigit() or len(args[i]) > 5 or not 0 <= int(args[i]) <= 65535:
            raise SystemExit("Specify a port from 0 to 65535. Use 0 for automatic selection.")
    configure_tls()
    if FROZEN:
        # The host uses bundled libraries. Launch desktop browsers with their own.
        original = webbrowser.open

        def open_browser(url):
            saved = os.environ.pop("LD_LIBRARY_PATH", None)
            if "LD_LIBRARY_PATH_ORIG" in os.environ:
                os.environ["LD_LIBRARY_PATH"] = os.environ["LD_LIBRARY_PATH_ORIG"]
            try:
                return original(url)
            except (webbrowser.Error, OSError):
                return False  # The terminal also displays the loopback URL.
            finally:
                if saved is None:
                    os.environ.pop("LD_LIBRARY_PATH", None)
                else:
                    os.environ["LD_LIBRARY_PATH"] = saved

        webbrowser.open = open_browser
    try:
        main.launch()
    except KeyboardInterrupt:
        pass
    except OSError as exc:
        raise SystemExit("Unable to start the local workspace: " + str(exc)) from exc


if __name__ == "__main__":
    main_linux()
