from __future__ import annotations

from html import unescape
import re
import tempfile
import threading
import unittest
from http.client import HTTPConnection
from pathlib import Path

from website.build_pages import build_site
from website.server import create_server


class WebsiteServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = create_server("127.0.0.1", 0)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.thread.join(timeout=2)
        cls.server.server_close()

    def request(
        self,
        method: str,
        path: str,
        body: bytes = b"",
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], bytes]:
        connection = HTTPConnection("127.0.0.1", self.server.server_port, timeout=3)
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        result = response.status, {key.lower(): value for key, value in response.getheaders()}, response.read()
        connection.close()
        return result

    def test_all_site_pages_are_bilingual_and_serve_with_privacy_headers(self) -> None:
        for path in ("/", "/comentarios", "/privacidad", "/cookies", "/terminos"):
            with self.subTest(path=path):
                status, headers, body = self.request("GET", path)
                self.assertEqual(status, 200)
                self.assertIn("connect-src 'none'", headers["content-security-policy"])
                self.assertEqual(headers["referrer-policy"], "no-referrer")
                text = body.decode("utf-8")
                self.assertIn("data-es=", text)
                self.assertIn("data-en=", text)
                self.assertNotIn("<form", text.lower())
                self.assertIn('class="footer-cookie-note"', text)
                self.assertIn('href="/cookies"', text)

    def test_site_does_not_collect_submissions_or_serve_private_files(self) -> None:
        status, _, _ = self.request("POST", "/api/submissions", b"name=visitor")
        self.assertEqual(status, 405)
        for path in (
            "/api/submissions",
            "/data/submissions.sqlite3",
            "/manage_submissions.py",
            "/assets/rendifly-photo-dashboard-01.webp",
            "/assets/rendifly-photo-dashboard-02.webp",
            "/assets/rendifly-photo-dashboard-03.webp",
            "/assets/rendifly-photo-dashboard-04.webp",
            "/assets/rendifly-photo-diagnostics.webp",
            "/assets/rendifly-photo-setup.webp",
            "/assets/rendifly-photo-gaming-01.webp",
            "/assets/rendifly-photo-setup-cutout.webp",
            "/assets/rendifly-photo-dashboard-02-cutout.webp",
            "/assets/rendifly-photo-gaming-01-cutout.webp",
            "/assets/rendifly-photo-setup-screen.webp",
            "/assets/rendifly-photo-dashboard-02-screen.webp",
            "/assets/rendifly-dashboard-white.webp",
        ):
            with self.subTest(path=path):
                self.assertEqual(self.request("GET", path)[0], 404)

    def test_download_redirects_to_the_official_releases_page(self) -> None:
        for path in ("/descargar", "/download"):
            with self.subTest(path=path):
                status, headers, _ = self.request("GET", path)
                self.assertEqual(status, 307)
                self.assertEqual(
                    headers["location"],
                    "https://github.com/rendiflypcmanager-web/Rendifly-Manager/releases",
                )

    def test_terms_limit_app_compatibility_to_windows_11(self) -> None:
        _, _, body = self.request("GET", "/terminos")
        text = body.decode("utf-8")
        self.assertIn("exclusivamente para Windows 11", text)
        self.assertIn("exclusively for Windows 11", text)
        self.assertNotIn("Windows 10", text)

    def test_feedback_links_match_the_app(self) -> None:
        _, _, body = self.request("GET", "/comentarios")
        text = body.decode("utf-8")
        for url in ("https://forms.gle/kz4a8UNmcw5N765b6", "https://forms.gle/kyuMTrc27NwPn5KN7"):
            with self.subTest(url=url):
                self.assertIn(f'href="{url}"', text)
        self.assertIn("<svg viewBox=\"0 0 24 24\"><path", text)
        self.assertIn("contact-arrow", text)
        self.assertNotIn("&#8599;", text)

    def test_cookie_policy_and_first_visit_storage_choices_are_disclosed(self) -> None:
        _, _, body = self.request("GET", "/cookies")
        text = body.decode("utf-8")
        self.assertIn("Política de cookies", text)
        self.assertIn("sessionStorage", text)
        self.assertIn("aceptar o rechazar", text)
        _, _, script = self.request("GET", "/js/site.js?v=23")
        self.assertIn("data-cookie-accept", script.decode("utf-8"))
        self.assertIn("data-cookie-reject", script.decode("utf-8"))
        self.assertIn("storageConsent === null", script.decode("utf-8"))
        _, _, theme_init = self.request("GET", "/js/theme-init.js?v=2")
        self.assertIn('sessionStorage.getItem("rendifly-site-storage-consent") === "accepted"', theme_init.decode("utf-8"))
        self.assertIn("GitHub", text)
        self.assertIn("Last updated: December 22, 2026", text)
        self.assertNotIn("aceptar todas", text.lower())

    def test_homepage_introduces_the_creator_and_project(self) -> None:
        _, _, body = self.request("GET", "/")
        text = body.decode("utf-8")
        self.assertIn('id="creador"', text)
        self.assertIn("Ariel Arce", text)
        self.assertIn("proyecto independiente", text)
        self.assertIn("independent project", text)
        self.assertIn('href="#creador"', text)

    def test_website_terms_are_distinct_from_product_terms(self) -> None:
        _, _, body = self.request("GET", "/terminos")
        text = unescape(body.decode("utf-8"))
        self.assertIn("Términos y condiciones del sitio web", text)
        self.assertIn("Website terms and conditions", text)
        self.assertIn("El sitio no solicita cuentas", text)
        self.assertIn("sitio se ofrece tal cual", text)

    def test_landing_page_communicates_value_and_has_official_links(self) -> None:
        _, _, body = self.request("GET", "/")
        text = body.decode("utf-8")
        self.assertNotIn("Windows 10", text)
        self.assertIn("Windows 11", text)
        self.assertIn("Todo el control de tu PC, desde un solo lugar.", text)
        self.assertIn("comprender, administrar y optimizar Windows 11", text)
        self.assertNotIn("personalizar", text.lower())
        self.assertNotIn("personalize", text.lower())
        self.assertIn("Administrar Windows no debería sentirse", text)
        self.assertIn("La diferencia está en cómo tomas el control.", text)
        self.assertIn("Sin promesas de FPS ni aceleración artificial.", text)
        self.assertIn('href="#para-quien"', text)
        self.assertIn('id="para-quien"', text)
        self.assertIn("Trabajo y estudio", text)
        self.assertIn("Uso diario", text)
        self.assertIn("Tú eliges qué métricas tener a la vista.", text)
        self.assertIn("Acompaña tus partidas con una vista clara del estado de tu equipo.", text)
        self.assertIn("Tu PC, más fácil de administrar.", text)
        self.assertIn("Rendifly te ayuda a entender y administrar Windows en un mismo lugar.", text)
        self.assertNotIn("Videos del producto, automáticos, silenciosos y en bucle.", text)
        self.assertNotIn("La captura queda visible mientras carga el video.", text)
        self.assertIn("B2 está en beta cerrada", text)
        self.assertIn("La última versión pública es B1.", text)
        self.assertIn("B1 es la versión disponible actualmente", text)
        self.assertNotIn("B2 es la última versión publicada", text)
        self.assertIn('class="photo-grid photo-grid-feature"', text)
        self.assertEqual(text.count('class="photo-card photo-card-feature"'), 1)
        self.assertIn('<span class="shot-index">06</span>', text)
        self.assertIn('role="note"', text)
        self.assertNotIn('<span class="shot-index">03</span>', text)
        self.assertNotIn('<span class="shot-index">05</span>', text)
        self.assertEqual(text.count("data-video-fallback"), 4)
        self.assertIn("SQLite", text)
        self.assertIn("CSV o JSON", text)
        self.assertIn('src="/assets/rendifly-autopilot.webp"', text)
        self.assertIn('src="/assets/rendifly-cleanup-capture.webp"', text)
        self.assertIn('poster="/assets/rendifly-dashboard-capture.webp"', text)
        self.assertIn('src="/assets/rendifly-desktop-walkthrough.mp4"', text)
        self.assertIn('src="/assets/rendifly-interface-tour.mp4"', text)
        self.assertEqual(text.count('src="/assets/rendifly-metrics-demo.mp4"'), 1)
        self.assertEqual(text.count("<video "), 4)
        self.assertEqual(text.count("data-video-fallback"), text.count("<video "))
        for asset in (
            "rendifly-dashboard-capture.webp",
            "rendifly-photo-gaming-01-screen.webp",
            "rendifly-monitor-demo.mp4",
            "rendifly-metrics-demo.mp4",
        ):
            with self.subTest(asset=asset):
                self.assertIn(f'src="/assets/{asset}"', text)
        self.assertIn('class="hero-video" autoplay muted loop', text)
        self.assertNotIn("<video controls", text)
        self.assertNotIn('controlslist="', text)
        self.assertEqual(text.count('loading="eager"'), 1)
        self.assertEqual(text.count("autoplay muted loop preload=\"auto\""), 4)
        self.assertNotIn('src="/assets/rendifly-photo-dashboard-01.webp"', text)
        self.assertNotIn('src="/assets/rendifly-photo-dashboard-03.webp"', text)
        self.assertNotIn('src="/assets/rendifly-photo-dashboard-04.webp"', text)
        self.assertNotIn('src="/assets/rendifly-photo-diagnostics.webp"', text)
        self.assertNotIn('href="/descargar"', text)
        self.assertNotIn("scroll-cue", text)
        self.assertNotIn("↗", text)
        self.assertNotIn("↓", text)
        self.assertIn('data-release-tab="b1"', text)
        self.assertIn('data-release-tab="b2"', text)
        releases_url = "https://github.com/rendiflypcmanager-web/Rendifly-Manager/releases"
        self.assertEqual(text.count(f'href="{releases_url}"'), 5)
        self.assertIn("https://www.instagram.com/rendi.fly/", text)
        self.assertIn("https://youtube.com/@rendifly_manager", text)
        self.assertIn("data-en=", text)
        self.assertIn('src="/images/rendifly-icon.png"', text.lower())
        self.assertEqual(text.count('class="social-symbol"'), 3)

    def test_video_fallbacks_and_scroll_reveals_respect_loading_and_motion(self) -> None:
        status, _, script = self.request("GET", "/js/site.js?v=23")
        self.assertEqual(status, 200)
        source = script.decode("utf-8")
        self.assertIn('video.addEventListener("playing"', source)
        self.assertIn('["loadstart", "waiting", "stalled", "error", "emptied"]', source)
        self.assertIn('window.matchMedia("(prefers-reduced-motion: reduce)")', source)
        self.assertIn("revealObserver.observe(element)", source)
        _, _, body = self.request("GET", "/css/site.css?v=30")
        css = body.decode("utf-8")
        self.assertIn(".reveal-on-scroll.is-visible", css)
        self.assertIn("@media (prefers-reduced-motion: reduce)", css)

    def test_privacy_pages_identify_github_pages_and_cookie_storage_policy(self) -> None:
        for path in ("/privacidad", "/cookies"):
            with self.subTest(path=path):
                _, _, body = self.request("GET", path)
                text = body.decode("utf-8")
                self.assertIn("GitHub Pages", text)
                self.assertNotIn("pesta?a", text)
                if path == "/cookies":
                    self.assertIn("sessionstorage", text.lower())

    def test_github_pages_build_only_publishes_allowlisted_site_files(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            output = Path(temp_dir) / "pages"
            build_site(output, "/Rendifly-Manager")
            for path in (
                "index.html",
                "comentarios/index.html",
                "privacidad/index.html",
                "terminos/index.html",
                "cookies/index.html",
                "css/site.css",
                "js/site.js",
                "js/theme-init.js",
                "images/rendifly-icon.png",
                "assets/rendifly-dashboard-capture.webp",
                "assets/rendifly-photo-gaming-01-screen.webp",
                "assets/rendifly-metrics-demo.mp4",
                ".nojekyll",
            ):
                with self.subTest(path=path):
                    self.assertTrue((output / path).is_file())

            index = (output / "index.html").read_text(encoding="utf-8")
            self.assertIn('href="/Rendifly-Manager/privacidad/"', index)
            self.assertIn('src="/Rendifly-Manager/js/site.js?v=23"', index)
            self.assertFalse((output / "data" / "submissions.sqlite3").exists())
            self.assertFalse((output / "manage_submissions.py").exists())
            self.assertFalse((output / ".capture-data").exists())
            self.assertFalse((output / ".taste-skill").exists())

    def test_media_corners_are_rounded_without_video_frames(self) -> None:
        _, _, body = self.request("GET", "/css/site.css?v=29")
        css = body.decode("utf-8")
        for pattern in (
            r"\.hero-visual video\s*\{[^}]*border-radius:\s*24px",
            r"\.product-image-stage img\s*\{[^}]*border-radius:\s*24px",
            r"\.photo-stage img\s*\{[^}]*border-radius:\s*22px",
            r"\.demo-video-stage\s*\{[^}]*overflow:\s*hidden;[^}]*border:\s*0;[^}]*border-radius:\s*22px",
            r"\.photo-video-stage video\s*\{[^}]*border-radius:\s*inherit",
            r"\.demo-video-stage video\s*\{[^}]*border-radius:\s*inherit",
            r"\.reveal-on-scroll\.is-visible\s*\{[^}]*opacity:\s*1",
        ):
            with self.subTest(pattern=pattern):
                self.assertRegex(css, re.compile(pattern))

    def test_product_screenshots_are_served_as_webp(self) -> None:
        for path in (
            "/assets/rendifly-home.webp",
            "/assets/rendifly-autopilot.webp",
            "/assets/rendifly-gaming.webp",
            "/assets/rendifly-performance.webp",
            "/assets/rendifly-cleanup-capture.webp",
            "/assets/rendifly-dashboard-capture.webp",
            "/assets/rendifly-photo-gaming-01-screen.webp",
        ):
            with self.subTest(path=path):
                status, headers, body = self.request("GET", path)
                self.assertEqual(status, 200)
                self.assertEqual(headers["content-type"], "image/webp")
                self.assertTrue(body.startswith(b"RIFF"))
                self.assertEqual(body[8:12], b"WEBP")

    def test_video_assets_support_single_byte_ranges(self) -> None:
        for name in (
            "rendifly-desktop-walkthrough.mp4",
            "rendifly-interface-tour.mp4",
            "rendifly-monitor-demo.mp4",
            "rendifly-metrics-demo.mp4",
        ):
            path = f"/assets/{name}"
            with self.subTest(path=path):
                status, headers, body = self.request("GET", path, headers={"Range": "bytes=0-31"})
                self.assertEqual(status, 206)
                self.assertEqual(headers["content-type"], "video/mp4")
                self.assertEqual(headers["accept-ranges"], "bytes")
                self.assertRegex(headers["content-range"], r"bytes 0-31/\d+")
                self.assertEqual(len(body), 32)
                if name == "rendifly-desktop-walkthrough.mp4":
                    self.assertTrue(body.startswith(bytes.fromhex("00000020 66747970".replace(" ", ""))))

    def test_video_assets_reject_invalid_byte_ranges(self) -> None:
        status, headers, body = self.request(
            "GET",
            "/assets/rendifly-interface-tour.mp4",
            headers={"Range": "bytes=999999999-"},
        )
        self.assertEqual(status, 416)
        self.assertEqual(body, b"")
        self.assertRegex(headers["content-range"], r"bytes \*/\d+")

    def test_site_theme_uses_the_app_default_palettes(self) -> None:
        status, _, body = self.request("GET", "/css/site.css")
        self.assertEqual(status, 200)
        css = body.decode("utf-8").lower()
        for token in ("--page: #f1f0ea", "--accent: #5a5858", "--page: #101210", "--accent: #a8aaa1"):
            with self.subTest(token=token):
                self.assertIn(token, css)
        self.assertNotIn("#b6ef67", css)
        self.assertNotIn("#c1f47b", css)

    def test_mobile_navigation_wraps_to_prevent_page_overflow(self) -> None:
        _, _, body = self.request("GET", "/css/site.css")
        css = body.decode("utf-8")
        self.assertRegex(css, re.compile(r"@media \(max-width: 680px\)[\s\S]*?\.main-nav\s*\{[^}]*flex-wrap:\s*wrap"))


if __name__ == "__main__":
    unittest.main()
