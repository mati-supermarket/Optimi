import html
import json
import re
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

try:
    from PIL import Image
except ImportError:
    Image = None


SCRIPT_DIR = Path(__file__).resolve().parent
if getattr(sys, "frozen", False):
    EXECUTABLE_DIR = Path(sys.executable).resolve().parent
    if EXECUTABLE_DIR.name.lower() == "dist" and EXECUTABLE_DIR.parent.name.lower() == "tools":
        DEFAULT_ROOT = EXECUTABLE_DIR.parent.parent
    elif EXECUTABLE_DIR.name.lower() == "tools":
        DEFAULT_ROOT = EXECUTABLE_DIR.parent
    else:
        DEFAULT_ROOT = EXECUTABLE_DIR
else:
    DEFAULT_ROOT = SCRIPT_DIR.parent if SCRIPT_DIR.name.lower() == "tools" else SCRIPT_DIR


def clean_text(value):
    value = re.sub(r"<[^>]+>", " ", value)
    value = html.unescape(value)
    return re.sub(r"\s+", " ", value).replace("–", "-").strip()


def slugify(value):
    replacements = str.maketrans(
        {"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ñ": "n", "ü": "u"}
    )
    value = value.lower().translate(replacements)
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    return value or "novedad"


def find_blocks(html_text):
    cards = re.findall(
        r"<li>\s*(<article\s+class=\"news-card\">.*?</article>)\s*</li>",
        html_text,
        flags=re.DOTALL,
    )
    details = re.findall(
        r'<article\s+[^>]*\bid=\"([^\"]+)\"[^>]*class=\"news-detail\".*?</article>',
        html_text,
        flags=re.DOTALL,
    )
    ids = []
    for article_id in details:
        ids.append(article_id)
    return cards, ids


def card_title(card_html):
    match = re.search(r'<p class="news-card__title">\s*(.*?)\s*</p>', card_html, re.DOTALL)
    return clean_text(match.group(1)) if match else ""


def detail_blocks(html_text):
    return list(re.finditer(
        r'<article\s+(?=[^>]*\bid="([^"]+)")[^>]*class="news-detail"[^>]*>.*?</article>',
        html_text,
        flags=re.DOTALL,
    ))


def detail_title(block_html):
    match = re.search(r'<h2[^>]*class="news-detail__title"[^>]*>\s*(.*?)\s*</h2>', block_html, re.DOTALL)
    return clean_text(match.group(1)) if match else ""


def detail_text(block_html):
    match = re.search(r'<div class="news-detail__text">\s*(.*?)\s*</div>', block_html, re.DOTALL)
    if not match:
        return ""
    paragraphs = re.findall(r"<p[^>]*>\s*(.*?)\s*</p>", match.group(1), re.DOTALL)
    return "\n\n".join(clean_text(p) for p in paragraphs)


