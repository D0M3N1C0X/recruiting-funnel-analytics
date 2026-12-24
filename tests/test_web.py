"""The Interview check in web/: every text in both languages, a complete offline copy, nothing from or to outside."""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "web"
sys.path.insert(0, str(ROOT / "tools"))

import build_site  # noqa: E402

WORDS = (WEB / "text.js").read_text(encoding="utf-8")
PAGE = (WEB / "index.html").read_text(encoding="utf-8")
CODE = [WEB / "app.js", *(WEB / "ws").glob("*.js")]
# the pages that keep their own words and need no offline copy
OTHERS = ("funnel/", "job-search", "job_search", "template_job_search", "sample_job_search")


def dictionary(lang):
    body = WORDS.split(f"\n  {lang}: {{", 1)[1].split("\n  },", 1)[0]
    return dict(re.findall(r'(?:^|[\s,{])(\w+): "((?:[^"\\]|\\.)*)"', body))


def test_the_two_languages_have_the_same_keys_and_figures():
    en, it = dictionary("en"), dictionary("it")
    assert len(en) > 250
    assert set(en) == set(it)
    for k in en:
        assert set(re.findall(r"\{\w+\}", en[k])) == set(re.findall(r"\{\w+\}", it[k])), k


def test_every_key_used_exists_and_every_key_is_used():
    en, code = dictionary("en"), "".join(p.read_text(encoding="utf-8") for p in CODE)
    used = set(re.findall(r'data-i18n="(\w+)"', PAGE))
    used |= {k for a in re.findall(r'data-i18n-attr="([^"]+)"', PAGE) for k in re.findall(r":(\w+)", a)}
    used |= set(re.findall(r'\bt\("(\w+)"', code))
    assert sorted(used - set(en)) == []
    quoted = set(re.findall(r'"(\w+)"', code)) | used | {"women", "men"}
    built = tuple(re.findall(r"\bt\([^()]*?`(\w+)\$\{", code)) + ("l_", "e_", "v_")          # t(`l_${...}`)
    ends = {f"{k}Sub" for k in quoted}
    assert sorted(k for k in en if k not in quoted | ends and not k.startswith(built)) == []


def test_the_offline_copy_holds_every_file(tmp_path):
    listed = set(re.findall(r'"([\w./-]+\.\w+)"', (WEB / "sw.js").read_text(encoding="utf-8")))
    build_site.build(tmp_path / "site")
    tool = tmp_path / "site" / "tool"
    files = {p.relative_to(tool).as_posix() for p in tool.rglob("*.*") if p.is_file() and p.suffix != ".txt"}
    files = {f for f in files if not f.startswith(OTHERS)}
    assert sorted(files - {"sw.js"} - listed) == []
    assert sorted(listed - files) == []


def test_every_link_between_the_pages_leads_somewhere(tmp_path):
    build_site.build(tmp_path / "site")
    for page in ("tool/index.html", "tool/funnel/index.html", "tool/job-search.html"):
        at = tmp_path / "site" / page
        for link in re.findall(r'(?:href|src)="([^"#]+)"', at.read_text(encoding="utf-8")):
            if not link.startswith("http"):
                assert (at.parent / link).exists(), f"{page}: {link}"


def test_nothing_comes_from_or_goes_outside():
    assert re.search(r'(src|href)="https?://(?!github\.com/D0M3N1C0X/)', PAGE) is None
    assert "connect-src 'self'" in PAGE
    for js in WEB.rglob("*.js"):
        text = js.read_text(encoding="utf-8")
        assert re.search(r"fetch\(\s*[\"'`]https?:|sendBeacon|XMLHttpRequest|WebSocket", text) is None, js.name
