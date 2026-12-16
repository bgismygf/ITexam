"""準備 MkDocs 網站的原始檔。

做的事（原始教材不會被修改）：
1. 把要放上網站的內容複製到 _site_src/
2. 沒有 README.md 的資料夾，自動產生 index.md（列出底下的子資料夾和檔案）
3. 「連到資料夾」的連結（例如 [x](<資料夾/>)），改成連到該資料夾的 README.md 或 index.md
4. 依固定順序產生左側目錄，寫出 mkdocs.gen.yml（繼承 mkdocs.yml）

用法（在 repo 根目錄）：
    python tools/site/prepare.py
    mkdocs build -f mkdocs.gen.yml     # 或 mkdocs serve -f mkdocs.gen.yml 本機預覽
"""

import json
import os
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[2]
GITHUB = "https://github.com/bgismygf/ITexam"
SRC = ROOT / "_site_src"
GEN_CONFIG = ROOT / "mkdocs.gen.yml"

# 網站首頁用 repo 根目錄的 README.md
HOME = "README.md"

# 左側目錄的頂層順序：(路徑, 目錄上顯示的名稱)
TOP_LEVEL = [
    ("國營考試_讀書規劃.md", None),
    ("SQL", "SQL 資料庫"),
    ("資訊管理", "資訊管理"),
    ("網路概論", "網路概論"),
    ("考古題", "考古題"),
    ("考古題出題方式整理.md", None),
    ("考古題_PDF", "考古題 PDF"),
]

# 不放上網站的檔案或資料夾名稱
SKIP_NAMES = {".git", ".github", "__pycache__", ".DS_Store"}

# 不放進左側目錄的資料夾（檔案仍然會複製，連結可以用）
NAV_SKIP_DIRS = {"data"}

# 這些資料夾的子資料夾，在左側目錄只放「首頁（檔案清單）」，不展開每個檔案。
# 考古題有幾百份，全部放進目錄會讓每一頁的 HTML 變得很大；
# 個別檔案仍然會產生網頁，可以從清單點進去，也搜得到。
NAV_COLLAPSE_CHILDREN = {"考古題", "考古題_PDF"}

# 單元資料夾中排在最後的檔案
LAST_FILES = ["記憶題.md"]
# 資料夾中排在最前面的檔案（README 之後）
FIRST_FILES = ["課綱.md"]

LINK_RE = re.compile(r"(\]\()(<[^>]*>|[^)\s]+)(\))")


def natural_key(name: str):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]


def copy_sources():
    if SRC.exists():
        shutil.rmtree(SRC)
    SRC.mkdir()
    shutil.copy2(ROOT / HOME, SRC / "index.md")
    for rel, _ in TOP_LEVEL:
        src = ROOT / rel
        dst = SRC / rel
        if src.is_dir():
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*SKIP_NAMES))
        else:
            shutil.copy2(src, dst)


def index_file(d: Path):
    """資料夾的首頁檔：README.md 或 index.md（沒有就回傳 None）"""
    for name in ("README.md", "index.md"):
        if (d / name).is_file():
            return d / name
    return None


def page_title(md: Path) -> str:
    try:
        for line in md.read_text(encoding="utf-8").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    except UnicodeDecodeError:
        pass
    return md.stem


def generate_indexes():
    """替沒有 README.md／index.md 的資料夾產生 index.md"""
    dirs = sorted((p for p in SRC.rglob("*") if p.is_dir()), key=lambda p: len(p.parts), reverse=True)
    for d in dirs:
        if index_file(d):
            continue
        subdirs = sorted((p for p in d.iterdir() if p.is_dir()), key=lambda p: natural_key(p.name))
        files = sorted((p for p in d.iterdir() if p.is_file()), key=lambda p: natural_key(p.name))
        lines = [f"# {d.name}", ""]
        rel_parent = d.relative_to(SRC).as_posix()
        lines.append(f"> 這一頁是自動產生的檔案清單（`{rel_parent}/`）。")
        lines.append("")
        if subdirs:
            lines += ["## 資料夾", ""]
            for s in subdirs:
                # 由深到淺處理，子資料夾一定已經有 README.md 或 index.md
                lines.append(f"- [{s.name}](<{s.name}/{index_file(s).name}>)")
            lines.append("")
        if files:
            lines += ["## 檔案", ""]
            for f in files:
                label = page_title(f) if f.suffix == ".md" else f.name
                lines.append(f"- [{label}](<{f.name}>)")
            lines.append("")
        (d / "index.md").write_text("\n".join(lines), encoding="utf-8")


