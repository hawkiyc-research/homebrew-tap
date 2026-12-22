import hashlib
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from urllib.parse import urlsplit

from scripts import build_site, catalog


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        self.targets.extend(value for key, value in attrs if key in ("src", "href"))


class CatalogTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.rows = {"cask": {}, "formula": {}}
        lookup = patch.object(catalog.subprocess, "check_output", side_effect=self.brew)
        self.brew_calls = lookup.start()
        self.addCleanup(lookup.stop)

    def add(self, path, **extra):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(path)
        kind = "cask" if path.startswith("Casks/") else "formula"
        row = {"tap": catalog.TAP, "desc": "Tool & <code>", "homepage": "https://example.org/",
               "ruby_source_checksum": {"sha256": hashlib.sha256(file.read_bytes()).hexdigest()}}
        if kind == "cask":
            row.update(token=file.stem, name=["Example"], version="1.2.3")
        else:
            row.update(name=file.stem, versions={"stable": "2.4.0"})
        row.update(extra)
        self.rows[kind][file.stem] = row
        return row

    def brew(self, args, timeout, env):
        self.assertNotIn("TAP_READ_TOKEN", env)
        self.assertEqual(args[:3], ["brew", "info", "--json=v2"])
        kind = args[3][2:]
        self.assertIn(kind, self.rows)
        self.assertLessEqual(len(args[4:]), catalog.BATCH_SIZE)
        rows = []
        for name in args[4:]:
            self.assertTrue(name.startswith(catalog.TAP + "/"))
            rows.append(self.rows[kind][name.split("/")[-1]])
        return json.dumps({catalog.TYPES[kind][1]: rows}).encode()

    def render(self, folder="out"):
        out = self.root / folder
        with patch.dict(os.environ, TAP_READ_TOKEN="test-value"):
            build_site.build(catalog.collect(self.root), out, {})
        return out

    def test_stein_guidance_belongs_to_its_card_and_product_page(self):
        self.add("Casks/stein.rb", name=["Stein"], version="0.5.0")
        self.add("Casks/stein-updater.rb", name=["SteinUpdater"], version="9.4.3")
        self.add("Casks/other.rb")
        site = self.render()
        trust = "brew trust --cask hawkiyc-research/tap/stein-updater"
        install = f'<code dir="ltr">{trust}\nbrew install --cask hawkiyc-research/tap/stein</code>'
        for folder, text in (("", "Stein 0.4.0 及更早版本不支援自我更新。"),
                             ("en", "Stein 0.4.0 and earlier cannot update themselves.")):
            root = site / folder
            index = (root / "index.html").read_text()
            self.assertEqual(index.count("<li "), 2)
            self.assertIn('id="count" aria-live="polite">2</span>', index)
            self.assertNotIn('class="warning"', index)
            self.assertNotIn('data-slug="stein-updater"', index)
            self.assertNotIn('href="cask/stein-updater/', index)
            card = index.split('data-slug="stein">', 1)[1].split("</li>", 1)[0]
            self.assertIn('href="cask/stein/"', card)
            self.assertIn('class="hint"', card)
            self.assertIn("0.4.0", card)
            self.assertEqual(index.count("0.4.0"), 1)
            self.assertNotIn("<details", card)
            self.assertNotIn("<summary", card)
            self.assertEqual(card.count('class="cmd"'), 1)
            self.assertEqual(card.count('class="copy-btn"'), 1)
            self.assertIn(f'<div class="cmd">{install}\n<button type="button" class="copy-btn"', card)
            copy_label = "Copy install commands" if folder else "複製安裝指令"
            self.assertIn(f'aria-label="{copy_label}"', card)
            page = (root / "cask/stein/index.html").read_text()
            for html in (index, page):
                self.assertEqual(html.count(install), 1)
                self.assertNotIn("SteinUpdater", html)
                self.assertNotIn("9.4.3", html)
                self.assertNotIn("brew install --cask hawkiyc-research/tap/stein-updater", html)
                self.assertNotIn("brew install --cask --adopt hawkiyc-research/tap/stein-updater", html)
            self.assertLess(page.index("<h1>Stein</h1>"), page.index(text))
            self.assertLess(page.index(text), page.index('class="instructions"'))
            self.assertEqual(page.count(text), 1)
            guide = page.split('<aside class="warning">')[1].split("</aside>")[0]
            self.assertIn("⌘Q", guide)
            self.assertIn("Starting with Stein 0.5.0" if folder else "從 0.5.0 起", guide)
            self.assertIn("manually in Terminal" if folder else "手動執行", guide)
            self.assertIn(f"{trust}\nbrew update\nbrew upgrade --cask hawkiyc-research/tap/stein</code>", guide)
            self.assertIn("https://github.com/hawkiyc-research/Stein/releases/latest", guide)
            self.assertIn("/Applications/Stein.app", guide)
            self.assertIn("ZIP-only" if folder else "日後仍需手動下載", guide)
            self.assertIn(f"{trust}\nbrew update\nbrew install --cask --adopt hawkiyc-research/tap/stein</code>", guide)
            self.assertEqual(page.count("Open Anyway" if folder else "強制打開"), 1)
            self.assertIn("self-signed certificate" if folder else "固定自簽憑證", page)
            self.assertIn("App Management" if folder else "App 管理", page)
            self.assertIn(f"{trust}\nbrew update\nbrew upgrade --cask hawkiyc-research/tap/stein-updater "
                          "hawkiyc-research/tap/stein</code>", page)
            self.assertIn("brew uninstall --cask hawkiyc-research/tap/stein hawkiyc-research/tap/stein-updater", page)
            old = root / "cask/stein-updater/index.html"
            redirect = old.read_text()
            self.assertIn('http-equiv="refresh" content="0; url=../stein/"', redirect)
            self.assertIn('name="robots" content="noindex"', redirect)
            self.assertIn('<a href="../stein/">Stein</a>', redirect)
            self.assertNotIn("brew trust", redirect)
            self.assertNotIn("SteinUpdater", redirect)
            self.assertEqual((old.parent / "../stein/").resolve(), (root / "cask/stein").resolve())
            other = (root / "cask/other/index.html").read_text()
            self.assertNotIn(text, other)
            self.assertNotIn("brew trust", other)
            self.assertIn("brew install --cask hawkiyc-research/tap/other</code>", other)

    def test_post_approval_alerts_only_appear_with_stein_installation(self):
        self.add("Casks/stein.rb", name=["Stein"])
        self.add("Casks/stein-updater.rb")
        self.add("Casks/other.rb")
        site = self.render()
        for folder, hint, title, phrases in (
            ("", "所有安裝方式都可能收到「App 管理」通知", "授權後仍出現 App 管理警示",
             ("無論透過哪種方式安裝 Stein", "ZIP", "原始碼", "尚未執行更新", "Homebrew 會一併安裝",
              "獨立的 App", "各自要求授權", "兩則通知", "每個 App 各一則", "允許前",
              "重新登入或重開機", "通知中心", "清除後又出現", "更新遭拒")),
            ("en", "App Management alerts can appear with any installation method",
             "App Management alerts after approval",
             ("no matter how you installed Stein", "ZIP", "from source", "before you run an update",
              "Homebrew installs both", "separate apps", "requests access independently",
              "two notifications", "one for each app", "before you grant access", "sign in again or restart",
              "Notification Center", "alert returns", "update is blocked")),
        ):
            with self.subTest(locale=folder):
                root = site / folder
                index = (root / "index.html").read_text()
                card = index.split('data-slug="stein">', 1)[1].split("</li>", 1)[0]
                self.assertIn(hint, card)
                self.assertEqual(index.count(hint), 1)
                self.assertNotIn(title, index)
                page = (root / "cask/stein/index.html").read_text()
                self.assertEqual(page.count(title), 1)
                self.assertLess(page.index("brew install --cask hawkiyc-research/tap/stein</code>"),
                                page.index(title))
                self.assertLess(page.index(title), page.index("brew uninstall --cask"))
                before, alert = page.split(title)
                self.assertEqual(before.count("<details"), before.count("</details>"))
                alert = alert.split("</aside>", 1)[0]
                for phrase in phrases:
                    self.assertIn(phrase, alert)
                for slug in ("other", "stein-updater"):
                    other = (root / "cask" / slug / "index.html").read_text()
                    self.assertNotIn(title, other)
                    self.assertNotIn(hint, other)

    def test_disabled_package_does_not_expose_install_instructions(self):
        self.add("Casks/stein.rb", name=["Stein"], disabled=True, caveats="Disabled for testing")
        self.add("Casks/stein-updater.rb")
        site = self.render()
        for page in ("index.html", "cask/stein/index.html"):
            html = (site / page).read_text()
            self.assertNotIn("brew install", html)
            self.assertNotIn("brew upgrade", html)
            self.assertNotIn("brew trust", html)
            self.assertNotIn("授權後仍出現 App 管理警示", html)
            self.assertNotIn("所有安裝方式都可能收到「App 管理」通知", html)

    def test_companions_are_configurable_and_never_change_a_same_named_formula(self):
        self.add("Casks/demo.rb")
        self.add("Casks/satellite.rb")
        self.add("Formula/demo.rb")
        self.add("Formula/satellite.rb")
        manifest = self.root / "sources.json"
        source = {"repository": "owner/demo", "repository_id": 11}
        manifest.write_text(json.dumps({"demo": dict(source, companion="satellite"), "satellite": source}))
        with patch.object(catalog, "SOURCES", manifest):
            items = {p.path: p for p in catalog.collect(self.root)}
            site = self.render()
        index = (site / "en/index.html").read_text()
        self.assertNotIn('href="cask/satellite/"', index)
        self.assertNotIn("<details", index)
        self.assertEqual(index.count('class="copy-btn"'), 3)
        for path in ("cask/demo", "formula/demo", "formula/satellite"):
            self.assertIn(f'href="{path}/"', index)
        self.assertIn('url=../demo/', (site / "en/cask/satellite/index.html").read_text())
        self.assertNotIn('http-equiv="refresh"', (site / "en/formula/satellite/index.html").read_text())
        for name in ("demo", "satellite"):
            item = items["cask/" + name]
            self.assertEqual(item.command("install"),
                             f"brew trust --cask {catalog.TAP}/satellite\nbrew install --cask {catalog.TAP}/demo")
            self.assertEqual(item.command("upgrade"),
                             f"brew trust --cask {catalog.TAP}/satellite\nbrew update\n"
                             f"brew upgrade --cask {catalog.TAP}/satellite {catalog.TAP}/demo")
            self.assertEqual(item.command("uninstall"), f"brew uninstall --cask {catalog.TAP}/demo {catalog.TAP}/satellite")
        self.assertEqual(items["formula/demo"].command("upgrade"), f"brew update\nbrew upgrade --formula {catalog.TAP}/demo")
        self.assertEqual(items["formula/demo"].command("install"), f"brew install --formula {catalog.TAP}/demo")

    def test_discovery_does_not_depend_on_release_manifest_or_curated_icons(self):
        self.add("Casks/b/beam.rb")
        self.add("Formula/b/beam.rb", revision=2)
        self.add("Formula/orbit@2.rb")
        site = self.render()
        for lang in ("", "en/"):
            index = (site / lang / "index.html").read_text()
            for path in ("cask/beam", "formula/beam", "formula/orbit@2"):
                self.assertIn(f'href="{path}/"', index)
                detail = (site / lang / path / "index.html").read_text()
                kind, slug = path.split("/")
                self.assertIn(f"brew install --{kind} hawkiyc-research/tap/{slug}", detail)
                self.assertIn("Tool &amp; &lt;code&gt;", detail)
                self.assertIn("fallback", detail)
            self.assertIn("2.4.0_2", index)
            self.assertIn("data-filter", index)
        self.assertEqual(len(list(site.rglob("index.html"))), 8)
        for file in site.rglob("index.html"):
            parser = Links()
            parser.feed(file.read_text())
            for url in parser.targets:
                if urlsplit(url).scheme:
                    continue
                target = (file.parent / url).resolve()
                self.assertTrue(target.is_relative_to(site.resolve()))
                self.assertTrue((target / "index.html" if url.endswith("/") else target).is_file(), url)

    def test_next_build_reflects_rename_update_and_removal(self):
        self.add("Casks/glass.rb")
        self.add("Formula/milk.rb")
        old = self.render("first")
        self.assertTrue((old / "cask/glass/index.html").exists())
        (self.root / "Casks/glass.rb").rename(self.root / "Casks/water.rb")
        self.add("Casks/water.rb", version="4.0")
        (self.root / "Formula/milk.rb").rename(self.root / "retired.txt")
        current = self.render("second")
        self.assertNotIn("milk", (current / "index.html").read_text())
        self.assertFalse((current / "cask/glass").exists())
        self.assertIn("4.0", (current / "en/cask/water/index.html").read_text())
        with self.assertRaises(FileExistsError):
            self.render("second")

    def test_empty_tap(self):
        site = self.render()
        self.assertIn("No packages yet", (site / "en/index.html").read_text())
        self.brew_calls.assert_not_called()

    def test_bounded_brew_calls(self):
        for i in range(catalog.BATCH_SIZE + 1):
            self.add(f"Formula/tool-{i}.rb")
        self.assertEqual(len(catalog.collect(self.root)), catalog.BATCH_SIZE + 1)
        self.assertEqual(self.brew_calls.call_count, 2)

    def test_untrusted_html_and_url_are_never_injected(self):
        self.add("Casks/paint.rb", homepage="javascript:alert(1)", name=["<i>Paint</i>"],
                 caveats="</p><script>bad()</script>")
        html = (self.render() / "cask/paint/index.html").read_text()
        self.assertNotIn("javascript:", html)
        self.assertNotIn("<script>bad", html)
        self.assertIn("&lt;i&gt;Paint&lt;/i&gt;", html)
        self.assertIn("&lt;script&gt;bad", html)

    def test_missing_or_wrong_brew_metadata_stops_build(self):
        row = self.add("Formula/sky.rb")
        with patch.dict(row, tap="other/tap"), self.assertRaises(ValueError):
            self.render()
        with patch.dict(row, ruby_source_checksum={"sha256": "mismatch"}), self.assertRaises(ValueError):
            self.render()
        with patch.object(catalog.subprocess, "check_output", return_value=b'{"formulae":[]}'):
            with self.assertRaises(ValueError):
                self.render()
        self.assertFalse((self.root / "out").exists())

    def test_ambiguous_and_unsafe_files_are_rejected(self):
        self.add("Formula/hello.rb")
        self.add("Formula/h/hello.rb")
        self.add("Casks/evil;command.rb")
        for kind in catalog.TYPES:
            with self.assertRaises(ValueError):
                catalog.discover(self.root, kind)

    def test_github_release_date_matches_exact_tag_and_is_shared(self):
        url = "https://github.com/example/project/releases/download/v1.2.3/Example.zip"
        self.add("Casks/first.rb", url=url)
        self.add("Casks/second.rb", url=url)
        self.add("Formula/another.rb")
        items = catalog.collect(self.root)
        release = {"tag_name": "v1.2.3", "draft": False, "published_at": "2026-05-10T12:00:00Z"}
        with patch.object(catalog, "metadata", return_value=release) as api:
            result = catalog.release_dates(items)
            self.assertEqual(result, {("example/project", "v1.2.3"): "2026-05-10"})
            self.assertEqual(api.call_count, 1)
            self.assertEqual(api.call_args.args[0], "https://api.github.com/repos/example/project/releases/tags/v1.2.3")
            release["tag_name"] = "v1.2.4"
            self.assertEqual(catalog.release_date("example/project", "v1.2.3"), "")

    def test_requirements_and_archives(self):
        self.add("Casks/sky.rb", depends_on={"macos": {">=": ["14"]}, "arch": [{"type": "arm"}]})
        self.add("Formula/star.rb", requirements=[{"name": "linux"}],
                 urls={"stable": {"url": "https://github.com/example/star/archive/refs/tags/2.4.0.tar.gz"}})
        sky, star = catalog.collect(self.root)
        self.assertEqual(sky.requirements, ("macOS ≥ 14", "Apple silicon"))
        self.assertEqual(star.requirements, ("Linux",))
        self.assertEqual((star.project, star.tag), ("example/star", "2.4.0"))

    def test_disabled_and_head_only(self):
        self.add("Casks/old.rb", disabled=True)
        self.add("Formula/edge.rb", versions={"stable": None, "head": "HEAD"})
        site = self.render()
        self.assertNotIn("brew install --cask", (site / "cask/old/index.html").read_text())
        self.assertIn("brew install --formula --HEAD", (site / "formula/edge/index.html").read_text())


if __name__ == "__main__":
    unittest.main()
