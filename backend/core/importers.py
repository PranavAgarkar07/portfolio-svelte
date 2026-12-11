"""Simple, idempotent importers for projects, certifications, blog posts, and resume."""

import base64
import datetime
import json
import re
import subprocess
from io import BytesIO
from pathlib import Path
from typing import Any

from django.core.files.base import ContentFile
from django.core.files.images import ImageFile
from django.core.management.base import CommandError
from django.utils.text import slugify
from wagtail.documents import get_document_model
from wagtail.images import get_image_model
from wagtail.models import Page, Site

from core.models import ResumeSettings
from portfolio.models import (
    BlogIndexPage,
    BlogPostPage,
    CertificationPage,
    CertificationsIndexPage,
    ProjectGalleryImage,
    ProjectPage,
    ProjectsIndexPage,
)

Image = get_image_model()
Document = get_document_model()

CERT_CATEGORY_LABELS = {
    "01_Internships": "Internships",
    "02_Certifications": "Certifications",
    "03_Trainings_and_Courses": "Trainings & Courses",
    "04_Events_and_Participation": "Events & Participation",
    "05_Datacamp": "DataCamp",
    "06_MongoDB": "MongoDB",
}

IMAGE_LINE_RE = re.compile(r"^!\[(?P<alt>[^\]]*)\]\((?P<path>[^)\s]+)\)\s*$")
CODE_FENCE_RE = re.compile(r"^```(?P<lang>[a-zA-Z0-9_+-]*)\s*$")


def _safe_repo_path(repo_root: Path, rel_path: str) -> Path:
    cleaned = rel_path.lstrip("/")
    resolved = (repo_root / cleaned).resolve()
    root_resolved = repo_root.resolve()
    if not resolved.is_relative_to(root_resolved):
        raise CommandError(f"Asset path escapes repo root: {rel_path}")
    if not resolved.exists():
        raise CommandError(f"Required asset file not found: {resolved}")
    return resolved