class NewsEditor(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Editor de novedades - Optimi")
        self.geometry("760x760")
        self.root = tk.StringVar(value=str(DEFAULT_ROOT))
        self.mode = tk.StringVar(value="Agregar")
        self.selected_id = tk.StringVar()
        self.image_path = tk.StringVar()
        self.build_ui()
        self.refresh_existing()

    def build_ui(self):
        pad = {"padx": 8, "pady": 4}
        top = ttk.Frame(self)
        top.pack(fill="x", **pad)
        ttk.Button(top, text="Instrucciones", command=self.show_instructions).pack(side="left")

        root_frame = ttk.LabelFrame(self, text="Raíz del sitio")
        root_frame.pack(fill="x", **pad)
        ttk.Entry(root_frame, textvariable=self.root).pack(side="left", fill="x", expand=True, padx=8, pady=8)
        ttk.Button(root_frame, text="Elegir carpeta...", command=self.choose_root).pack(side="right", padx=8)

        actions = ttk.Frame(self)
        actions.pack(fill="x", **pad)
        ttk.Label(actions, text="Acción:").pack(side="left")
        ttk.Radiobutton(actions, text="Agregar", variable=self.mode, value="Agregar", command=self.on_mode).pack(side="left")
        ttk.Radiobutton(actions, text="Editar", variable=self.mode, value="Editar", command=self.on_mode).pack(side="left")
        ttk.Radiobutton(actions, text="Borrar", variable=self.mode, value="Borrar", command=self.on_mode).pack(side="left")
        self.existing = ttk.Combobox(actions, textvariable=self.selected_id, state="readonly")
        self.existing.pack(side="left", fill="x", expand=True, padx=8)
        self.existing.bind("<<ComboboxSelected>>", lambda _e: self.load_selected())
        if self.mode.get() == "Agregar":
            self.existing.configure(state="disabled")

        form = ttk.Frame(self)
        form.pack(fill="both", expand=True, **pad)
        self.date_entry = ttk.Entry(form)
        ttk.Label(form, text="Fecha (YYYY-MM)").grid(row=0, column=0, sticky="w")
        self.date_entry.grid(row=0, column=1, sticky="ew", pady=4)

        image_row = ttk.Frame(form)
        image_row.grid(row=1, column=0, columnspan=2, sticky="ew", pady=8)
        ttk.Entry(image_row, textvariable=self.image_path).pack(side="left", fill="x", expand=True)
        ttk.Button(image_row, text="Elegir imagen...", command=self.choose_image).pack(side="right")

        notebook = ttk.Notebook(form)
        notebook.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=4)
        self.language_fields = {}
        for code, label in (("es", "Español"), ("en", "Inglés"), ("pt", "Portugués")):
            tab = ttk.Frame(notebook, padding=8)
            notebook.add(tab, text=label)
            ttk.Label(tab, text="Título").grid(row=0, column=0, sticky="w")
            title = ttk.Entry(tab)
            title.grid(row=0, column=1, sticky="ew", pady=3)
            ttk.Label(tab, text="Fecha visible").grid(row=1, column=0, sticky="w")
            date_label = ttk.Entry(tab)
            date_label.grid(row=1, column=1, sticky="ew", pady=3)
            ttk.Label(tab, text="Ubicación").grid(row=2, column=0, sticky="w")
            location = ttk.Entry(tab)
            location.grid(row=2, column=1, sticky="ew", pady=3)
            ttk.Label(tab, text="Texto alternativo de la imagen").grid(row=3, column=0, sticky="w")
            alt = ttk.Entry(tab)
            alt.grid(row=3, column=1, sticky="ew", pady=3)
            ttk.Label(tab, text="Artículo (párrafos separados por una línea en blanco)").grid(row=4, column=0, columnspan=2, sticky="w")
            article = tk.Text(tab, height=12, wrap="word")
            article.grid(row=5, column=0, columnspan=2, sticky="nsew", pady=3)
            tab.columnconfigure(1, weight=1)
            tab.rowconfigure(5, weight=1)
            self.language_fields[code] = {
                "title": title,
                "date": date_label,
                "location": location,
                "alt": alt,
                "article": article,
            }

        # Spanish field aliases kept for existing save/edit logic.
        self.title_entry = self.language_fields["es"]["title"]
        self.date_label_entry = self.language_fields["es"]["date"]
        self.location_entry = self.language_fields["es"]["location"]
        self.article_text = self.language_fields["es"]["article"]
        form.columnconfigure(1, weight=1)
        form.rowconfigure(2, weight=1)

        self.save_button = ttk.Button(self, text="Guardar en la página", command=self.save)
        self.save_button.pack(pady=10)

    def show_instructions(self):
        window = tk.Toplevel(self)
        window.title("Instrucciones")
        window.geometry("620x500")
        window.transient(self)

        frame = ttk.Frame(window, padding=16)
        frame.pack(fill="both", expand=True)
        instructions = (
            "1. Seleccionar la carpeta de la web Optimi.\n"
            "   Pulse «Elegir carpeta...» y seleccione la raíz del sitio web, que debe contener "
            "las carpetas novedades/ y assets/.\n\n"
            "2. Elegir qué hacer en la lista de opciones.\n"
            "   Seleccione Agregar, Editar o Borrar.\n"
            "   La lista de novedades estará bloqueada en Agregar; en Editar y Borrar puede "
            "seleccionar una noticia existente.\n\n"
            "3. Completar los datos.\n"
            "   Para Agregar o Editar complete la fecha AAAA-MM y, en cada apartado Español, "
            "Inglés y Portugués, el título, fecha visible, ubicación, texto alternativo y "
            "artículo. Pulse «Elegir imagen...» si desea asociar una imagen. La imagen "
            "seleccionada se convierte a WebP al guardar.\n\n"
            "4. Guardar los cambios.\n"
            "   Para Agregar o Editar pulse «Guardar en la página».\n"
            "   El programa actualizará las tres páginas de novedades, sus tarjetas y artículos, "
            "el bloque JSON-LD y los carruseles de inicio.\n\n"
            "5. Borrar una noticia.\n"
            "   Seleccione Borrar y elija la noticia de la lista. Si solo desea borrar, pulse "
            "«Borrar noticia seleccionada» (Guardar) y confirme. Se eliminarán su tarjeta, "
            "artículo, dato NewsArticle e imágenes relacionadas encontradas en assets/.\n\n"
            "6. Revisar y publicar.\n"
            "   Compruebe novedades/index.html y los archivos nuevos o eliminados en assets/ "
            "antes de subir los cambios al sitio."
        )
        text = tk.Text(frame, wrap="word", padx=8, pady=8)
        text.pack(fill="both", expand=True)
        text.insert("1.0", instructions)
        text.configure(state="disabled")
        ttk.Button(frame, text="Cerrar", command=window.destroy).pack(pady=(12, 0))

    def choose_root(self):
        folder = filedialog.askdirectory(initialdir=self.root.get())
        if folder:
            self.root.set(folder)
            self.refresh_existing()

    def choose_image(self):
        path = filedialog.askopenfilename(
            initialdir=str(Path(self.root.get()) / "assets"),
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.webp *.avif"), ("Todos", "*.*")],
        )
        if path:
            self.image_path.set(path)

    def page_path(self):
        return Path(self.root.get()) / "novedades" / "index.html"

    def refresh_existing(self):
        path = self.page_path()
        if not path.exists():
            self.existing["values"] = []
            return
        text = path.read_text(encoding="utf-8")
        values = []
        for match in detail_blocks(text):
            article_id = match.group(1)
            values.append(f"{article_id} — {detail_title(match.group(0))}")
        self.existing["values"] = values
        if values and self.mode.get() == "Editar":
            self.existing.current(0)
            self.load_selected()

    def on_mode(self):
        self.existing.configure(state="disabled" if self.mode.get() == "Agregar" else "readonly")
        if self.mode.get() in ("Editar", "Borrar"):
            self.load_selected()
        self.save_button.configure(
            text="Borrar noticia seleccionada" if self.mode.get() == "Borrar" else "Guardar en la página"
        )

    def load_selected(self):
        if not self.existing.get():
            return
        article_id = self.existing.get().split(" — ", 1)[0]
        paths = {
            "es": Path(self.root.get()) / "novedades" / "index.html",
            "en": Path(self.root.get()) / "en" / "news" / "index.html",
            "pt": Path(self.root.get()) / "pt" / "novidades" / "index.html",
        }
        for code, path in paths.items():
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            for match in detail_blocks(text):
                if match.group(1) != article_id:
                    continue
                block = match.group(0)
                fields = self.language_fields[code]
                fields["title"].delete(0, tk.END)
                fields["title"].insert(0, detail_title(block))
                date_match = re.search(r'<time datetime="([^"]+)">([^<]+)</time>', block)
                if date_match:
                    if code == "es":
                        self.date_entry.delete(0, tk.END)
                        self.date_entry.insert(0, date_match.group(1))
                    fields["date"].delete(0, tk.END)
                    fields["date"].insert(0, date_match.group(2))
                location_match = re.search(r'<p class="news-detail__meta">.*?<span>(.*?)</span>', block, re.DOTALL)
                fields["location"].delete(0, tk.END)
                if location_match:
                    fields["location"].insert(0, clean_text(location_match.group(1)))
                alt_match = re.search(r'<img[^>]+alt="([^"]*)"', block, re.DOTALL)
                fields["alt"].delete(0, tk.END)
                if alt_match:
                    fields["alt"].insert(0, html.unescape(alt_match.group(1)))
                fields["article"].delete("1.0", tk.END)
                fields["article"].insert("1.0", detail_text(block))
                break

    def save(self):
        if self.mode.get() == "Borrar":
            self.delete_selected()
            return
        root = Path(self.root.get())
        page = root / "novedades" / "index.html"
        if not page.exists():
            messagebox.showerror("Error", f"No se encontró:\n{page}")
            return
        date_value = self.date_entry.get().strip()
        languages = {}
        for code, fields in self.language_fields.items():
            languages[code] = {
                "title": fields["title"].get().strip(),
                "date": fields["date"].get().strip(),
                "location": fields["location"].get().strip(),
                "alt": fields["alt"].get().strip(),
                "article": fields["article"].get("1.0", tk.END).strip(),
            }
        for code, data in languages.items():
            if not all(data[key] for key in ("title", "date", "location", "article")):
                messagebox.showerror("Error", f"Completá todos los datos de {code.upper()}, incluyendo el artículo.")
                return
        if not re.fullmatch(r"\d{4}-\d{2}", date_value):
            messagebox.showerror("Error", "La fecha debe tener formato YYYY-MM.")
            return

        try:
            title = languages["es"]["title"]
            date_label = languages["es"]["date"]
            location = languages["es"]["location"]
            article = languages["es"]["article"]
            text = page.read_text(encoding="utf-8")
            image_file = None
            if self.image_path.get():
                source = Path(self.image_path.get())
                if not source.exists():
                    raise ValueError("La imagen seleccionada no existe.")
                assets = root / "assets"
                assets.mkdir(parents=True, exist_ok=True)
                if Image is None:
                    raise ValueError("Falta la biblioteca Pillow para convertir imágenes a WebP.")
                image_file = assets / f"{slugify(title)}-{date_value}.webp"
                with Image.open(source) as selected_image:
                    selected_image.convert("RGB").save(image_file, "WEBP", quality=88)

            if self.mode.get() == "Agregar":
                article_id = slugify(title)
                suffix = 2
                while re.search(rf'\bid="{re.escape(article_id)}"', text):
                    article_id = f"{slugify(title)}-{suffix}"
                    suffix += 1
                text = self.add_news(text, root, article_id, title, date_value, date_label, location, article, image_file)
            else:
                if not self.existing.get():
                    raise ValueError("Seleccioná una noticia para editar.")
                article_id = self.existing.get().split(" — ", 1)[0]
                text = self.edit_news(text, root, article_id, title, date_value, date_label, location, article, image_file)

            text = self.sort_news(text)
            text = update_json_ld(text, article_id, title, date_value, date_label, location, article, image_file)
            page.write_text(text, encoding="utf-8")

            language_pages = {
                "en": root / "en" / "news" / "index.html",
                "pt": root / "pt" / "novidades" / "index.html",
            }
            for code, path in language_pages.items():
                if path.exists():
                    lang_text = path.read_text(encoding="utf-8")
                    lang_text = self.update_language_news(
                        lang_text,
                        article_id,
                        languages[code],
                        date_value,
                        image_file,
                        "../../assets/",
                        self.mode.get(),
                    )
                    lang_text = self.sort_language_cards(lang_text)
                    lang_text = self.sort_language_details(lang_text)
                    path.write_text(lang_text, encoding="utf-8")

            self.update_home_carousels(root)
            self.refresh_existing()
            messagebox.showinfo("Listo", "La noticia fue guardada en las páginas de novedades y en los carruseles de inicio.")
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def delete_selected(self):
        if not self.existing.get():
            messagebox.showerror("Error", "Seleccioná una noticia para borrar.")
            return
        article_id = self.existing.get().split(" — ", 1)[0]
        title = self.existing.get().split(" — ", 1)[1] if " — " in self.existing.get() else article_id
        if not messagebox.askyesno(
            "Confirmar borrado",
            f"¿Borrar definitivamente la noticia?\n\n{title}\n\n"
            "Se eliminarán su tarjeta, artículo y dato NewsArticle.",
        ):
            return

        page = Path(self.root.get()) / "novedades" / "index.html"
        if not page.exists():
            messagebox.showerror("Error", f"No se encontró:\n{page}")
            return

        try:
            spanish_text = page.read_text(encoding="utf-8")
            assets_to_remove = self.related_assets(spanish_text, article_id)

            language_pages = (
                page,
                Path(self.root.get()) / "en" / "news" / "index.html",
                Path(self.root.get()) / "pt" / "novidades" / "index.html",
            )
            for language_page in language_pages:
                if not language_page.exists():
                    continue
                text = language_page.read_text(encoding="utf-8")
                text = self.remove_card(text, article_id)
                text = self.remove_detail(text, article_id)
                text = self.normalize_detail_navigation(text)
                text = remove_newsarticle_json_ld(text, article_id)
                language_page.write_text(text, encoding="utf-8")

            root = Path(self.root.get())
            self.update_home_carousels(root)
            self.remove_related_asset_files(root / "assets", assets_to_remove, root)
            self.refresh_existing()
            messagebox.showinfo(
                "Listo",
                f"La noticia {article_id} fue borrada de las páginas de novedades y de los carruseles de inicio.",
            )
        except Exception as exc:
            messagebox.showerror("Error", str(exc))

    def related_assets(self, text, article_id):
        blocks = []
        slider = re.search(r'<ul class="news-slider"[^>]*>(.*?)</ul>', text, re.DOTALL)
        if slider:
            for card in re.finditer(r"<li>\s*<article\s+class=\"news-card\">.*?</article>\s*</li>", slider.group(1), re.DOTALL):
                if f'href="#{article_id}"' in card.group(0):
                    blocks.append(card.group(0))
                    break
        for match in detail_blocks(text):
            if match.group(1) == article_id:
                blocks.append(match.group(0))
                break

        names = set()
        for block in blocks:
            names.update(re.findall(r"(?:\.\./)+assets/([A-Za-z0-9_.-]+)", block))
        script = re.search(r'<script\s+type="application/ld\+json">\s*(.*?)\s*</script>', text, re.DOTALL)
        if script:
            try:
                data = json.loads(script.group(1))
                for node in data.get("@graph", []):
                    if str(node.get("@id", "")).endswith("#" + article_id) or str(node.get("url", "")).endswith("#" + article_id):
                        image = str(node.get("image", ""))
                        match = re.search(r"/assets/([^/?#]+)", image)
                        if match:
                            names.add(match.group(1))
            except json.JSONDecodeError:
                pass
        return names

    def remove_related_asset_files(self, assets_dir, names, root):
        if not assets_dir.exists():
            return

        def asset_base(name):
            stem = Path(name).stem
            return re.sub(r"-\d+w$", "", stem)

        bases = set()
        for name in names:
            bases.add(asset_base(name))

        referenced_bases = set()
        for html_file in root.rglob("*.html"):
            try:
                html_text = html_file.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            referenced_names = re.findall(r"(?:\.\./)+assets/([A-Za-z0-9_.-]+)", html_text)
            referenced_bases.update(asset_base(name) for name in referenced_names)

        protected_bases = bases & referenced_bases
        removable_bases = bases - protected_bases

        for base in removable_bases:
            for file in list(assets_dir.iterdir()):
                if not file.is_file():
                    continue
                stem = asset_base(file.name)
                if stem == base:
                    file.unlink()

    def remove_card(self, text, article_id):
        slider = re.search(r'<ul class="news-slider"[^>]*>(.*?)</ul>', text, re.DOTALL)
        if not slider:
            return text
        pattern = r"<li>\s*<article\s+class=\"news-card\">.*?</article>\s*</li>"
        for card in re.finditer(pattern, slider.group(1), re.DOTALL):
            if f'href="#{article_id}"' not in card.group(0):
                continue
            absolute_start = slider.start(1) + card.start()
            absolute_end = slider.start(1) + card.end()
            return text[:absolute_start] + text[absolute_end:]
        return text

    def remove_detail(self, text, article_id):
        for match in detail_blocks(text):
            if match.group(1) == article_id:
                return text[:match.start()] + text[match.end():]
        return text

    def normalize_detail_navigation(self, text):
        matches = detail_blocks(text)
        ids = [match.group(1) for match in matches]
        if len(ids) < 2:
            return text

        replacements = []
        for match in matches:
            index = ids.index(match.group(1))
            previous_id = ids[index - 1]
            next_id = ids[(index + 1) % len(ids)]
            block = match.group(0)
            block = re.sub(
                r'(class="news-detail__arrow news-detail__arrow--previous"[^>]*href=")[^"]+(")',
                rf'\g<1>#{previous_id}\g<2>',
                block,
            )
            block = re.sub(
                r'(class="news-detail__arrow news-detail__arrow--next"[^>]*href=")[^"]+(")',
                rf'\g<1>#{next_id}\g<2>',
                block,
            )
            replacements.append((match.start(), match.end(), block))

        for start, end, block in reversed(replacements):
            text = text[:start] + block + text[end:]
        return text

    def replace_picture(self, block, image_file, root, title, alt):
        if not image_file:
            return block
        relative = "../assets/" + image_file.name
        picture = re.search(r"<picture>.*?</picture>", block, re.DOTALL)
        if not picture:
            return block
        replacement = (
            "<picture>\n"
            f'  <img src="{relative}" alt="{html.escape(alt, quote=True)}" '
            'loading="lazy" decoding="async" />\n'
            "</picture>"
        )
        return block[:picture.start()] + replacement + block[picture.end():]

    def update_language_news(self, text, article_id, data, date_value, image_file, asset_prefix, mode):
        card_matches = list(re.finditer(r"<li>\s*<article\s+class=\"news-card\">.*?</article>\s*</li>", text, re.DOTALL))
        detail_matches = detail_blocks(text)
        if not card_matches or not detail_matches:
            raise ValueError("No se encontraron plantillas de noticias en la página traducida.")

        if mode == "Editar":
            for card in card_matches:
                if f'href="#{article_id}"' not in card.group(0):
                    continue
                formatted = self.format_language_card(card.group(0), article_id, data, date_value, image_file, asset_prefix)
                text = text[:card.start()] + formatted + text[card.end():]
                break
            for match in detail_blocks(text):
                if match.group(1) != article_id:
                    continue
                formatted = self.format_language_detail(match.group(0), article_id, data, date_value, image_file, asset_prefix)
                text = text[:match.start()] + formatted + text[match.end():]
                break
            return text

        card_template = card_matches[0].group(0)
        detail_template = detail_matches[0].group(0)
        new_card = self.format_language_card(card_template, article_id, data, date_value, image_file, asset_prefix)
        new_detail = self.format_language_detail(detail_template, article_id, data, date_value, image_file, asset_prefix)

        slider = re.search(r'(<ul class="news-slider"[^>]*>)(.*?)(</ul>)', text, re.DOTALL)
        if slider:
            text = text[:slider.start(2)] + "\n" + new_card + slider.group(2) + text[slider.end(2):]
        marker = '<div class="news-page__details">'
        marker_pos = text.find(marker)
        if marker_pos >= 0:
            insert_pos = marker_pos + len(marker)
            text = text[:insert_pos] + "\n" + new_detail + text[insert_pos:]
        return text

    def format_language_card(self, template, article_id, data, date_value, image_file, asset_prefix):
        block = re.sub(r'href="#[^"]+"', f'href="#{article_id}"', template, count=1)
        block = re.sub(r'<p class="news-card__title">.*?</p>', f'<p class="news-card__title">{html.escape(data["title"])}</p>', block, count=1, flags=re.DOTALL)
        block = re.sub(r'<time datetime="[^"]+">[^<]*</time>', f'<time datetime="{date_value}">{html.escape(data["date"])}</time>', block, count=1)
        sr = re.search(r'<span class="sr-only">: .*?</span>', block)
        if sr:
            block = block[:sr.start()] + f'<span class="sr-only">: {html.escape(data["title"])}</span>' + block[sr.end():]
        if image_file:
            picture = re.search(r"<picture>.*?</picture>", block, re.DOTALL)
            if picture:
                alt = data["alt"] or data["title"]
                replacement = (
                    "<picture>\n"
                    f'  <img src="{asset_prefix}{image_file.name}" alt="{html.escape(alt, quote=True)}" '
                    'loading="lazy" decoding="async" />\n'
                    "</picture>"
                )
                block = block[:picture.start()] + replacement + block[picture.end():]
        return block

    def format_language_detail(self, template, article_id, data, date_value, image_file, asset_prefix):
        block = re.sub(r'\bid="[^"]+"', f'id="{article_id}"', template, count=1)
        block = re.sub(r'aria-labelledby="[^"]+"', f'aria-labelledby="{article_id}-title"', block, count=1)
        block = re.sub(
            r'<p class="news-detail__meta">.*?</p>',
            '<p class="news-detail__meta">\n'
            f'                <time datetime="{date_value}">{html.escape(data["date"])}</time>\n'
            f'                <span>{html.escape(data["location"])}</span>\n'
            '              </p>',
            block,
            count=1,
            flags=re.DOTALL,
        )
        block = re.sub(r'<h2[^>]*class="news-detail__title"[^>]*>.*?</h2>', f'<h2 id="{article_id}-title" class="news-detail__title">{html.escape(data["title"])}</h2>', block, count=1, flags=re.DOTALL)
        paragraphs = "".join(f"<p>\n                  {html.escape(p.strip())}\n                </p>\n" for p in re.split(r"\n\s*\n", data["article"]) if p.strip())
        block = re.sub(r'<div class="news-detail__text">.*?</div>', f'<div class="news-detail__text">\n                {paragraphs}              </div>', block, count=1, flags=re.DOTALL)
        if image_file:
            picture = re.search(r"<picture>.*?</picture>", block, re.DOTALL)
            if picture:
                alt = data["alt"] or data["title"]
                replacement = (
                    "<picture>\n"
                    f'  <img src="{asset_prefix}{image_file.name}" alt="{html.escape(alt, quote=True)}" '
                    'loading="lazy" decoding="async" />\n'
                    "</picture>"
                )
                block = block[:picture.start()] + replacement + block[picture.end():]
        return block

    def sort_language_cards(self, text):
        slider = re.search(r'(<ul class="news-slider"[^>]*>)(.*?)(</ul>)', text, re.DOTALL)
        if not slider:
            return text
        cards = list(re.finditer(r"<li>\s*<article\s+class=\"news-card\">.*?</article>\s*</li>", slider.group(2), re.DOTALL))
        if len(cards) < 2:
            return text
        items = [card.group(0) for card in cards]
        items.sort(key=lambda item: (re.search(r'<time datetime="([^"]+)">', item).group(1) if re.search(r'<time datetime="([^"]+)">', item) else ""), reverse=True)
        return text[:slider.start(2)] + "\n" + "\n".join(items) + "\n          " + text[slider.end(2):]

    def sort_language_details(self, text):
        matches = detail_blocks(text)
        if len(matches) < 2:
            return text
        ordered = sorted(matches, key=lambda match: (re.search(r'<time datetime="([^"]+)">', match.group(0)).group(1) if re.search(r'<time datetime="([^"]+)">', match.group(0)) else ""), reverse=True)
        replacements = [(match.start(), match.end(), ordered[index].group(0)) for index, match in enumerate(matches)]
        for start, end, block in reversed(replacements):
            text = text[:start] + block + text[end:]
        return text

    def update_home_carousels(self, root):
        configs = (
            ("es", root / "novedades" / "index.html", root / "index.html", "assets/", "./novedades/", "Conocer más"),
            ("en", root / "en" / "news" / "index.html", root / "en" / "index.html", "../assets/", "../en/news/", "Learn more"),
            ("pt", root / "pt" / "novidades" / "index.html", root / "pt" / "index.html", "../assets/", "../pt/novidades/", "Saiba mais"),
        )
        for _code, source_page, home_page, asset_rewrite, link_prefix, link_text in configs:
            if not source_page.exists() or not home_page.exists():
                continue
            source = source_page.read_text(encoding="utf-8")
            source_slider = re.search(r'(<ul class="news-slider"[^>]*>)(.*?)(</ul>)', source, re.DOTALL)
            home = home_page.read_text(encoding="utf-8")
            home_slider = re.search(r'(<ul class="news-slider"[^>]*>)(.*?)(</ul>)', home, re.DOTALL)
            if not source_slider or not home_slider:
                continue
            cards = list(re.finditer(r"<li>\s*<article\s+class=\"news-card\">.*?</article>\s*</li>", source_slider.group(2), re.DOTALL))
            cards.sort(key=lambda card: (re.search(r'<time datetime="([^"]+)">', card.group(0)).group(1) if re.search(r'<time datetime="([^"]+)">', card.group(0)) else ""), reverse=True)
            latest = []
            for card in cards[:3]:
                block = card.group(0)
                block = block.replace("../../assets/", asset_rewrite).replace("../assets/", asset_rewrite)
                block = re.sub(r'href="#([^"]+)"', rf'href="{link_prefix}#\g<1>"', block)
                block = re.sub(r'<p class="news-card__title">(.*?)</p>', r'<h3 class="news-card__title">\1</h3>', block, flags=re.DOTALL)
                block = re.sub(r'>\s*Conocer más\s*<', f'>\n                    {link_text}\n                  <', block)
                block = re.sub(r'>\s*Learn more\s*<', f'>\n                    {link_text}\n                  <', block)
                block = re.sub(r'>\s*Saiba mais\s*<', f'>\n                    {link_text}\n                  <', block)
                latest.append(block)
            home = home[:home_slider.start(2)] + "\n" + "\n".join(latest) + "\n            " + home[home_slider.end(2):]
            home_page.write_text(home, encoding="utf-8")

    def add_news(self, text, root, article_id, title, date_value, date_label, location, article, image_file):
        slider_match = re.search(r'<ul class="news-slider"[^>]*>(.*?)</ul>', text, re.DOTALL)
        if not slider_match:
            raise ValueError("No se encontró el listado de novedades.")
        card_matches = list(re.finditer(r"<li>\s*<article\s+class=\"news-card\">.*?</article>\s*</li>", slider_match.group(1), re.DOTALL))
        if not card_matches:
            raise ValueError("No hay una tarjeta existente para usar como plantilla.")
        template_card = card_matches[0].group(0)

        detail_matches = detail_blocks(text)
        if not detail_matches:
            raise ValueError("No hay un artículo existente para usar como plantilla.")
        template_detail = detail_matches[0].group(0)

        new_card = self.format_card(template_card, article_id, title, date_value, date_label, image_file, root)
        new_detail = self.format_detail(template_detail, article_id, title, date_value, date_label, location, article, image_file, root)

        insertion = slider_match.end(1)
        text = text[:insertion] + "\n" + new_card + text[insertion:]
        details_marker = '<div class="news-page__details">'
        marker_pos = text.find(details_marker)
        if marker_pos < 0:
            raise ValueError("No se encontró la sección de artículos.")
        insert_pos = marker_pos + len(details_marker)
        text = text[:insert_pos] + "\n" + new_detail + text[insert_pos:]
        return text

    def sort_news(self, text):
        text = self.sort_cards(text)
        text = self.sort_details(text)
        return self.normalize_detail_navigation(text)

    def sort_cards(self, text):
        slider = re.search(r'(<ul class="news-slider"[^>]*>)(.*?)(</ul>)', text, re.DOTALL)
        if not slider:
            return text
        cards = list(re.finditer(r"<li>\s*<article\s+class=\"news-card\">.*?</article>\s*</li>", slider.group(2), re.DOTALL))
        if len(cards) < 2:
            return text
        items = [card.group(0) for card in cards]

        def card_date(item):
            match = re.search(r'<time datetime="([^"]+)">', item)
            return match.group(1) if match else ""

        items.sort(key=card_date, reverse=True)
        replacement = "\n" + "\n".join(items) + "\n          "
        return text[:slider.start(2)] + replacement + text[slider.end(2):]

    def sort_details(self, text):
        matches = detail_blocks(text)
        if len(matches) < 2:
            return text

        def detail_date(match):
            date_match = re.search(r'<time datetime="([^"]+)">', match.group(0))
            return date_match.group(1) if date_match else ""

        ordered = sorted(matches, key=detail_date, reverse=True)
        replacements = [(match.start(), match.end(), ordered[index].group(0)) for index, match in enumerate(matches)]
        # Replace at the original positions with the blocks in descending date order.
        for start, end, block in reversed(replacements):
            text = text[:start] + block + text[end:]
        return text

    def format_card(self, template, article_id, title, date_value, date_label, image_file, root):
        block = template
        block = re.sub(r'href="#[^"]+"', f'href="#{article_id}"', block, count=1)
        block = re.sub(r'<p class="news-card__title">.*?</p>', f'<p class="news-card__title">{html.escape(title)}</p>', block, count=1, flags=re.DOTALL)
        block = re.sub(r'<time datetime="[^"]+">[^<]*</time>', f'<time datetime="{date_value}">{html.escape(date_label)}</time>', block, count=1)
        block = self.replace_picture(block, image_file, root, title, title)
        sr_match = re.search(r'<span class="sr-only">: .*?</span>', block)
        if sr_match:
            block = block[:sr_match.start()] + f'<span class="sr-only">: {html.escape(title)}</span>' + block[sr_match.end():]
        return block

    def format_detail(self, template, article_id, title, date_value, date_label, location, article, image_file, root):
        block = template
        block = re.sub(r'\bid="[^"]+"', f'id="{article_id}"', block, count=1)
        block = re.sub(r'aria-labelledby="[^"]+"', f'aria-labelledby="{article_id}-title"', block, count=1)
        block = re.sub(
            r'<p class="news-detail__meta">.*?</p>',
            '<p class="news-detail__meta">\n'
            f'                <time datetime="{date_value}">{html.escape(date_label)}</time>\n'
            f'                <span>{html.escape(location)}</span>\n'
            '              </p>',
            block,
            count=1,
            flags=re.DOTALL,
        )
        block = re.sub(r'<h2[^>]*class="news-detail__title"[^>]*>.*?</h2>', f'<h2 id="{article_id}-title" class="news-detail__title">{html.escape(title)}</h2>', block, count=1, flags=re.DOTALL)
        paragraphs = "".join(f"<p>\n                  {html.escape(p.strip())}\n                </p>\n" for p in re.split(r"\n\s*\n", article) if p.strip())
        block = re.sub(r'<div class="news-detail__text">.*?</div>', f'<div class="news-detail__text">\n                {paragraphs}              </div>', block, count=1, flags=re.DOTALL)
        block = self.replace_picture(block, image_file, root, title, title)
        return block

    def edit_news(self, text, root, article_id, title, date_value, date_label, location, article, image_file):
        # Update card: locate <li> containing the detail-link target.
        slider_match = re.search(r'<ul class="news-slider"[^>]*>(.*?)</ul>', text, re.DOTALL)
        if slider_match:
            for card in re.finditer(r"<li>\s*<article\s+class=\"news-card\">.*?</article>\s*</li>", slider_match.group(1), re.DOTALL):
                if f'href="#{article_id}"' not in card.group(0):
                    continue
                block = card.group(0)
                block = re.sub(r'<p class="news-card__title">.*?</p>', f'<p class="news-card__title">{html.escape(title)}</p>', block, count=1, flags=re.DOTALL)
                block = re.sub(r'<time datetime="[^"]+">[^<]*</time>', f'<time datetime="{date_value}">{html.escape(date_label)}</time>', block, count=1)
                block = self.replace_picture(block, image_file, root, title, title)
                start = slider_match.start(1) + card.start()
                end = slider_match.start(1) + card.end()
                text = text[:start] + block + text[end:]
                break

        for match in detail_blocks(text):
            if match.group(1) != article_id:
                continue
            block = self.format_detail(match.group(0), article_id, title, date_value, date_label, location, article, image_file, root)
            text = text[:match.start()] + block + text[match.end():]
            break
        return text


