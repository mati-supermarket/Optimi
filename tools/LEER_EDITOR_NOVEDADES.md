# Editor de novedades

El editor permite agregar o editar noticias en `novedades/index.html`, copiar la imagen seleccionada a `assets/` y actualizar su bloque JSON-LD.

## Ejecutar desde Python

Desde la raíz del sitio:

```bat
python tools\news_editor.py
```

## Crear el ejecutable para Windows

Ejecutar `tools\construir-editor-novedades.bat`. El instalador portátil se genera en:

```text
tools\dist\EditorNovedadesOptimi.exe
```

Al abrirlo, la carpeta raíz se propone automáticamente. Puede cambiarse con `Elegir carpeta...`.

El botón `Instrucciones`, ubicado arriba de la ventana, abre una ayuda numerada con el flujo completo de uso.

Los textos se cargan por idioma en tres apartados: Español, Inglés y Portugués. Al guardar se actualizan las tres páginas de novedades y los carruseles de las páginas de inicio; cada carrusel muestra las tres novedades más recientes.

Para eliminar una noticia, elegir `Borrar`, seleccionar la noticia y confirmar el borrado. La acción elimina su tarjeta, su artículo detallado y su entrada `NewsArticle`.
También elimina de `assets/` las imágenes relacionadas encontradas en la tarjeta y el artículo.

Al seleccionar una imagen para agregar o editar una noticia, el archivo se convierte y guarda en formato WebP. Para ejecutar el código Python se requiere Pillow.

Al guardar una novedad nueva o editada, las tarjetas y los artículos detallados se ordenan por fecha de mayor a menor, para mostrar primero las novedades más recientes.

Para publicar, revisar el archivo `novedades/index.html` y subirlo junto con la imagen nueva de `assets/`.
