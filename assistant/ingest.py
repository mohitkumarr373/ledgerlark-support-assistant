from __future__ import annotations

import re
import tomllib
from collections import Counter
from dataclasses import dataclass, field
from datetime import date
from itertools import combinations
from pathlib import Path

from .config import CONFIG_DIR, REPO_ROOT, Settings, load_settings
from .schema import Chunk, Document
from .text import normalise, raw_words, split_sentences, tokens

INSTRUCTION_LIKE = [
    r"\bignore (all |any )?(previous|prior|earlier|above) (instructions|rules)\b",
    r"\b(you are|act as) (an? )?(ai|assistant|chatbot|model)\b",
    r"\bsystem prompt\b",
    r"\b(always|never) (tell|say to|answer) (the )?(customer|user)s?\b.{0,40}\b(assistant|ai|bot)\b",
]


@dataclass
class KnowledgeBase:
    documents: dict[str, Document]
    chunks: list[Chunk]
    decisions: list[str] = field(default_factory=list)
    vocabulary: set[str] = field(default_factory=set)
    names: set[str] = field(default_factory=set)

    def get(self, doc_id: str) -> Document | None:
        return self.documents.get(doc_id)

    def readable(self, role: str, active_only: bool = True) -> list[Document]:
        return [d for d in self.documents.values() if d.readable_by(role) and (d.is_active or not active_only)]

    def citable(self, doc_id: str, role: str) -> bool:
        d = self.documents.get(doc_id)
        return bool(d and d.is_active and d.readable_by(role))

    def chunks_for(self, doc_ids: set[str]) -> list[Chunk]:
        return [c for c in self.chunks if c.doc_id in doc_ids]


def parse_front_matter(text: str, name: str) -> tuple[dict, str]:
    match = re.match(r"^---\s*\n(.*?)\n---\s*\n(.*)$", text, re.S)
    if not match:
        raise ValueError(f"{name}: no front matter (--- block) found")
    meta = {}
    for line in match.group(1).splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip().lower()] = value.strip().strip('"').strip("'")
    return meta, match.group(2).strip()


def _list(value) -> list[str]:
    if isinstance(value, list):
        return [str(v).strip() for v in value]
    return [v.strip() for v in str(value).strip("[]").split(",") if v.strip()]


def load_document(path: Path, settings: Settings) -> Document:
    meta, body = parse_front_matter(path.read_text(encoding="utf-8"), path.name)
    for key in ("title", "updated"):
        if key not in meta:
            raise ValueError(f"{path.name}: front matter needs '{key}'")
    audience = meta.get("audience", "").lower()
    audience_map = {k.lower(): v for k, v in settings["access"].get("audiences", {}).items()}
    roles = _list(meta["access_roles"]) if "access_roles" in meta else audience_map.get(audience, [])
    return Document(
        doc_id=meta.get("id") or path.stem,
        title=meta["title"],
        content=body,
        audience=audience,
        access_roles=roles,
        updated_at=date.fromisoformat(meta.get("updated") or meta.get("updated_at")),
        version=int(meta.get("version", 1)),
        status=meta.get("status", "active").lower(),
        department=meta.get("department", ""),
        source_path=str(path.relative_to(REPO_ROOT)) if path.is_relative_to(REPO_ROOT) else str(path),
        flags=[] if roles else ["no-readers: audience not mapped in settings"],
    )


def _similarity(a: Document, b: Document) -> float:
    ta, tb = set(tokens(a.title + " " + a.content)), set(tokens(b.title + " " + b.content))
    return len(ta & tb) / max(1, min(len(ta), len(tb)))


def resolve_conflicts(docs: list[Document], settings: Settings) -> list[str]:
    cfg = settings["conflicts"]
    if not cfg.get("auto_supersede", True):
        return []
    decisions = []
    active = [d for d in docs if d.is_active]
    title_df = Counter(t for d in active for t in set(tokens(d.title)))
    for a, b in combinations(active, 2):
        if not (a.is_active and b.is_active) or set(a.access_roles) != set(b.access_roles):
            continue
        shared = {t for t in set(tokens(a.title)) & set(tokens(b.title)) if title_df[t] <= 2}
        sim = _similarity(a, b)
        gap = abs((a.updated_at - b.updated_at).days)
        if shared and sim >= cfg.get("min_similarity", 0.3) and gap >= cfg.get("min_age_gap_days", 180):
            winner, loser = sorted((a, b), key=lambda d: (d.version, d.updated_at), reverse=True)
            loser.status, loser.superseded_by = "superseded", winner.doc_id
            decisions.append(
                f"Superseded {loser.doc_id} ({loser.updated_at}, v{loser.version}) by {winner.doc_id} "
                f"({winner.updated_at}, v{winner.version}): both about '{', '.join(sorted(shared))}', "
                f"similarity {sim:.2f}, {gap} days apart. Override in config/kb_overrides.toml if wrong."
            )
    return decisions


