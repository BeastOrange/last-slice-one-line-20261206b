"""Deterministic make.fun entry for Last Slice, One Line."""

import os
import sys
import tempfile

LINE = (
    "They inhaled seven slices and shut the pizza box on me out of politeness;"
    " now the 2 a.m. fridge light spotlights the hypocrite."
)


def main() -> int:
    """Write the single-line entry atomically to MAKEFUN_OUTPUT_DIR/entry.txt."""
    if not (1 <= len(LINE) <= 140) or "\n" in LINE or "\r" in LINE:
        raise ValueError(f"Entry must be a single line of 1..140 chars, got {len(LINE)}")

    payload = LINE.encode("utf-8")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output") or "/output"
    dest_path = os.path.join(output_dir, "entry.txt")

    tmp_path = None
    try:
        os.makedirs(output_dir, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="wb",
            dir=output_dir,
            prefix=".entry.",
            suffix=".tmp",
            delete=False,
        ) as tmp_file:
            tmp_path = tmp_file.name
            tmp_file.write(payload)
            tmp_file.flush()
            os.fsync(tmp_file.fileno())

        os.replace(tmp_path, dest_path)
        tmp_path = None
        os.chmod(dest_path, 0o644)
    except OSError as exc:
        print(f"Failed to write {dest_path}: {exc}", file=sys.stderr)
        return 1
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.unlink(tmp_path)
            except OSError:
                pass

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
