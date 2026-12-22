"""Generate a static, bilingual GitHub Pages artifact from the tap."""

import argparse
from html import escape
import json
from pathlib import Path
import shutil
from urllib.parse import quote

from .catalog import REPO, collect, release_dates

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
BREW = "https://brew.sh/"
DOCS = "https://docs.brew.sh/Taps"
LANGS = {"zh-Hant": "", "en": "en/"}
GLYPHS = {
    "arrow": "M4 12h16m-6-6 6 6-6 6",
    "external": "M6 18 18 6M7 6h11v11",
    "copy": "M9 9h11v12H9zM5 15H3V3h11v2",
    "check": "m4 12 5 5L20 6",
    "globe": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2c-5 5-5 15 0 20 5-5 5-15 0-20Z",
    "search": "M16 9a7 7 0 1 1-14 0 7 7 0 1 1 14 0Zm-2 5 7 7",
    "terminal": "M4 5l7 7-7 7m9 0h7",
    "box": "m3 7 9-5 9 5v10l-9 5-9-5zm0 0 9 5 9-5m-9 5v10M8 4l9 5",
    "info": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 11v6m0-10v.5",
}


def svg(key):
    return (f'<svg aria-hidden="true" class="i {key}" viewBox="0 0 24 24">'
            f'<path d="{GLYPHS[key]}"/></svg>')


def link(url, label):
    return f'<a href="{escape(url)}">{escape(label)} {svg("external")}</a>'


def output(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text + "\n", encoding="utf-8")