def rewrite_links():
    """把連到資料夾的連結改成連到資料夾的首頁檔；連到網站外檔案的連結改成 GitHub 網址"""
    changed = 0
    for md in SRC.rglob("*.md"):
        text = md.read_text(encoding="utf-8")

        def fix(m):
            nonlocal changed
            target = m.group(2)
            angle = target.startswith("<")
            url = target[1:-1] if angle else target
            if re.match(r"^[a-z][a-z0-9+.-]*:", url, re.I) or url.startswith("#"):
                return m.group(0)
            path, _, frag = url.partition("#")
            if not path:
                return m.group(0)
            resolved = (md.parent / path).resolve()
            # 連到 repo 裡、但沒放上網站的檔案（例如 CLAUDE.md）→ 改連到 GitHub 上的檔案
            if not resolved.exists():
                orig = (ROOT / md.relative_to(SRC).parent / path).resolve()
                if md.name == "index.md" and md.parent == SRC:
                    orig = (ROOT / path).resolve()
                if orig.exists() and ROOT in orig.parents:
                    changed += 1
                    rel = orig.relative_to(ROOT).as_posix()
                    kind = "tree" if orig.is_dir() else "blob"
                    url = f"{GITHUB}/{kind}/main/{quote(rel)}" + (f"#{frag}" if frag else "")
                    return f"{m.group(1)}<{url}>{m.group(3)}"
                return m.group(0)
            if not resolved.is_dir():
                return m.group(0)
            idx = index_file(resolved)
            if not idx:
                return m.group(0)
            new = path.rstrip("/") + "/" + idx.name if path not in (".", "./") else idx.name
            if frag:
                new += "#" + frag
            changed += 1
            return f"{m.group(1)}<{new}>{m.group(3)}"

        new_text = LINK_RE.sub(fix, text)
        if new_text != text:
            md.write_text(new_text, encoding="utf-8")
    return changed


def section_title(d: Path) -> str:
    # 「01_基礎查詢」顯示成「01 基礎查詢」
    return re.sub(r"^(\d+)_", r"\1 ", d.name)


def build_nav_dir(d: Path):
    items = []
    idx = index_file(d)
    if idx:
        items.append(idx.relative_to(SRC).as_posix())
    entries = [p for p in d.iterdir() if p != idx]
    first = [d / n for n in FIRST_FILES if (d / n).is_file()]
    last = [d / n for n in LAST_FILES if (d / n).is_file()]
    middle = [p for p in entries if p not in first and p not in last]
    middle.sort(key=lambda p: natural_key(p.name))
    for p in first + middle + last:
        if p.is_dir():
            if p.name in NAV_SKIP_DIRS:
                continue
            if d.relative_to(SRC).as_posix() in NAV_COLLAPSE_CHILDREN:
                items.append({section_title(p): index_file(p).relative_to(SRC).as_posix()})
                continue
            sub = build_nav_dir(p)
            if sub:
                items.append({section_title(p): sub})
        elif p.suffix == ".md" and d.relative_to(SRC).as_posix() not in NAV_COLLAPSE_CHILDREN:
            items.append(p.relative_to(SRC).as_posix())
    return items


def build_nav():
    nav = [{"首頁": "index.md"}]
    for rel, title in TOP_LEVEL:
        p = SRC / rel
        if p.is_dir():
            nav.append({title: build_nav_dir(p)})
        else:
            nav.append(rel)
    return nav


def main():
    os.chdir(ROOT)
    copy_sources()
    generate_indexes()
    n = rewrite_links()
    nav = build_nav()
    GEN_CONFIG.write_text(
        "# 自動產生，不要手動修改（由 tools/site/prepare.py 產生）\n"
        "INHERIT: mkdocs.yml\n"
        "nav: " + json.dumps(nav, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8",
    )
    pages = sum(1 for _ in SRC.rglob("*.md"))
    print(f"已準備 {SRC.name}/：{pages} 個頁面，改寫 {n} 個連結，寫出 {GEN_CONFIG.name}")


if __name__ == "__main__":
    sys.exit(main())