def load_projects_from_ts(repo_root: Path) -> list[dict[str, Any]]:
    """Extract portfolioData.projects from src/lib/data.ts using Node ESM evaluation."""
    data_ts = _safe_repo_path(repo_root, "src/lib/data.ts")
    ts_source = data_ts.read_text(encoding="utf-8")
    js_source = re.sub(
        r'^import\s+avatar\s+from\s+["\'][^"\']+["\'];?\s*$',
        'const avatar = "";',
        ts_source,
        flags=re.MULTILINE,
    )
    encoded = base64.b64encode(js_source.encode("utf-8")).decode("ascii")
    script = (
        f'const mod = await import("data:text/javascript;base64,{encoded}");'
        "process.stdout.write(JSON.stringify(mod.portfolioData.projects));"
    )
    proc = subprocess.run(
        ["node", "--input-type=module", "-e", script],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise CommandError(f"Failed to parse src/lib/data.ts: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def load_cert_records(repo_root: Path) -> list[dict[str, Any]]:
    """Load certificate metadata matching scripts/build-content.js."""
    certs_dir = repo_root / "content" / "certs"
    if not certs_dir.exists():
        return []

    records: list[dict[str, Any]] = []
    order = 0
    for category_dir in sorted(p for p in certs_dir.iterdir() if p.is_dir()):
        category = category_dir.name
        bundle_path = category_dir / "_bundle.json"
        bundle = json.loads(bundle_path.read_text(encoding="utf-8")) if bundle_path.exists() else None
        bundle_id = str(bundle.get("id") or category) if bundle else ""
        bundle_label = (
            str(bundle.get("label") or CERT_CATEGORY_LABELS.get(category, category))
            if bundle
            else ""
        )
        bundle_master_file = str(bundle.get("master") or "") if bundle else ""

        rank_prefix = category.split("_", 1)[0]
        category_rank = int(rank_prefix) if rank_prefix.isdigit() else 99
        category_label = CERT_CATEGORY_LABELS.get(category, category)

        for json_file in sorted(
            p for p in category_dir.iterdir() if p.suffix == ".json" and not p.name.startswith("_")
        ):
            order += 1
            raw = json.loads(json_file.read_text(encoding="utf-8"))
            filename = raw.get("file", "")
            ext = Path(filename).suffix.lstrip(".").lower()
            kind = "pdf" if ext == "pdf" else "image"
            file_rel = f"static/certs/{category}/{filename}" if filename else ""
            if kind == "pdf" and filename:
                stem = filename[: -(len(ext) + 1)]
                thumb_rel = f"static/certs/thumbs/{stem}.jpg"
            else:
                thumb_rel = file_rel

            records.append(
                {
                    "slug": slugify(f"{category}-{json_file.stem}")[:255],
                    "title": raw.get("title", ""),
                    "issuer": raw.get("issuer", ""),
                    "date": str(raw.get("date", "")),
                    "category": category,
                    "category_label": category_label,
                    "category_rank": category_rank,
                    "kind": kind,
                    "file_rel": file_rel,
                    "thumb_rel": thumb_rel,
                    "note": raw.get("note", ""),
                    "credential_url": raw.get("credential_url", ""),
                    "tags": raw.get("tags", []),
                    "is_verified": bool(raw.get("is_verified", False)),
                    "display_order": order,
                    "bundle_id": bundle_id,
                    "bundle_label": bundle_label,
                    "bundle_master": bool(bundle and filename == bundle_master_file),
                }
            )
    return records


def parse_blog_post(md_text: str) -> tuple[dict[str, Any], list[tuple[str, Any]]]:
    """Parse frontmatter and split body into markdown, code, and image blocks."""
    match = re.match(r"^---\s*\n([\s\S]*?)\n---\s*\n([\s\S]*)$", md_text)
    if not match:
        return {}, [("markdown", md_text.strip())] if md_text.strip() else []

    fm_raw, body = match.group(1), match.group(2)
    fm: dict[str, Any] = {}
    for line in fm_raw.splitlines():
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if (val.startswith('"') and val.endswith('"')) or (
            val.startswith("'") and val.endswith("'")
        ):
            val = val[1:-1]
        fm[key] = val

    tags_val = fm.get("tags", "")
    if isinstance(tags_val, str):
        if tags_val.startswith("[") and tags_val.endswith("]"):
            fm["tags"] = json.loads(tags_val)
        else:
            fm["tags"] = [t.strip() for t in tags_val.split(",") if t.strip()]

    blocks_out: list[tuple[str, Any]] = []
    md_buf: list[str] = []
    in_code = False
    code_lang = "text"
    code_buf: list[str] = []

    def flush_md() -> None:
        text = "\n".join(md_buf).strip()
        if text:
            blocks_out.append(("markdown", text))
        md_buf.clear()

    for line in body.splitlines():
        if in_code:
            if line.strip() == "```":
                blocks_out.append(
                    ("code", {"language": code_lang or "text", "code": "\n".join(code_buf), "caption": ""})
                )
                code_buf.clear()
                in_code = False
            else:
                code_buf.append(line)
            continue

        fence = CODE_FENCE_RE.match(line.strip())
        if fence:
            flush_md()
            in_code = True
            code_lang = fence.group("lang") or "text"
            continue

        img = IMAGE_LINE_RE.match(line.strip())
        if img:
            flush_md()
            blocks_out.append(("image", {"alt": img.group("alt"), "path": img.group("path")}))
            continue

        md_buf.append(line)

    if in_code and code_buf:
        blocks_out.append(("code", {"language": code_lang or "text", "code": "\n".join(code_buf), "caption": ""}))
    flush_md()
    return fm, blocks_out


def upsert_image_asset(
    asset_key: str, file_path: Path, alt_text: str = "", reupload: bool = False
) -> Image:
    """Get or create a Wagtail Image by deterministic asset_key title."""
    existing = Image.objects.filter(title=asset_key).first()
    if existing:
        if not reupload:
            return existing
        existing.renditions.all().delete()
        existing.file = ImageFile(BytesIO(file_path.read_bytes()), name=file_path.name)
        if alt_text and hasattr(existing, "description"):
            existing.description = alt_text
        existing.save()
        return existing

    img = Image(
        title=asset_key,
        file=ImageFile(BytesIO(file_path.read_bytes()), name=file_path.name),
    )
    if alt_text and hasattr(img, "description"):
        img.description = alt_text
    img.save()
    return img


def upsert_document_asset(
    asset_key: str, file_path: Path, reupload: bool = False
) -> Document:
    """Get or create a Wagtail Document by deterministic asset_key title."""
    existing = Document.objects.filter(title=asset_key).first()
    if existing:
        if not reupload:
            return existing
        existing.file.save(file_path.name, ContentFile(file_path.read_bytes()), save=True)
        return existing

    doc = Document(title=asset_key)
    doc.file.save(file_path.name, ContentFile(file_path.read_bytes()), save=True)
    return doc


def _ensure_site_root() -> Page:
    site = Site.objects.filter(is_default_site=True).first()
    if site and site.root_page:
        return site.root_page

    root = Page.get_first_root_node()
    if not root:
        root = Page.add_root(title="Root", slug="root")

    home = root.get_children().first()
    if not home:
        home = Page(title="Home", slug="home")
        root.add_child(instance=home)
        home.save_revision().publish()

    if not site:
        Site.objects.create(
            hostname="api.agarkar.tech",
            port=80,
            site_name="Pranav Agarkar Portfolio",
            root_page=home,
            is_default_site=True,
        )
    else:
        site.root_page = home
        site.save()
    return home


def _ensure_index_page(parent: Page, model_cls, title: str, slug: str):
    existing = model_cls.objects.child_of(parent).filter(slug=slug).first()
    if existing:
        return existing
    page = model_cls(title=title, slug=slug)
    parent.add_child(instance=page)
    page.save_revision().publish()
    return page


def run_portfolio_import(repo_root: Path, reupload: bool = False) -> dict[str, int]:
    """Idempotently seed Projects, Certifications, Blog posts, and ResumeSettings."""
    repo_root = repo_root.resolve()
    home = _ensure_site_root()
    projects_idx = _ensure_index_page(home, ProjectsIndexPage, "Projects", "projects")
    certs_idx = _ensure_index_page(home, CertificationsIndexPage, "Certifications", "certifications")
    blog_idx = _ensure_index_page(home, BlogIndexPage, "Blog", "blog")

    counts = {"projects": 0, "certifications": 0, "blog_posts": 0, "resume_updated": 0}

    # 1. Projects
    for idx, proj in enumerate(load_projects_from_ts(repo_root), start=1):
        links = proj.get("links", [])
        live_link = next((l for l in links if "github.com" not in l.get("url", "")), None)
        repo_link = next((l for l in links if "github.com" in l.get("url", "")), None)
        slug = slugify(proj["name"])

        defaults = {
            "title": proj["name"],
            "description": proj.get("description", ""),
            "featured": bool(proj.get("featured", False)),
            "series_tag": proj.get("seriesTag", ""),
            "github_stars_seed": int(proj.get("githubStars", 0) or 0),
            "is_live": bool(proj.get("isLive", False)),
            "live_url": live_link["url"] if live_link else "",
            "live_label": live_link["label"] if live_link else "Website",
            "repo_url": repo_link["url"] if repo_link else "",
            "display_order": idx,
            "details": [
                ("link", {"label": l["label"], "url": l["url"], "icon": l.get("icon", "")})
                for l in links
            ],
        }
        page = ProjectPage.objects.child_of(projects_idx).filter(slug=slug).first()
        if page:
            for field, val in defaults.items():
                setattr(page, field, val)
        else:
            page = ProjectPage(slug=slug, **defaults)
            projects_idx.add_child(instance=page)

        page.tags.set(proj.get("tags", []))
        page.gallery_images.clear()
        for sort_idx, img_item in enumerate(proj.get("images", [])):
            img_path = _safe_repo_path(repo_root, f"static/{img_item['src']}")
            img_obj = upsert_image_asset(
                img_item["src"],
                img_path,
                img_item.get("alt", ""),
                reupload=reupload,
            )
            page.gallery_images.add(
                ProjectGalleryImage(
                    sort_order=sort_idx,
                    image=img_obj,
                    alt=img_item.get("alt", ""),
                )
            )
        page.save_revision().publish()
        counts["projects"] += 1

    # 2. Certifications
    for cert in load_cert_records(repo_root):
        doc_obj = None
        if cert["kind"] == "pdf" and cert["file_rel"]:
            pdf_path = _safe_repo_path(repo_root, cert["file_rel"])
            doc_obj = upsert_document_asset(
                cert["file_rel"].removeprefix("static/"),
                pdf_path,
                reupload=reupload,
            )

        thumb_obj = None
        if cert["thumb_rel"]:
            thumb_path = _safe_repo_path(repo_root, cert["thumb_rel"])
            thumb_obj = upsert_image_asset(
                cert["thumb_rel"].removeprefix("static/"),
                thumb_path,
                cert["title"],
                reupload=reupload,
            )

        details_blocks = []
        if cert["note"]:
            details_blocks.append(("evidence", {"label": "Note", "value": cert["note"][:255]}))

        defaults = {
            "title": cert["title"],
            "issuer": cert["issuer"],
            "date": cert["date"],
            "category": cert["category"],
            "category_label": cert["category_label"],
            "category_rank": cert["category_rank"],
            "kind": cert["kind"],
            "document": doc_obj,
            "thumbnail": thumb_obj,
            "note": cert["note"],
            "credential_url": cert["credential_url"],
            "is_verified": cert["is_verified"],
            "display_order": cert["display_order"],
            "bundle_id": cert["bundle_id"],
            "bundle_label": cert["bundle_label"],
            "bundle_master": cert["bundle_master"],
            "details": details_blocks,
        }
        page = CertificationPage.objects.child_of(certs_idx).filter(slug=cert["slug"]).first()
        if page:
            for field, val in defaults.items():
                setattr(page, field, val)
        else:
            page = CertificationPage(slug=cert["slug"], **defaults)
            certs_idx.add_child(instance=page)

        page.tags.set(cert["tags"])
        page.save_revision().publish()
        counts["certifications"] += 1

    # 3. Blog posts
    blog_dir = repo_root / "content" / "blog"
    if blog_dir.exists():
        for md_file in sorted(blog_dir.glob("*.md")):
            fm, raw_blocks = parse_blog_post(md_file.read_text(encoding="utf-8"))
            slug = fm.get("slug") or slugify(md_file.stem)
            cover_obj = None
            if fm.get("cover"):
                cover_rel = fm["cover"].lstrip("/")
                cover_path = _safe_repo_path(repo_root, f"static/{cover_rel}")
                cover_obj = upsert_image_asset(
                    cover_rel, cover_path, fm.get("title", slug), reupload=reupload
                )

            stream_blocks: list[tuple[str, Any]] = []
            for block_type, val in raw_blocks:
                if block_type == "image":
                    img_rel = val["path"].lstrip("/")
                    img_path = _safe_repo_path(repo_root, f"static/{img_rel}")
                    img_obj = upsert_image_asset(
                        img_rel, img_path, val.get("alt", ""), reupload=reupload
                    )
                    stream_blocks.append(("image", img_obj))
                else:
                    stream_blocks.append((block_type, val))

            pub_date = None
            if fm.get("date"):
                pub_date = datetime.date.fromisoformat(str(fm["date"]))

            defaults = {
                "title": fm.get("title", slug),
                "excerpt": fm.get("summary", ""),
                "author_name": fm.get("author", ""),
                "cover_image": cover_obj,
                "published_date": pub_date,
                "body": stream_blocks,
            }
            page = BlogPostPage.objects.child_of(blog_idx).filter(slug=slug).first()
            if page:
                for field, val in defaults.items():
                    setattr(page, field, val)
            else:
                page = BlogPostPage(slug=slug, **defaults)
                blog_idx.add_child(instance=page)

            page.tags.set(fm.get("tags", []))
            rev = page.save_revision()
            if str(fm.get("published", "true")).lower() != "false":
                rev.publish()
            counts["blog_posts"] += 1

    # 4. Active resume PDF
    resume_path = _safe_repo_path(repo_root, "static/Pranav_Agarkar_Resume.pdf")
    resume_doc = upsert_document_asset("Pranav_Agarkar_Resume.pdf", resume_path, reupload=reupload)
    resume_settings, _ = ResumeSettings.objects.get_or_create(pk=1)
    resume_settings.active_resume = resume_doc
    resume_settings.save()
    counts["resume_updated"] = 1

    return counts
