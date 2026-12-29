"""Static, independently linkable German and English HTML, including downloads."""

from datetime import date, datetime
from html import escape
from pathlib import Path
from string import Template

from projects import CATEGORIES, SOFTWARE, WEB
from releases import ORIGIN

PAGE = Template(Path(__file__).with_name("page.html").read_text(encoding="utf-8"))


def icon(name):
    return f'<svg class="icon icon-{name}" aria-hidden="true"><use href="/assets/ui.svg#{name}"/></svg>'


def artwork(slug):
    return f'<svg class="art" aria-hidden="true"><use href="/assets/projects.svg#{slug}"/></svg>'


def tile(slug, lang, url=None):
    if url:
        name, _, summary = WEB[slug]
    else:
        name, _, summary, _, _ = SOFTWARE[slug]
    href = url or f"{'/en' if lang else ''}/projects/{slug}/"
    arrow = "external" if url else "chevron"
    subtitle = ("Beitrag zur Fabric-Mod", "Fabric mod contribution")[lang] if slug == "skys-map-exposer" else summary[lang]
    return f"""<li data-project="{slug}"><a class="project" href="{href}">
      {artwork(slug)}<span><strong>{escape(name)}</strong><small>{escape(subtitle)}</small></span>
      {icon(arrow)}</a></li>"""


def catalog(lang):
    heading = ("Meine Projekte", "My projects")[lang]
    search = ("Projekt suchen", "Search projects")[lang]
    clear = ("Suche löschen", "Clear search")[lang]
    hero = f"""<div class="hero wrap">
      <h1>{heading}</h1>
      <search>{icon('search')}<input type="search" aria-label="{search}" placeholder="{search} …"
        id="search" autocomplete="off" spellcheck="false">
        <kbd aria-hidden="true">/</kbd>
        <button type="button" aria-label="{clear}" hidden>{icon('close')}</button>
      </search>
    </div>"""
    sections = []
    for category, names in CATEGORIES.items():
        rows = [tile(slug, lang, project[1]) for slug, project in WEB.items()] if category == "web" else []
        for slug, project in SOFTWARE.items():
            if project[1] == category:
                rows.append(tile(slug, lang))
        sections.append(f"""<section class="group {category}">
          <h2>{icon(category)}{names[lang]}</h2><ul>{''.join(rows)}</ul></section>""")
    reset = ("Alle Projekte anzeigen", "Show all projects")[lang]
    empty = ("Keine passenden Projekte gefunden.", "No matching projects.")[lang]
    body = f"""<div class="catalog">{''.join(sections)}</div>
       <p id="results" class="sr" role="status"></p>
       <div id="empty" hidden><h2>{empty}</h2><button class="action">{reset}</button></div>"""
    return hero, body


def platform_label(file):
    labels = {"android": "Android", "wearos": "Wear OS", "minecraft": "Minecraft",
              "windows": "Windows", "linux": "Linux", "ubuntu": "Ubuntu", "fedora": "Fedora",
              "arch": "Arch", "debian": "Debian", "macos": "macOS", "arm64": "ARM64"}
    parts = file["platform"].split("-")
    if len(parts) == 3 and parts[0] == "linux":
        parts = parts[1:]
    return " ".join(labels.get(p, p) for p in parts)


def downloads(release, lang):
    tr = lambda de, en: en if lang else de
    meta = ""
    if release["version"]:
        published = datetime.fromisoformat(release["publishedAt"])
        day = published.strftime("%d.%m.%Y" if not lang else "%d %b %Y")
        meta = f'<p class="meta">Version {escape(release["version"])}<time>{day}</time></p>'
    if release.get("storeUrl"):
        action = tr("Bei Google Play öffnen", "Open in Google Play")
        platforms = tr("Android und Wear OS", "Android and Wear OS")
        return f"""<section class="panel"><h2>{platforms}</h2>{meta}
          <a class="action" href="{escape(release['storeUrl'])}">{action}{icon("external")}</a></section>"""
    rows = []
    for file in release["files"]:
        number = f'{file["size"] / 1e6:.1f}' if file["size"] >= 1e6 else f'{file["size"] / 1e3:.0f}'
        size = (number if lang else number.replace(".", ",")) + (" MB" if file["size"] >= 1e6 else " kB")
        name, url = escape(file["name"]), escape(file["url"].removeprefix(ORIGIN))
        rows.append(f"""<li><a class="download" href="{url}" download="{name}">
          <span><strong>{platform_label(file)}</strong><small>{name}</small></span>
          <span class="size">{size}</span>{icon("download")}</a></li>""")
    if rows:
        sums = escape(release["checksumsUrl"].removeprefix(ORIGIN))
        link = tr("SHA-256-Prüfsummen", "SHA-256 checksums")
        content = f'<ul>{"".join(rows)}</ul><a class="text-link sums" href="{sums}" download>{link}</a>'
    else:
        message = {
            "unavailable": tr("Release-Daten sind gerade nicht verfügbar.", "Release data is currently unavailable."),
            "no-release": tr("Für dieses Projekt gibt es noch kein Release.", "This project has no releases yet."),
            "published": tr("Für diese Version ist kein Download freigegeben.", "No download is available for this version."),
        }[release["status"]]
        content = f'<p class="message">{message}</p>'
    return f'<section class="panel"><h2>Downloads</h2>{meta}{content}</section>'


