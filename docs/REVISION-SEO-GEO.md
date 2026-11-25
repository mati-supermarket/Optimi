# Revisión SEO / GEO – landing Optimi (24/11/2026)

## Aplicado en este paquete
- Footer: los 3 títulos (Servicio Post Venta / Oficinas / Contacto) pasaron de `<h2>` a `<p class="site-footer__title">`. Antes se repetían en las 45 páginas y ensuciaban el esquema de encabezados. Diseño idéntico.
- Novedades (ES/EN/PT): los títulos de las tarjetas pasaron de `<h2>` a `<p>`; estaban duplicados con los `<h2>` de cada nota.
- Home (ES/EN/PT): el `<h1>` visible no cambia, pero se agregó texto `sr-only` con la descripción ("Optimi: software LIS para laboratorios…").
- Páginas de producto: título más corto (<60 car.) con "LIS" y la categoría; meta description ≤160 car.; nueva sección `<h2>` "Otros productos de Optimi" con enlaces a los otros 7 productos (enlazado interno + estructura h1→h2). Reutiliza las clases `product__section` que ya existían en el CSS.
- Descripciones de home, empresa, productos y privacidad recortadas a ≤160 caracteres. (En JSON-LD se mantienen los textos largos.)
- JSON-LD: el catálogo describía cada producto como `Service` y la página del producto como `SoftwareApplication` (dos entidades distintas). Ahora el catálogo usa `SoftwareApplication` con el mismo `@id` (`…/#product`). Se quitó `inLanguage` de `Organization` (propiedad inválida). Breadcrumb "HOME" → "Inicio / Home / Início". `NewsArticle` ahora incluye `image`.
- sitemap-0.xml: hreflang completo (es, pt-BR, en, x-default) en las 45 URLs. Antes 42 de 45 tenían 0 o 2 alternativas.
- llms.txt: ahora trilingüe, con datos de la empresa y los 8 productos con enlace a cada idioma.
- robots.txt: se agregaron anthropic-ai, cohere-ai, DuckAssistBot, MistralAI-User y YouBot.

## Pendiente (requiere decisión o datos del cliente)
1. **Formulario de contacto**: `<form method="post">` sin `action` ni script. En GitHub Pages no envía nada. Falta un servicio (Formspree, Web3Forms, etc.) o un backend. Es lo más urgente.
2. **Dominio en GitHub Pages**: todas las rutas son absolutas (`/assets/...`) y los canonicals apuntan a www.optimi.com.ar. Si se publica en `usuario.github.io/Optimi/` se rompe el CSS. Hay que configurar el dominio propio (archivo `CNAME` + DNS). Falta también `404.html`.
3. **Contenido de las páginas de producto**: tienen 3 párrafos y ningún `<h2>` de contenido. Es el mayor límite para posicionar "LIS", "software para laboratorio clínico", "sistema para banco de sangre", etc. Propuesta de estructura por producto: Qué es · Funcionalidades principales · Integraciones · Para quién es · Contacto/demo. Necesitamos textos reales del cliente.
4. **Cifras del home** ("Optimi lab +500", "pathway +30", "Interfaces +1500"): no dicen qué se cuenta (¿laboratorios? ¿instalaciones?). Una IA no puede citarlas sin ese dato.
5. **FAQ**: el cliente la resolverá con un portal en Monday. No se agregó `FAQPage` al sitio porque Google/IA lo ignoran si las preguntas no están visibles en la página. Recomendación: enlazar el portal desde el sitio (y desde llms.txt) y, si algún día se publican preguntas visibles, agregar el JSON-LD.
6. **Datos de entidad faltantes**: `sameAs` (LinkedIn, Instagram, etc.), `foundingDate`, logo cuadrado. Ayudan a que ChatGPT/Gemini reconozcan a Optimi como entidad.
7. **Fechas de novedades**: `datePublished` solo tiene año-mes ("2025-09"). Google prefiere fecha completa.
8. **Nombre de marca**: "Optimi lab" y "Optimi pathway" van en minúscula, pero "Hub", "Blood", "AUOL", "Web", "Link" con mayúscula en títulos/JSON-LD. Elegir una forma y usarla siempre.
9. **Títulos de sección** del home/productos ("Conocer los Productos & Servicios", "Conocer las últimas novedades") son poco descriptivos para buscadores; mejor "Productos y servicios", "Novedades".
10. **Mercado EEUU**: la versión EN usa `hreflang="en"`. Está bien; si más adelante hay contenido distinto para EEUU, separar `en-US`.
11. **Core Web Vitals**: imágenes ya en AVIF/WebP con `srcset`, ancho/alto definidos, hero con `fetchpriority="high"`, CSS separado. El HTML no está minificado a propósito para que sea editable; GitHub Pages comprime con gzip. No se puede medir TTFB desde acá: medir con PageSpeed Insights ya publicado.
12. El proyecto Astro original no vino en el zip: estos cambios están hechos sobre el HTML compilado. Si se vuelve a compilar desde Astro, hay que trasladarlos a los componentes (Footer, NewsCard, ProductPage, layouts de JSON-LD y la generación de sitemap/llms.txt).

## Lo que ya estaba bien
Un solo `<h1>` por página, `lang` correcto, canonical y hreflang en las 45 páginas, `alt` descriptivos (decorativos con `alt=""`), landmarks (`header/nav/main/footer`, `skip-link`), 0 enlaces rotos, clases en BEM consistentes (`site-header__`, `product-card__`, `news-card__`…), robots.txt abierto a bots de IA, JSON-LD válido en todas las páginas.

## Limpieza para edición humana (segunda pasada)
- Se eliminaron los sufijos `astro-xxxxxxxx` de las 45 páginas y del CSS (308 reglas). Ahora una regla es `.product-card__title { … }`, no `.product-card__title.astro-pbwisfrv { … }`.
- El reset de listas pasó de `ul[class]` a `:where(ul, ol)` (especificidad 0). Sin ese cambio, el reset le ganaba a las clases de componentes al quitar los sufijos.
- Los assets con hash se renombraron: `hero-ivd-digital-solutions.CyBQKq2m_Z2tJFpO.webp` → `hero-ivd-digital-solutions-1100w.webp` (el número es el ancho en px). `cards.css` pasó a llamarse `site.css`.
- Cada CSS empieza con un comentario que dice qué contiene y está dividido en secciones `/* ===== componente ===== */`.
- Verificación: capturas de las 45 páginas en escritorio (1280 px) y móvil (390 px) antes y después; 0 diferencias visuales.
- `README.md` explica estructura, convención de clases y checklist para agregar páginas/productos. `tools/generar-sitemap-y-llms.py` regenera sitemap y llms.txt desde los `<head>`.
