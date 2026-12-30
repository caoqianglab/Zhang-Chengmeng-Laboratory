"""Recreate the Chinese interface from versioned English sources and catalogs."""
from pathlib import Path
import argparse
import shell
import research
import importlib.util

# Use an explicit local filename even when a standard module is preloaded.
spec = importlib.util.spec_from_file_location('stats_catalog', Path(__file__).with_name('statistics.py'))
stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stats)
WEB = Path(__file__).resolve().parents[2] / "app" / "web"
CATALOGS = {
    shell: "index.html core.js work.js assistant.js model-context.js",
    research: "library.js guide.js voices.js",
    stats: "methods.js quant.js paired.js demand.js identity.js service-map.js protocol.js",
}


def build(check=False):
    dest = WEB / "zh"
    if not check:
        dest.mkdir(exist_ok=True)
    expected = set()
    for catalog, names in CATALOGS.items():
        for name in names.split():
            original = (WEB / name).read_text(encoding="utf-8")
            localized = "\n".join(line.rstrip() for line in catalog.translate(name, original).splitlines()).rstrip() + "\n"
            assert localized != original, name
            path = dest / name
            expected.add(path)
            if check:
                if not path.exists() or path.read_text(encoding="utf-8") != localized:
                    raise SystemExit(f"Stale translation: {name}. Run python -B tools/locale/build.py")
            else:
                path.write_text(localized, encoding="utf-8", newline="\n")
    extra = set(dest.iterdir()) - expected
    if extra:
        raise SystemExit(f"Unexpected language files {extra}")
    print("Verified" if check else "Generated", len(expected), "localized resources")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    build(parser.parse_args().check)
