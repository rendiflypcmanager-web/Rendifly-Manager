from __future__ import annotations

import argparse
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent
PAGE_FILES = {
    "": "index.html",
    "comentarios": "comments.html",
    "privacidad": "privacy.html",
    "terminos": "terms.html",
    "cookies": "cookies.html",
}
STATIC_FILES = (
    Path("css/site.css"),
    Path("js/site.js"),
    Path("js/theme-init.js"),
    Path("images/rendifly-icon.png"),
    Path("googlef9ef56743021c086.html"),
)
PUBLIC_ASSETS = (
    "rendifly-autopilot.webp",
    "rendifly-cleanup-capture.webp",
    "rendifly-dashboard-capture.webp",
    "rendifly-desktop-walkthrough.mp4",
    "rendifly-interface-tour.mp4",
    "rendifly-metrics-demo.mp4",
    "rendifly-monitor-demo.mp4",
    "rendifly-photo-gaming-01-screen.webp",
)
ROOT_URL = re.compile(r'(?P<attribute>href|src|poster)=(?P<quote>["\'])/(?P<path>[^"\']*)(?P=quote)')
PAGE_ROUTE = re.compile(r'(?P<base>/[^"\']+)/(?P<route>comentarios|privacidad|terminos|cookies)(?P<quote>["\'])')


def build_site(output: Path, base_path: str) -> None:
    parts = [part for part in base_path.strip("/").split("/") if part]
    if not parts or any(part in {".", ".."} for part in parts):
        raise ValueError("The base path must be a non-empty URL path without dot segments.")
    base = "/" + "/".join(parts)
    if output.exists():
        if not output.is_dir() or any(output.iterdir()):
            raise FileExistsError(f"Output directory must be absent or empty: {output}")
    else:
        output.mkdir(parents=True)

    index = (ROOT / PAGE_FILES[""]).read_text(encoding="utf-8")
    css_version = re.search(r"/css/site\.css\?v=(\d+)", index)
    js_version = re.search(r"/js/site\.js\?v=(\d+)", index)
    if css_version is None or js_version is None:
        raise ValueError("The index page must declare cache versions for site.css and site.js.")

    for route, filename in PAGE_FILES.items():
        html = (ROOT / filename).read_text(encoding="utf-8")
        html = ROOT_URL.sub(
            lambda match: (
                f'{match["attribute"]}={match["quote"]}{base}/'
                f'{match["path"]}{match["quote"]}'
            ),
            html,
        )
        html = PAGE_ROUTE.sub(
            lambda match: f'{match["base"]}/{match["route"]}/{match["quote"]}',
            html,
        )
        html = re.sub(r"(/css/site\.css\?v=)\d+", rf"\g<1>{css_version.group(1)}", html)
        html = re.sub(r"(/js/site\.js\?v=)\d+", rf"\g<1>{js_version.group(1)}", html)
        target = output / route / "index.html" if route else output / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html, encoding="utf-8")

    for relative_path in STATIC_FILES:
        source = ROOT / relative_path
        if not source.is_file():
            raise FileNotFoundError(f"Required public site file is missing: {source}")
        target = output / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

    for filename in PUBLIC_ASSETS:
        source = ROOT / "assets" / filename
        if not source.is_file():
            raise FileNotFoundError(f"Required public media asset is missing: {source}")
        target = output / "assets" / filename
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)

    (output / ".nojekyll").write_text("", encoding="utf-8")
    (output / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build the public GitHub Pages site.")
    parser.add_argument("--base-path", default="/Rendifly-Manager")
    parser.add_argument("--output", type=Path, default=Path("dist"))
    args = parser.parse_args()
    build_site(args.output.resolve(), args.base_path)
    print(f"GitHub Pages site built at {args.output.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