def update_json_ld(text, article_id, title, date_value, date_label, location, article, image_file):
    script_pattern = re.compile(r'(<script\s+type="application/ld\+json">\s*)(.*?)(\s*</script>)', re.DOTALL)
    script = script_pattern.search(text)
    if not script:
        return text
    try:
        data = json.loads(script.group(2))
    except json.JSONDecodeError:
        return text
    graph = data.get("@graph", [])
    found = False
    image = "../assets/" + image_file.name if image_file else None
    for node in graph:
        if node.get("@type") == "NewsArticle" and node.get("@id", "").endswith("#" + article_id):
            found = True
            node["headline"] = title
            node["articleBody"] = article
            node["datePublished"] = date_value
            node["url"] = f"https://www.optimi.com.ar/novedades/#{article_id}"
            node["contentLocation"] = {"@type": "Place", "name": location}
            if image:
                node["image"] = "https://www.optimi.com.ar/" + image.replace("../", "")
            break
    if not found:
        graph.append({
            "@type": "NewsArticle",
            "@id": f"https://www.optimi.com.ar/novedades/#{article_id}",
            "headline": title,
            "datePublished": date_value,
            "url": f"https://www.optimi.com.ar/novedades/#{article_id}",
            "articleBody": article,
            "inLanguage": "es",
            "contentLocation": {"@type": "Place", "name": location},
            "isPartOf": {"@id": "https://www.optimi.com.ar/novedades/#webpage"},
            **({"image": "https://www.optimi.com.ar/" + image.replace("../", "")} if image else {}),
        })
        data["@graph"] = graph
    news_positions = [i for i, node in enumerate(graph) if node.get("@type") == "NewsArticle"]
    news_nodes = [graph[i] for i in news_positions]
    news_nodes.sort(
        key=lambda node: str(node.get("datePublished", "")),
        reverse=True,
    )
    for position, node in zip(news_positions, news_nodes):
        graph[position] = node
    rendered = json.dumps(data, ensure_ascii=False, indent=2)
    return text[:script.start()] + script.group(1) + rendered + script.group(3) + text[script.end():]


def remove_newsarticle_json_ld(text, article_id):
    script_pattern = re.compile(r'(<script\s+type="application/ld\+json">\s*)(.*?)(\s*</script>)', re.DOTALL)
    script = script_pattern.search(text)
    if not script:
        return text
    try:
        data = json.loads(script.group(2))
    except json.JSONDecodeError:
        return text

    graph = data.get("@graph")
    if isinstance(graph, list):
        filtered = []
        for node in graph:
            node_id = str(node.get("@id", ""))
            node_url = str(node.get("url", ""))
            if node_id.endswith("#" + article_id) or node_url.endswith("#" + article_id):
                continue
            filtered.append(node)
        data["@graph"] = filtered

    rendered = json.dumps(data, ensure_ascii=False, indent=2)
    return text[:script.start()] + script.group(1) + rendered + script.group(3) + text[script.end():]


if __name__ == "__main__":
    app = NewsEditor()
    app.mainloop()
