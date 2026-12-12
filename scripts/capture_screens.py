"""Captura prints das telas do app (build web) para as evidências dos PRs da fábrica.

Uso: python scripts/capture_screens.py <url-base> <pasta-de-saída>

As telas ficam registradas em app/screens.json:
    [{"name": "Início", "path": "/", "wait_for": "texto que aparece com a tela pronta"}]
`wait_for` é opcional e compara o texto exato de um elemento.
Cada tela gera um print mobile e um desktop.
"""

import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import NotRequired, TypedDict

from playwright.sync_api import Page, ViewportSize, sync_playwright

SCREENS_FILE = Path(__file__).resolve().parent.parent / "app" / "screens.json"
VIEWPORTS: dict[str, ViewportSize] = {
    "mobile": {"width": 390, "height": 844},
    "desktop": {"width": 1280, "height": 800},
}
READY_TIMEOUT_MS = 15_000
SETTLE_DELAY_MS = 1_500


class Screen(TypedDict):
    name: str
    path: str
    wait_for: NotRequired[str]


def load_screens(config_file: Path) -> list[Screen]:
    screens: list[Screen] = json.loads(config_file.read_text(encoding="utf-8"))
    return screens


def slugify(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_name.lower()).strip("-")


def open_screen(page: Page, base_url: str, screen: Screen) -> None:
    page.goto(base_url.rstrip("/") + screen["path"], wait_until="load")
    if "wait_for" in screen:
        page.get_by_text(screen["wait_for"], exact=True).first.wait_for(timeout=READY_TIMEOUT_MS)
    page.wait_for_timeout(SETTLE_DELAY_MS)


def capture_screen(page: Page, base_url: str, screen: Screen, output_dir: Path) -> list[Path]:
    captured: list[Path] = []
    for viewport_name, viewport in VIEWPORTS.items():
        page.set_viewport_size(viewport)
        open_screen(page, base_url, screen)
        image = output_dir / f"{slugify(screen['name'])}-{viewport_name}.png"
        page.screenshot(path=image, full_page=True)
        captured.append(image)
    return captured


def main() -> int:
    base_url, output_dir = sys.argv[1], Path(sys.argv[2])
    output_dir.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        for screen in load_screens(SCREENS_FILE):
            for image in capture_screen(page, base_url, screen, output_dir):
                print(image)
        browser.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
