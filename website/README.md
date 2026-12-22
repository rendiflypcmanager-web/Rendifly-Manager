# Sitio web de Rendifly Manager

Sitio estático bilingüe (español e inglés) para Rendifly Manager. El diseño es adaptable a móviles, tabletas y escritorio; presenta capturas y videos de la beta cerrada B2, incluida una única demostración del Panel Gaming (#06). Explica casos de uso y procesamiento local. Los videos se reproducen automáticamente, en silencio y en bucle, sin controles interactivos; las capturas sirven de respaldo mientras cargan o si no se pueden reproducir. Las secciones usan transiciones suaves al desplazarse y respetan la preferencia del sistema para reducir el movimiento. No usa analítica ni carga recursos externos.

Rendifly Manager está diseñado **exclusivamente para Windows 11**. B2 está en beta cerrada y B3 en desarrollo; el instalador B2 aún no está disponible públicamente. GitHub Releases ofrece actualmente la versión pública B1 (`v0.1.0-beta.1`). La sección de versiones distingue B2 de la versión pública B1. El sitio no aloja instaladores.

La web no recibe formularios ni guarda datos de visitantes. No instala cookies propias de publicidad o analítica; la preferencia de tema se conserva únicamente durante la sesión de la pestaña mediante `sessionStorage`. Los pies de página enlazan la política de cookies y muestran un aviso informativo, no un consentimiento de cookies. GitHub Pages puede procesar datos técnicos de acceso como proveedor de alojamiento. Las capturas y demostraciones de producto se sirven desde `website/assets/`; no se publica el PDF local del equipo.

La página de inicio incluye una sección sobre el creador y el propósito del proyecto. La página de términos distingue las condiciones del sitio web de los términos de uso de la aplicación.

## Desarrollo local

Desde la raíz del proyecto:

```powershell
python .\website\server.py
```

Abre `http://127.0.0.1:8000`. Rutas: `/`, `/comentarios`, `/privacidad`, `/terminos` y `/cookies`. Los documentos y lanzamientos oficiales están en [GitHub](https://github.com/rendiflypcmanager-web/Rendifly-Manager).

## Pruebas

```powershell
python -m unittest website.test_server
```
