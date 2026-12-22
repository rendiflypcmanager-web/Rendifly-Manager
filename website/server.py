from __future__ import annotations

import argparse
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent
PAGES = {
    "/": "index.html",
    "/comentarios": "comments.html",
    "/privacidad": "privacy.html",
    "/terminos": "terms.html",
    "/cookies": "cookies.html",
}
REPOSITORY_REDIRECTS = {
    "/licencia": "https://github.com/rendiflypcmanager-web/Rendifly-Manager/blob/main/LICENSE",
    "/licencias": "https://github.com/rendiflypcmanager-web/Rendifly-Manager/blob/main/THIRD-PARTY-NOTICES.md",
    "/datos-locales": "https://github.com/rendiflypcmanager-web/Rendifly-Manager/blob/main/docs/LOCAL_FEATURES.md",
}
STATIC_FILES = {
    "/css/site.css": "text/css; charset=utf-8",
    "/js/site.js": "text/javascript; charset=utf-8",
    "/js/theme-init.js": "text/javascript; charset=utf-8",
    "/images/rendifly-icon.png": "image/png",
    "/assets/rendifly-home.webp": "image/webp",
    "/assets/rendifly-autopilot.webp": "image/webp",
    "/assets/rendifly-gaming.webp": "image/webp",
    "/assets/rendifly-performance.webp": "image/webp",
    "/assets/rendifly-cleanup-capture.webp": "image/webp",
    "/assets/rendifly-dashboard-capture.webp": "image/webp",
    "/assets/rendifly-photo-gaming-01-screen.webp": "image/webp",
    "/assets/rendifly-desktop-walkthrough.mp4": "video/mp4",
    "/assets/rendifly-interface-tour.mp4": "video/mp4",
    "/assets/rendifly-monitor-demo.mp4": "video/mp4",
    "/assets/rendifly-metrics-demo.mp4": "video/mp4",
}


class SiteHandler(BaseHTTPRequestHandler):
    server_version = "RendiflySite"
    sys_version = ""

    def log_message(self, _format: str, *_args: object) -> None:
        return

    def _send(self, status: int, body: bytes, content_type: str, cache: str = "no-store", extra_headers: tuple[tuple[str, str], ...] = ()) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Permissions-Policy", "camera=(), microphone=(), geolocation=()")
        self.send_header("Content-Security-Policy", "default-src 'self'; img-src 'self'; style-src 'self'; script-src 'self'; connect-src 'none'; font-src 'self'; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'none'")
        for name, value in extra_headers:
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _send_video(self, path: Path, content_type: str) -> None:
        size = path.stat().st_size
        range_header = self.headers.get("Range")
        if not range_header:
            self._send(
                HTTPStatus.OK,
                path.read_bytes(),
                content_type,
                "public, max-age=86400",
                (("Accept-Ranges", "bytes"),),
            )
            return

        match = re.fullmatch(r"bytes=(\d*)-(\d*)", range_header.strip())
        if not match or (not match.group(1) and not match.group(2)):
            self._send(
                HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE,
                b"",
                content_type,
                "public, max-age=86400",
                (("Accept-Ranges", "bytes"), ("Content-Range", f"bytes */{size}")),
            )
            return

        try:
            if not match.group(1):
                suffix_length = int(match.group(2))
                if suffix_length <= 0:
                    raise ValueError("Invalid byte range.")
                start = max(size - suffix_length, 0)
                end = size - 1
            else:
                start = int(match.group(1))
                end = int(match.group(2)) if match.group(2) else size - 1
                if start >= size or start > end:
                    raise ValueError("Invalid byte range.")
                end = min(end, size - 1)
        except ValueError:
            self._send(
                HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE,
                b"",
                content_type,
                "public, max-age=86400",
                (("Accept-Ranges", "bytes"), ("Content-Range", f"bytes */{size}")),
            )
            return

        with path.open("rb") as media_file:
            media_file.seek(start)
            body = media_file.read(end - start + 1)
        self._send(
            HTTPStatus.PARTIAL_CONTENT,
            body,
            content_type,
            "public, max-age=86400",
            (
                ("Accept-Ranges", "bytes"),
                ("Content-Range", f"bytes {start}-{end}/{size}"),
            ),
        )

    def do_GET(self) -> None:
        path = unquote(urlsplit(self.path).path)
        if path == "/index.html":
            self.send_response(HTTPStatus.PERMANENT_REDIRECT)
            self.send_header("Location", "/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if path in REPOSITORY_REDIRECTS:
            self.send_response(HTTPStatus.TEMPORARY_REDIRECT)
            self.send_header("Location", REPOSITORY_REDIRECTS[path])
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if path in {"/descargar", "/download"}:
            self.send_response(HTTPStatus.TEMPORARY_REDIRECT)
            self.send_header("Location", "https://github.com/rendiflypcmanager-web/Rendifly-Manager/releases")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        if path in PAGES:
            body = (ROOT / PAGES[path]).read_bytes()
            self._send(HTTPStatus.OK, body, "text/html; charset=utf-8")
            return
        if path == "/robots.txt":
            self._send(HTTPStatus.OK, b"User-agent: *\nAllow: /\n", "text/plain; charset=utf-8")
            return
        if path in {"/sitemap.xml"}:
            urls = "".join(f"<url><loc>{path}</loc></url>" for path in PAGES)
            body = f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'.encode()
            self._send(HTTPStatus.OK, body, "application/xml; charset=utf-8")
            return
        content_type = STATIC_FILES.get(path)
        if content_type:
            candidate = ROOT / path.lstrip("/")
            if content_type.startswith("video/"):
                self._send_video(candidate, content_type)
            else:
                self._send(HTTPStatus.OK, candidate.read_bytes(), content_type, "public, max-age=86400")
            return
        self._send(HTTPStatus.NOT_FOUND, b"Not found.", "text/plain; charset=utf-8")

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_POST(self) -> None:
        self._send(HTTPStatus.METHOD_NOT_ALLOWED, b"This website does not accept submissions.", "text/plain; charset=utf-8")


def create_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), SiteHandler)


def main() -> int:
    parser = argparse.ArgumentParser(description="Serve the static Rendifly Manager website.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    server = create_server(args.host, args.port)
    print(f"Rendifly website listening on {args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
