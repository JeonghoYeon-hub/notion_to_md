"""
Notion to Markdown downloader
Requirements: pip install notion-client python-dotenv
"""

import os
import re
import json
from pathlib import Path
from datetime import datetime
from notion_client import Client
from dotenv import load_dotenv

load_dotenv()

notion = Client(auth=os.environ["NOTION_TOKEN"])
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", "notes"))
_download_count = 0


def sanitize_filename(name: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "_", name).strip()


def rich_text_to_md(rich_texts: list) -> str:
    result = ""
    for rt in rich_texts:
        text = rt.get("plain_text", "")
        annotations = rt.get("annotations", {})
        href = rt.get("href")

        if annotations.get("code"):
            text = f"`{text}`"
        if annotations.get("bold"):
            text = f"**{text}**"
        if annotations.get("italic"):
            text = f"*{text}*"
        if annotations.get("strikethrough"):
            text = f"~~{text}~~"
        if href:
            text = f"[{text}]({href})"

        result += text
    return result


def block_to_md(block: dict, indent: int = 0) -> str:
    btype = block.get("type")
    data = block.get(btype, {})
    prefix = "  " * indent
    lines = []

    if btype == "paragraph":
        text = rich_text_to_md(data.get("rich_text", []))
        lines.append(f"{prefix}{text}" if text else "")

    elif btype in ("heading_1", "heading_2", "heading_3"):
        level = {"heading_1": 1, "heading_2": 2, "heading_3": 3}[btype]
        text = rich_text_to_md(data.get("rich_text", []))
        lines.append(f"{'#' * level} {text}")

    elif btype == "bulleted_list_item":
        text = rich_text_to_md(data.get("rich_text", []))
        lines.append(f"{prefix}- {text}")

    elif btype == "numbered_list_item":
        text = rich_text_to_md(data.get("rich_text", []))
        lines.append(f"{prefix}1. {text}")

    elif btype == "to_do":
        text = rich_text_to_md(data.get("rich_text", []))
        checked = "x" if data.get("checked") else " "
        lines.append(f"{prefix}- [{checked}] {text}")

    elif btype == "toggle":
        text = rich_text_to_md(data.get("rich_text", []))
        lines.append(f"{prefix}<details><summary>{text}</summary>")
        lines.append(f"{prefix}</details>")

    elif btype == "code":
        text = rich_text_to_md(data.get("rich_text", []))
        lang = data.get("language", "")
        lines.append(f"```{lang}\n{text}\n```")

    elif btype == "quote":
        text = rich_text_to_md(data.get("rich_text", []))
        lines.append(f"{prefix}> {text}")

    elif btype == "callout":
        text = rich_text_to_md(data.get("rich_text", []))
        icon = data.get("icon", {})
        emoji = icon.get("emoji", "") if icon else ""
        lines.append(f"{prefix}> {emoji} {text}")

    elif btype == "divider":
        lines.append("---")

    elif btype == "image":
        image = data
        url = image.get("external", {}).get("url") or image.get("file", {}).get("url", "")
        caption = rich_text_to_md(image.get("caption", []))
        alt = caption or "image"
        lines.append(f"![{alt}]({url})")

    elif btype == "bookmark":
        url = data.get("url", "")
        caption = rich_text_to_md(data.get("caption", []))
        label = caption or url
        lines.append(f"[{label}]({url})")

    elif btype == "table_of_contents":
        lines.append("<!-- table of contents -->")

    elif btype == "child_page":
        title = data.get("title", "")
        lines.append(f"[{title}](./{sanitize_filename(title)}.md)")

    return "\n".join(lines)


def get_all_blocks(block_id: str) -> list:
    blocks = []
    cursor = None
    while True:
        kwargs = {"block_id": block_id, "page_size": 100}
        if cursor:
            kwargs["start_cursor"] = cursor
        response = notion.blocks.children.list(**kwargs)
        blocks.extend(response["results"])
        if not response.get("has_more"):
            break
        cursor = response["next_cursor"]
    return blocks


def blocks_to_md(blocks: list, indent: int = 0, output_dir: Path = None) -> str:
    parts = []
    for block in blocks:
        btype = block.get("type")

        # child_page는 별도 파일로 저장하고 링크만 남김
        if btype == "child_page" and output_dir is not None:
            title = block.get("child_page", {}).get("title", "Untitled")
            download_page(block["id"], output_dir)
            parts.append(f"[{title}](./{sanitize_filename(title)}.md)")
            continue

        md = block_to_md(block, indent)
        if md:
            parts.append(md)

        if block.get("has_children") and btype != "child_page":
            try:
                children = get_all_blocks(block["id"])
                child_md = blocks_to_md(children, indent + 1, output_dir)
                if child_md:
                    parts.append(child_md)
            except Exception as e:
                print(f"  [skip] block {block['id']} ({btype}): {e}")

    return "\n\n".join(parts)


