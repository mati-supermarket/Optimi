# Sitio web Optimi (HTML estático, ES / EN / PT)

Sitio estático: se edita con cualquier editor de texto y se publica tal cual (GitHub Pages o hosting Apache). No hay compilación.

El archivo `.htaccess` configura Apache para mostrar `404.html` ante URLs inexistentes.

## Estructura
```
index.html                  Inicio (español)          → en/index.html · pt/index.html
empresa/ clientes/ contacto/ novedades/ politica-de-privacidad/     (español)
productos/                  Listado + una carpeta por producto (optimi-lab, optimi-pathway…)
en/…  pt/…                  Mismas páginas, con URLs traducidas (company, clients, contact, news, privacy-policy / empresa, clientes, contato, novidades…)
assets/site.css             Estilos globales y componentes compartidos (header, footer, botones, tarjetas, formulario)
assets/home.css             Estilos solo del Inicio
assets/pages.css            Estilos de Empresa, Contacto, Privacidad y ficha de producto
assets/*.webp|avif|jpg|png  Imágenes: nombre-ANCHOw.formato (ej. hero-ivd-digital-solutions-1100w.webp)
sitemap-0.xml, llms.txt, robots.txt     SEO / buscadores / IA
tools/generar-sitemap-y-llms.py         Regenera sitemap y llms.txt
docs/REVISION-SEO-GEO.md                Informe de la revisión y pendientes
```

## Cómo editar
- **Un texto:** cada idioma es un archivo distinto. Cambiar un párrafo = editar el mismo lugar en las 3 versiones.
- **Estilos:** las clases siguen la convención BEM: `bloque__elemento--modificador` (ej. `product-card__title`, `product-card--featured`). Para tocar un estilo, buscar el nombre de la clase en los 3 CSS; cada archivo tiene secciones `/* ===== componente ===== */`.
- **Rutas locales:** usar rutas relativas a cada `index.html` (`./assets/...` en la raíz, `../assets/...` en una carpeta y `../../assets/...` en una subcarpeta). En los CSS, referenciar recursos relativos al propio CSS. Si un `url()` inline se consume desde un CSS externo, calcular la ruta desde ese CSS (por ejemplo, `../assets/card-base.svg`). Así funcionan tanto GitHub Pages bajo `/Optimi/` como el dominio propio.
- **Encabezados:** un solo `<h1>` por página; `<h2>` por sección; `<h3>` dentro de una sección. No saltear niveles.
- **Imágenes nuevas:** agregar siempre `alt` descriptivo (o `alt=""` si es decorativa), `width` y `height`.

## Checklist al agregar o cambiar una página o producto
1. Crear la carpeta con `index.html` en los 3 idiomas.
2. En el `<head>` de cada una: `<title>` (≤60 caracteres), meta description (≤160), `canonical`, los 4 `hreflang` (es, pt-BR, en, x-default), Open Graph y el bloque JSON-LD (breadcrumb + `SoftwareApplication` si es producto).
3. Agregarla al menú/listados correspondientes.
4. Ejecutar `python3 tools/generar-sitemap-y-llms.py` desde esta carpeta (regenera `sitemap-0.xml` y `llms.txt` leyendo los `<head>`).
5. Si cambia el nombre o descripción de un producto, actualizarlo también en el JSON-LD de todas las páginas (el catálogo está en cada una).

## Pendientes conocidos
Ver `docs/REVISION-SEO-GEO.md` (formulario de contacto sin destino de envío, dominio propio en GitHub Pages, contenido de las fichas de producto).