class Page:
    def __init__(self, lang, translations, icons, dates, warnings):
        self.warnings = warnings[lang]
        self.lang = lang
        self.translations = translations if lang == "zh-Hant" else {}
        self.icons = icons
        self.dates = dates

    def tr(self, zh, en):
        return zh if self.lang == "zh-Hant" else en

    def field(self, item, name):
        return self.translations.get(item.path, {}).get(name) or getattr(item, name)

    def notices_for(self, item):
        return [n for n in self.warnings if not item.disabled and item.path in n["packages"]]

    def upgrade_guides(self, notices):
        sections = []
        for notice in notices:
            steps = []
            for step in notice["steps"]:
                link = ""
                if "url" in step:
                    if not step["url"].startswith("https://github.com/"):
                        raise ValueError("Expected a GitHub download link")
                    link = f'<a href="{escape(step["url"])}">{escape(step["link"])}</a> · '
                command = ""
                if "command" in step:
                    label = self.tr("複製指令", "Copy commands")
                    command = self.command_block(step["command"], label)
                steps.append(
                    f'<section><h3>{escape(step["label"])}</h3>'
                    f'<p>{link}{escape(step["body"])}</p>{command}</section>'
                )
            sections.append(
                f'<aside class="warning">{svg("info")}<div class="guide">'
                f'<strong>{escape(notice["title"])}</strong><p>{escape(notice["intro"])}</p>'
                f'<details><summary>{escape(notice["action"])}</summary>'
                f'<p>{escape(notice["before"])}</p>{"".join(steps)}</details></div></aside>'
            )
        return "".join(sections)

    def companion_redirect(self, main):
        # Preserve existing bookmarks without listing a second product.
        target = "../" + quote(main.slug, safe="") + "/"
        title = escape(main.title)
        return f"""<!doctype html>
<html lang="{self.lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex">
  <meta http-equiv="refresh" content="0; url={target}">
  <link rel="canonical" href="{target}">
  <title>{title} · Homebrew Tap</title>
</head>
<body><a href="{target}">{title}</a></body>
</html>"""

    def frame(self, path, title, desc, content):
        t = self.tr
        home = "../../" if path else "./"
        root = home + t("", "../")
        switch = root + t("en/", "") + path
        return f"""<!doctype html>
<html lang="{self.lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(desc)}">
  <meta name="color-scheme" content="light">
  <title>{escape(title)} · hawkiyc-research</title>
  <link rel="icon" href="{root}assets/parcel.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{root}assets/site.css">
  <script defer src="{root}assets/site.js"></script>
</head>
<body>
<header><nav class="wrap" aria-label="{t('主選單','Main navigation')}">
  <a class="brand" href="{home}"><img src="{root}assets/parcel.svg" width="38" height="38" alt="">hawkiyc-research</a>
  <a class="lang" href="{switch}" lang="{t('en','zh-Hant')}">{svg("globe")}{t('English','繁體中文')}</a>
  {link(REPO,'GitHub')}
</nav></header>
<main>{content}</main>
<footer class="wrap">
  <span>{t("由 hawkiyc-research 維護的第三方 Tap", "A third-party tap maintained by hawkiyc-research")}</span>
  {link(DOCS,t("Homebrew 文件","Homebrew docs"))}
</footer>
<div role="status" id="toast" aria-live="polite"></div>
</body>
</html>"""

    def logo(self, item, detail=False):
        if item.path not in self.icons:
            return '<span class="fallback">' + svg("terminal" if item.kind == "formula" else "box") + '</span>'
        root = ("../../" if detail else "") + self.tr("", "../")
        return f'<img class="icon" alt="" src="{root}assets/{item.path}.png" width="80" height="80">'

    def labels(self, item):
        state = ""
        if item.disabled:
            state = self.tr("已停用", "Disabled")
        elif item.deprecated:
            state = self.tr("即將停用", "Deprecated")
        badge = f'<span class="status">{state}</span>' if state else ""
        return (f'<span class="tag {item.kind}">{item.kind.title()}</span>'
                f'<span class="version">{escape(item.version)}</span>{badge}')

    def command(self, item, verb="install"):
        command = item.command(verb)
        action = {"install": "安裝", "upgrade": "更新", "uninstall": "移除"}[verb]
        label = self.tr(f"複製{action}指令", f"Copy {verb} commands" if "\n" in command else f"Copy {verb} command")
        return self.command_block(command, label)

    @staticmethod
    def command_block(command, label):
        return f"""<div class="cmd"><code dir="ltr">{escape(command)}</code>
<button type="button" class="copy-btn" hidden aria-label="{label}" title="{label}">{svg("copy")}{svg("check")}</button></div>"""

    def row(self, item):
        detail = self.tr("查看套件", "View package")
        desc = escape(self.field(item, "desc"))
        hints = "".join(
            f'<span class="hint">{svg("info")}{escape(hint)}</span>'
            for n in self.notices_for(item)
            for hint in (n["hint"], n.get("alert", {}).get("hint")) if hint
        )
        return f"""<li data-kind="{item.kind}" data-slug="{item.slug}">
  <a class="summary" href="{item.path}/">{self.logo(item)}
    <div><div class="title"><h3>{escape(item.title)}</h3>{self.labels(item)}</div>
      <p>{desc}</p>{hints}<span class="more">{detail} {svg("arrow")}</span>
    </div>
  </a>
  {self.command(item) if not item.disabled else ""}
</li>"""

    def index(self, items):
        t = self.tr
        title = t("套件目錄", "Packages")
        desc = t("透過 Homebrew 安裝與更新 hawkiyc-research 的應用程式和命令列工具。",
                 "Install and update apps and command-line tools from hawkiyc-research with Homebrew.")
        search = t("搜尋套件", "Search packages")
        kinds = sorted({item.kind for item in items})
        tabs = ""
        if len(kinds) > 1:
            tabs = f'<button data-filter="all" aria-pressed="true">{t("全部","All")}</button>'
            tabs += "".join(f'<button data-filter="{k}" aria-pressed="false">{k.title()}</button>' for k in kinds)
        empty = t("找不到符合的套件。", "No matching packages.") if items else t("目前沒有套件。", "No packages yet.")
        content = f"""
<section class="hero"><div class="wrap">
  <h1>Homebrew Tap</h1>
  <p>{desc}</p>
  {link(BREW,t("安裝 Homebrew","Install Homebrew"))}
</div></section>
<section class="wrap catalog">
  <div class="toolbar">
    <h2>{title} <span id="count" aria-live="polite">{len(items)}</span></h2>
    <div hidden class="filters">{tabs}</div>
    <label class="search-box" hidden>{svg("search")}<input type="search" aria-label="{search}" placeholder="{search}"></label>
  </div>
  <ul>{"".join(self.row(item) for item in items)}</ul>
  <p class="empty" {('hidden' if items else '')}>{empty}</p>
</section>"""
        return self.frame("", "Homebrew Tap", desc, content)

    def detail(self, item):
        t = self.tr
        description = self.field(item, "desc")
        name = escape(item.title)
        date = self.dates.get((item.project, item.tag))
        meta = [(t("Tap 版本", "Tap version"), escape(item.version))]
        if date:
            meta.append((t("發布日期", "Released"), f'<time datetime="{date}">{date}</time>'))
        requirements = item.requirements or (t("依套件定義", "See definition"),)
        meta.append((t("系統需求", "Requirements"), "<br>".join(map(escape, requirements))))
        facts = "".join(f"<div><dt>{key}</dt><dd>{value}</dd></div>" for key, value in meta)
        links = []
        if item.homepage:
            links.append(link(item.homepage, t("專案首頁", "Project homepage")))
        if item.project:
            project = "https://github.com/" + item.project
            if project.rstrip("/") != item.homepage.rstrip("/"):
                links.append(link(project, t("原始碼", "Source code")))
            if item.tag:
                links.append(link(project + "/releases/tag/" + quote(item.tag, safe=""), t("此版本", "Release tag")))
            links.append(link(project + "/releases", t("版本紀錄", "Release history")))
        links.append(link(REPO + "/blob/main/" + quote(item.source), t("套件定義", "Package definition")))
        notices = self.notices_for(item)
        actions = [("install", t("安裝", "Install")), ("upgrade", t("更新", "Upgrade")),
                   ("uninstall", t("移除", "Uninstall"))]
        if item.disabled:
            actions = actions[-1:]
        commands = []
        for verb, label in actions:
            commands.append(f'<h3>{label}</h3>')
            if verb == "upgrade":
                commands.extend(f'<p class="before">{escape(n["upgrade"])}</p>' for n in notices)
            commands.append(self.command(item, verb))
            if verb == "install":
                for n in notices:
                    commands.append(
                        f'<p class="setup">{escape(n["after"])}</p>'
                        f'<details class="precautions"><summary>{escape(n["help"])}</summary>'
                        f'<p>{escape(n["details"])}</p></details>'
                    )
                    if alert := n.get("alert"):
                        steps = "".join(
                            f'<p><strong>{escape(step["label"])}</strong> {escape(step["body"])}</p>'
                            for step in alert["steps"]
                        )
                        commands.append(
                            f'<aside class="notice"><h3>{svg("info")}{escape(alert["title"])}</h3>'
                            f'<p>{escape(alert["intro"])}</p>{steps}</aside>'
                        )
        if item.caveats and not notices:
            commands.append(f'<aside class="notice"><h3>{svg("info")}{t("使用須知","Notes")}</h3>'
                            f'<p>{escape(self.field(item,"caveats"))}</p></aside>')
        content = f"""
<div class="wrap detail">
  <a class="back" href="../../">{svg("arrow")}{t("套件目錄","Packages")}</a>
  <div class="intro">{self.logo(item, True)}<div>
    <div class="title"><h1>{name}</h1>{self.labels(item)}</div>
    <p>{escape(description)}</p>
  </div></div>
  {self.upgrade_guides(notices)}
  <div class="columns">
    <section class="instructions">
      <div class="subhead"><h2>{t("Homebrew 指令","Homebrew commands")}</h2>{link(BREW,t("安裝 Homebrew","Install Homebrew"))}</div>
      {"".join(commands)}
    </section>
    <aside class="facts"><h2>{t("套件資訊","Package details")}</h2><dl>{facts}</dl>
      <div class="links">{"".join(links)}</div>
    </aside>
  </div>
</div>"""
        return self.frame(item.path + "/", item.title + " · Homebrew Tap", description, content)


