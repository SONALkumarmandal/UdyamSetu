from pathlib import Path
from flow1_ingestion.parse_and_chunk.chunker import chunk_circular_text
from flow1_ingestion.parse_and_chunk.schemas import CircularChunkDraft
from flow1_ingestion.parse_and_chunk.text_extractor import extract_text_from_file


def parse_and_chunk_circular(
    file_path: str | Path,
    *,
    max_chars: int = 1400,
    overlap_chars: int = 200,
) -> list[CircularChunkDraft]:
    extracted_text = extract_text_from_file(file_path)
    return chunk_circular_text(
        extracted_text,
        max_chars=max_chars,
        overlap_chars=overlap_chars,
    )