def detail(slug, lang, home, release):
    name, category, summary, about, install = SOFTWARE[slug]
    back = ("Alle Projekte", "All projects")[lang]
    more = ""
    if slug == "skys-map-exposer":
        more = '<a class="text-link" href="https://github.com/SkyStormer1/SkysMapExposer">' + (
            "Originalprojekt von SkyStormer1", "Original project by SkyStormer1")[lang] + icon("external") + "</a>"
    if slug == "gradevision":
        more = f'<a class="text-link" href="{WEB["gradevision-web"][1]}">GradeVision Web &amp; iOS{icon("external")}</a>'
    usage = ("Erste Schritte", "Getting started")[lang]
    hero = f"""<div class="wrap intro">
      <a class="back" href="{home}">{icon("back")}{back}</a>
      <div>{artwork(slug)}<div><h1>{escape(name)}</h1><p>{escape(summary[lang])}</p></div></div>
    </div>"""
    body = f"""<div class="columns"><article><h2>{("Über", "About")[lang]} {escape(name)}</h2>
      <p>{escape(about[lang])}</p><h2>{usage}</h2><p>{escape(install[lang])}</p>{more}</article>
      {downloads(release, lang)}</div>"""
    return hero, body


def render(root, manifests):
    pages = ["/"] + [f"/projects/{slug}/" for slug in SOFTWARE]
    sitemap = []
    for lang, locale in enumerate(("de", "en")):
        prefix = "/en" if lang else ""
        home = prefix + "/"
        tr = lambda de, en: en if lang else de
        for path in pages + (["/404.html"] if not lang else []):
            url = prefix + path
            title = tr("Meine Projekte", "My projects")
            description = tr("Webprojekte, Minecraft-Plugins und Apps von SkyExit mit aktuellen Downloads.",
                             "Web projects, Minecraft plugins and apps by SkyExit, with the latest downloads.")
            links = ""
            if path == "/404.html":
                page, hero = "missing", ""
                title = "404"
                body = f'<h1>404</h1><p>Seite nicht gefunden / Page not found</p><a class="action" href="/">SkyExit</a>'
                path = "/"
                destination = root / "404.html"
            else:
                sitemap.append(ORIGIN + url)
                links = f"""<link rel="canonical" href="{ORIGIN}{url}">
    <link rel="alternate" hreflang="de" href="{ORIGIN}{path}">
    <link rel="alternate" hreflang="en" href="{ORIGIN}/en{path}">"""
                destination = root / url.strip("/") / "index.html"
                if path == "/":
                    page = "directory"
                    hero, body = catalog(lang)
                else:
                    page = "detail"
                    slug = path.split("/")[2]
                    title = SOFTWARE[slug][0]
                    description = SOFTWARE[slug][3][lang]
                    hero, body = detail(slug, lang, home, manifests[slug])
            languages = ""
            for code, href, label in [("de", path, "Deutsch"), ("en", "/en" + path, "English")]:
                active = ' aria-current="page"' if code == locale else ""
                languages += f'<a lang="{code}" hreflang="{code}" href="{href}" aria-label="{label}"{active}>{code.upper()}</a>'
            footer = f'<a href="{home}">{tr("Alle Projekte", "All projects")}</a>' if page == "detail" else ""
            html = PAGE.substitute(
                lang=locale, links=links, title=escape(title + " | SkyExit"), description=escape(description),
                page=page, skip=tr("Zum Inhalt", "Skip to content"), home=home, github=icon("github"),
                language=tr("Sprache", "Language"), languages=languages, dark=tr("Dunkelmodus", "Dark mode"),
                light=tr("Hellmodus", "Light mode"), moon=icon("moon"), sun=icon("sun"),
                hero=hero, body=body, year=date.today().year, footer=footer,
            )
            destination.parent.mkdir(exist_ok=True, parents=True)
            destination.write_text(html, encoding="utf-8")
    (root / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{url}</loc></url>\n" for url in sitemap) + "</urlset>\n", encoding="utf-8")
