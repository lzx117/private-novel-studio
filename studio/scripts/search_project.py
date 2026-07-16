from __future__ import annotations

import argparse
import math
import re
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from common import read_text, require_project, write_text


CHINESE = re.compile(r"[\u4e00-\u9fff]+")
ASCII_WORD = re.compile(r"[A-Za-z0-9_-]+")


@dataclass
class Chunk:
    source: Path
    text: str
    tokens: Counter[str]


def tokenize(text: str) -> list[str]:
    tokens = [match.group(0).lower() for match in ASCII_WORD.finditer(text)]
    for match in CHINESE.finditer(text):
        value = match.group(0)
        if len(value) == 1:
            tokens.append(value)
        else:
            tokens.extend(value[index : index + 2] for index in range(len(value) - 1))
    return tokens


def split_chunks(path: Path, max_chars: int = 1_200) -> list[Chunk]:
    content = read_text(path)
    blocks = re.split(r"(?=^#{1,4}\s)", content, flags=re.MULTILINE)
    chunks = []
    for block in blocks:
        block = block.strip()
        if not block:
            continue
        for start in range(0, len(block), max_chars):
            text = block[start : start + max_chars]
            chunks.append(Chunk(path, text, Counter(tokenize(text))))
    return chunks


def source_files(project: Path) -> list[Path]:
    patterns = [
        "canon/**/*",
        "state/summaries/*.md",
        "manuscript/approved/*.md",
        "research/*.md",
    ]
    files = []
    for pattern in patterns:
        files.extend(path for path in project.glob(pattern) if path.is_file())
    return sorted(set(files))


def rank(project: Path, query: str, top: int) -> list[tuple[float, Chunk]]:
    chunks = [chunk for path in source_files(project) for chunk in split_chunks(path)]
    query_tokens = Counter(tokenize(query))
    if not chunks or not query_tokens:
        return []
    document_frequency = Counter()
    for chunk in chunks:
        document_frequency.update(chunk.tokens.keys())

    ranked = []
    total = len(chunks)
    for chunk in chunks:
        score = 0.0
        for token, query_count in query_tokens.items():
            frequency = chunk.tokens[token]
            if not frequency:
                continue
            inverse = math.log(1 + (total - document_frequency[token] + 0.5) / (document_frequency[token] + 0.5))
            score += query_count * inverse * frequency / (frequency + 1.5)
        relative = chunk.source.relative_to(project).as_posix()
        if relative.startswith("canon/"):
            score *= 1.35
        elif relative.startswith("state/summaries/"):
            score *= 1.15
        if score > 0:
            ranked.append((score, chunk))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return ranked[:top]


def render(project: Path, query: str, results: list[tuple[float, Chunk]]) -> str:
    lines = [
        "# 检索到的历史片段",
        "",
        f"查询：{query}",
        "",
        "> 检索结果是候选证据，不是 Canon。关键事实必须回查来源文件。",
        "",
    ]
    for index, (score, chunk) in enumerate(results, 1):
        source = chunk.source.relative_to(project).as_posix()
        lines.extend(
            [
                f"## {index}. {source}",
                "",
                f"相关度：{score:.3f}",
                "",
                chunk.text.strip(),
                "",
            ]
        )
    if not results:
        lines.extend(["未找到相关片段。", ""])
    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Search approved novel project material.")
    parser.add_argument("project_root", type=Path)
    parser.add_argument("query")
    parser.add_argument("--top", type=int, default=6)
    parser.add_argument("--write", action="store_true", help="Write retrieval/next-context.md")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    project = args.project_root.resolve()
    try:
        require_project(project)
        if args.top < 1 or args.top > 20:
            raise ValueError("top must be between 1 and 20")
        output = render(project, args.query, rank(project, args.query, args.top))
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 2
    if args.write:
        destination = project / "retrieval" / "next-context.md"
        write_text(destination, output)
        print(f"Wrote retrieval context: {destination}")
    else:
        print(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

