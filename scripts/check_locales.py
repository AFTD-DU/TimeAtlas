#!/usr/bin/env python3
"""Validate Android string resources across all supported TimeAtlas locales."""
from collections import Counter
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
LOCALES = {
    "简体中文": "app/src/main/res/values/strings.xml",
    "English": "app/src/main/res/values-en/strings.xml",
    "Deutsch": "app/src/main/res/values-de/strings.xml",
    "Français": "app/src/main/res/values-fr/strings.xml",
    "Español": "app/src/main/res/values-es/strings.xml",
    "日本語": "app/src/main/res/values-ja/strings.xml",
    "한국어": "app/src/main/res/values-ko/strings.xml",
    "Bahasa Melayu": "app/src/main/res/values-ms/strings.xml",
}
PLACEHOLDER = re.compile(r"%(?:[1-9][0-9]*\$)?[sdif]")

def load_resources(label: str, relative_path: str):
    path = ROOT / relative_path
    if not path.is_file():
        raise ValueError(f"{label}: resource file missing: {relative_path}")
    raw = path.read_text(encoding="utf-8")
    # Android string resources require apostrophes to be escaped with a backslash.
    for line_number, line in enumerate(raw.splitlines(), 1):
        if line.lstrip().startswith("<string") and "'" in line.replace(chr(92) + "'", ""):
            raise ValueError(f"{label}:{line_number}: unescaped apostrophe in Android string resource")
    root = ET.parse(path).getroot()
    values = {}
    duplicates = []
    for element in root:
        if element.tag != "string":
            continue
        key = element.attrib.get("name")
        if not key:
            raise ValueError(f"{label}: string resource without a name")
        if key in values:
            duplicates.append(key)
        values[key] = "".join(element.itertext())
    if duplicates:
        raise ValueError(f"{label}: duplicate keys: {', '.join(sorted(set(duplicates)))}")
    return values

def main():
    resources = {name: load_resources(name, path) for name, path in LOCALES.items()}
    base_name = "简体中文"
    base = resources[base_name]
    failed = False
    for locale, values in resources.items():
        missing = sorted(set(base) - set(values))
        extra = sorted(set(values) - set(base))
        if missing or extra:
            failed = True
            print(f"FAIL {locale}: missing={missing}; extra={extra}")
            continue
        for key, source in base.items():
            expected = Counter(PLACEHOLDER.findall(source))
            actual = Counter(PLACEHOLDER.findall(values[key]))
            if expected != actual:
                failed = True
                print(f"FAIL {locale}/{key}: placeholder mismatch; expected={dict(expected)}, actual={dict(actual)}")
    if failed:
        return 1
    print(f"Locale validation passed: {len(LOCALES)} languages, {len(base)} string keys, matching placeholders.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