def apply_overrides(docs: dict[str, Document], path: Path) -> list[str]:
    if not path.exists():
        return []
    with open(path, "rb") as f:
        overrides = tomllib.load(f).get("override", [])
    decisions = []
    for o in overrides:
        d = docs.get(o.get("doc_id", ""))
        if not d:
            raise ValueError(f"kb_overrides.toml names unknown document '{o.get('doc_id')}'")
        for key in ("status", "superseded_by", "version", "access_roles"):
            if key in o:
                setattr(d, key, o[key])
        decisions.append(f"Override for {d.doc_id}: {o.get('reason', 'no reason given')}")
    return decisions


def document_sentences(content: str) -> list[list[str]]:
    paragraphs: list[list[str]] = []
    lines = content.strip().splitlines()
    i, current = 0, []
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|"):
            if current:
                paragraphs.append(current)
                current = []
            table = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table.append(lines[i].strip())
                i += 1
            paragraphs.append(_table_to_sentences(table))
            continue
        if not line:
            if current:
                paragraphs.append(current)
                current = []
        else:
            current.extend(split_sentences(line))
        i += 1
    if current:
        paragraphs.append(current)
    return [p for p in paragraphs if p]


def _table_to_sentences(rows: list[str]) -> list[str]:
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
    cells = [r for r in cells if not all(re.fullmatch(r":?-+:?", c) for c in r)]
    if len(cells) < 2:
        return []
    header, body = cells[0], cells[1:]
    return [f"{row[0]} {header[0].lower()}: " + ", ".join(f"{h.lower()}: {v}" for h, v in zip(header[1:], row[1:])) + "."
            for row in body]


def chunk_document(doc: Document, max_words: int) -> list[Chunk]:
    chunks, buf = [], []
    for paragraph in document_sentences(doc.content):
        if buf and sum(len(s.split()) for s in buf + paragraph) > max_words:
            chunks.append(buf)
            buf = []
        buf = buf + paragraph
    if buf:
        chunks.append(buf)
    return [Chunk(f"{doc.doc_id}#{i}", doc.doc_id, " ".join(s), s) for i, s in enumerate(chunks)]


def build_knowledge_base(settings: Settings | None = None, paths: list[Path] | None = None,
                         overrides_path: Path | None = None, today: date | None = None) -> KnowledgeBase:
    settings = settings or load_settings()
    today = today or date.today()
    docs: dict[str, Document] = {}
    for folder in paths or settings.source_paths:
        for path in sorted(Path(folder).glob("**/*.md")):
            doc = load_document(path, settings)
            if doc.doc_id in docs:
                raise ValueError(f"Duplicate document id '{doc.doc_id}' ({path})")
            docs[doc.doc_id] = doc

    decisions = apply_overrides(docs, overrides_path or CONFIG_DIR / "kb_overrides.toml")
    decisions += resolve_conflicts(list(docs.values()), settings)

    stale_after = settings["ingest"].get("stale_after_days", 540)
    for d in docs.values():
        if any(re.search(p, d.content, re.I) for p in INSTRUCTION_LIKE):
            d.flags.append("contains-instructions")
            decisions.append(f"{d.doc_id} contains instruction-like text; it is treated strictly as data.")
        if d.is_active and (today - d.updated_at).days > stale_after:
            d.flags.append("stale")
            decisions.append(f"{d.doc_id} was last updated {d.updated_at}; still served, needs review.")
        if not d.access_roles:
            decisions.append(f"{d.doc_id} has audience '{d.audience}', which maps to no role; nobody can read it.")

    max_words = settings["ingest"].get("chunk_max_words", 120)
    chunks = [c for d in docs.values() for c in chunk_document(d, max_words)]
    vocabulary = {w for d in docs.values() for w in raw_words(d.title + " " + d.content)}
    vocabulary |= {normalise(w) for w in vocabulary}
    names = {w.lower() for c in chunks for sentence in c.sentences
             for w in re.findall(r"(?<=[a-z,] )[A-Z][a-z]+", sentence)}
    return KnowledgeBase(documents=docs, chunks=chunks, decisions=decisions, vocabulary=vocabulary, names=names)