def get_page_title(page: dict) -> str:
    props = page.get("properties", {})
    for prop in props.values():
        if prop.get("type") == "title":
            return rich_text_to_md(prop.get("title", [])) or "Untitled"
    return "Untitled"


def download_page(page_id: str, output_dir: Path):
    global _download_count
    page = notion.pages.retrieve(page_id=page_id)
    title = get_page_title(page)
    filename = sanitize_filename(title) + ".md"
    filepath = output_dir / filename

    if filepath.exists():
        print(f"  [skip] Already exists: {filepath}")
        return title

    try:
        blocks = get_all_blocks(page_id)
    except Exception as e:
        print(f"  [skip] page {page_id}: {e}")
        return title
    body = blocks_to_md(blocks, output_dir=output_dir)

    last_edited = page.get("last_edited_time", "")
    frontmatter = f"""---
title: "{title}"
notion_id: "{page_id}"
last_edited: "{last_edited}"
downloaded_at: "{datetime.now().isoformat()}"
---

"""
    filepath.write_text(frontmatter + body, encoding="utf-8")
    _download_count += 1
    print(f"  [{_download_count}] Saved: {filepath}")
    return title


def download_database(database_id: str, output_dir: Path, flat: bool = False):
    db = notion.databases.retrieve(database_id=database_id)
    db_title = rich_text_to_md(db.get("title", [])) or "Database"
    save_dir = output_dir if flat else output_dir / sanitize_filename(db_title)
    save_dir.mkdir(parents=True, exist_ok=True)
    print(f"Database: {db_title} -> {save_dir}")

    cursor = None
    count = 0
    while True:
        kwargs = {"database_id": database_id, "page_size": 100}
        if cursor:
            kwargs["start_cursor"] = cursor
        response = notion.databases.query(**kwargs)
        for page in response["results"]:
            download_page(page["id"], save_dir)
            count += 1
        if not response.get("has_more"):
            break
        cursor = response["next_cursor"]

    print(f"  {count} pages from this database")


def search_all() -> list:
    results = []
    cursor = None
    while True:
        kwargs = {"page_size": 100}
        if cursor:
            kwargs["start_cursor"] = cursor
        response = notion.search(**kwargs)
        results.extend(response["results"])
        if not response.get("has_more"):
            break
        cursor = response["next_cursor"]
    return results


def download_all(output_dir: Path, flat: bool = False):
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Output directory: {output_dir.resolve()}\n")

    all_items = search_all()
    databases = [r for r in all_items if r["object"] == "database"]
    pages = [r for r in all_items if r["object"] == "page"]

    db_page_ids = set()
    for db in databases:
        download_database(db["id"], output_dir, flat=flat)
        cursor = None
        while True:
            kwargs = {"database_id": db["id"], "page_size": 100}
            if cursor:
                kwargs["start_cursor"] = cursor
            res = notion.databases.query(**kwargs)
            for p in res["results"]:
                db_page_ids.add(p["id"].replace("-", ""))
            if not res.get("has_more"):
                break
            cursor = res["next_cursor"]

    print("\nTop-level pages:")
    for page in pages:
        pid = page["id"].replace("-", "")
        if pid not in db_page_ids:
            download_page(page["id"], output_dir)

    print(f"\nDone. Total {_download_count} files downloaded.")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Download Notion pages as Markdown")
    parser.add_argument("--page", help="Single page ID to download")
    parser.add_argument("--database", help="Database ID to download")
    parser.add_argument("--all", action="store_true", help="Download all accessible content")
    parser.add_argument("--flat", action="store_true", help="Save all files in one directory (no database subfolders)")
    parser.add_argument("--output", default="notes", help="Output directory (default: notes)")
    args = parser.parse_args()

    out = Path(args.output)

    if args.page:
        out.mkdir(parents=True, exist_ok=True)
        download_page(args.page, out)
        print(f"\nDone. Total {_download_count} files downloaded.")
    elif args.database:
        download_database(args.database, out, flat=args.flat)
        print(f"\nDone. Total {_download_count} files downloaded.")
    elif args.all:
        download_all(out, flat=args.flat)
    else:
        parser.print_help()
