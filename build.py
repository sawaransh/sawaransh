"""Regenerate the GitHub profile README and its theme-specific banners."""

import argparse
import json
from pathlib import Path
from string import Template
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent


def banner_values(profile, palette):
    phrases = profile["terminal_lines"]
    seconds = profile["seconds_per_line"]
    duration = seconds * len(phrases)
    delays = []
    lines = []
    for index, phrase in enumerate(phrases):
        if index:
            delay = (len(phrases) - index) * seconds
            delays.append(f".line:nth-child({index + 1}) {{ animation-delay: -{delay}s; }}")
        opacity = ' opacity="0"' if index else ""
        lines.append(
            f'<text class="line" x="85" y="221"{opacity}>{escape(phrase)}'
            '<tspan class="cursor" dx="8" opacity=".8">▏</tspan></text>'
        )
    return {
        **palette,
        "name": escape(profile["name"]),
        "handle": escape(profile["handle"]),
        "duration": duration,
        "visible_percent": f"{100 / len(phrases):.8f}",
        "delays": "\n      ".join(delays),
        "lines": "\n      ".join(lines),
    }


def profile_files(profile):
    template = Template((ROOT / "header.svg.template").read_text(encoding="utf-8"))
    files = {
        f"profile-{theme}.svg": template.substitute(banner_values(profile, palette))
        for theme, palette in profile["palettes"].items()
    }
    alt = escape(f"Hi, I’m {profile['name']}", {'"': "&quot;"})
    topics = " · ".join(f"`{topic}`" for topic in profile["focus"])
    readme = [
        "<picture>",
        '  <source media="(prefers-color-scheme: dark)" srcset="./profile-dark.svg">',
        '  <source media="(prefers-color-scheme: light)" srcset="./profile-light.svg">',
        f'  <img alt="{alt}" src="./profile-dark.svg" width="960">',
        "</picture>",
        "",
        profile["bio"],
        "",
        topics,
        "",
        f'[Portfolio]({profile["portfolio"]})',
        "",
    ]
    return {**files, "README.md": "\n".join(readme)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated files without changing them")
    args = parser.parse_args()
    profile = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    total_lines = len(profile["terminal_lines"])
    if total_lines < 2 or profile["seconds_per_line"] <= 0:
        parser.error("Use at least two terminal lines and a positive duration.")
    for name, contents in profile_files(profile).items():
        path = ROOT / name
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != contents:
                parser.exit(1, f"{name} is out of date. Run python3 build.py.\n")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(contents, encoding="utf-8")


if __name__ == "__main__":
    main()
