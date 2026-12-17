import re
from flow1_ingestion.parse_and_chunk.schemas import CircularChunkDraft

_CLAUSE_HEADING_RE = re.compile(
    r"(?m)^(?:Clause|Section|Article|Para|Paragraph|Annexure|Schedule)\s+[\dA-Za-z.\-()]+[:.\-\s]*.*$"
)


def _split_oversized_block(
    block: str,
    clause_ref: str | None,
    start_offset: int,
    starting_index: int,
    max_chars: int,
    overlap_chars: int,
) -> list[CircularChunkDraft]:
    chunks: list[CircularChunkDraft] = []
    step = max(1, max_chars - overlap_chars)
    pos = 0
    idx = starting_index

    while pos < len(block):
        end = min(pos + max_chars, len(block))
        piece = block[pos:end].strip()
        if piece:
            chunks.append(
                CircularChunkDraft(
                    chunk_index=idx,
                    clause_ref=clause_ref,
                    content=piece,
                    char_start=start_offset + pos,
                    char_end=start_offset + end,
                )
            )
            idx += 1
        if end >= len(block):
            break
        pos += step

    return chunks


def chunk_circular_text(
    text: str,
    *,
    max_chars: int = 1400,
    overlap_chars: int = 200,
) -> list[CircularChunkDraft]:
    cleaned = text.strip()
    if not cleaned:
        return []

    matches = list(_CLAUSE_HEADING_RE.finditer(cleaned))
    if not matches:
        return _split_oversized_block(
            block=cleaned,
            clause_ref=None,
            start_offset=0,
            starting_index=0,
            max_chars=max_chars,
            overlap_chars=overlap_chars,
        )

    drafts: list[CircularChunkDraft] = []
    next_index = 0

    # Any preamble before the first matched clause heading
    preamble = cleaned[: matches[0].start()].strip()
    if preamble:
        preamble_chunks = _split_oversized_block(
            block=preamble,
            clause_ref="Preamble",
            start_offset=0,
            starting_index=next_index,
            max_chars=max_chars,
            overlap_chars=overlap_chars,
        )
        drafts.extend(preamble_chunks)
        next_index += len(preamble_chunks)

    for i, match in enumerate(matches):
        seg_start = match.start()
        seg_end = matches[i + 1].start() if i + 1 < len(matches) else len(cleaned)
        segment = cleaned[seg_start:seg_end].strip()
        if not segment:
            continue

        heading_line = match.group(0).strip()
        clause_ref = heading_line[:120]

        seg_chunks = _split_oversized_block(
            block=segment,
            clause_ref=clause_ref,
            start_offset=seg_start,
            starting_index=next_index,
            max_chars=max_chars,
            overlap_chars=overlap_chars,
        )
        drafts.extend(seg_chunks)
        next_index += len(seg_chunks)

    return drafts