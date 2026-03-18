import tiktoken


def _count_tokens(text: str, encoding: tiktoken.Encoding) -> int:
    return len(encoding.encode(text))


def budget_diff(
    files: list[tuple[str, str]],
    model: str,
    max_tokens: int,
) -> tuple[str, list[str]]:
    """
    Pack file diffs greedily into the token budget.
    Returns (diff_text, skipped_files).
    Files are either included fully or skipped — no mid-file truncation.
    """
    try:
        encoding = tiktoken.encoding_for_model(model)
    except KeyError:
        encoding = tiktoken.get_encoding("cl100k_base")

    included: list[str] = []
    skipped: list[str] = []
    total = 0

    for path, chunk in files:
        tokens = _count_tokens(chunk, encoding)
        if total + tokens <= max_tokens:
            included.append(chunk)
            total += tokens
        else:
            skipped.append(path)

    parts = included
    if skipped:
        parts = included + [
            "\n⚠️ This commit is too large. The following files were not reviewed:\n"
            + "\n".join(f"- {p}" for p in skipped)
        ]

    return "\n".join(parts), skipped