def build(items, destination, dates):
    # Require fresh output. Never reuse pages for renamed or removed packages.
    destination.mkdir(parents=True, exist_ok=False)
    assets = destination / "assets"
    assets.mkdir()
    for filename in ("site.css", "site.js", "parcel.svg", "valley.svg"):
        shutil.copyfile(SITE / filename, assets / filename)
    # Only explicit cask pairs share a product page. Formulae can have the same slug.
    by_path = {item.path: item for item in items}
    aliases = {item.path: by_path["cask/" + item.components[1]] for item in items
               if item.kind == "cask" and item.components and item.slug == item.components[0]}
    items = [item for item in items if item.path not in aliases]
    icons = set()
    for item in items:
        icon = SITE / "icons" / (item.path + ".png")
        if icon.is_file() and not icon.is_symlink():
            target = assets / (item.path + ".png")
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(icon, target)
            icons.add(item.path)
    translations = json.loads((SITE / "zh-Hant.json").read_text(encoding="utf-8"))
    warnings = json.loads((SITE / "warnings.json").read_text(encoding="utf-8"))
    for lang, folder in LANGS.items():
        page = Page(lang, translations, icons, dates, warnings)
        base = destination / folder
        output(base / "index.html", page.index(items))
        for item in items:
            output(base / item.path / "index.html", page.detail(item))
        for path, main in aliases.items():
            output(base / path / "index.html", page.companion_redirect(main))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True, help="a new directory")
    args = parser.parse_args()
    items = collect(ROOT)
    build(items, args.output, release_dates(items))
    print(f"Built {len(items)} packages in {len(LANGS)} languages.")


if __name__ == "__main__":
    main()
