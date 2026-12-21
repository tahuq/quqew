"""Thumb check checks for image metadata (python, single file, no dependencies)"""
import sys

THUMB_TAGS = ("ThumbnailOffset", "ThumbnailLength")


def parse_tags(text):
    tags = {}
    for number, line in enumerate(text.splitlines(), 1):
        name, sep, value = line.partition(":")
        if sep:
            tags[name.strip()] = (number, value.strip())
    return tags


def number_of(tags, name):
    try:
        return int(tags[name][1])
    except (KeyError, ValueError):
        return None


def check(text):
    """Return a list of (line, message) for an inconsistent embedded thumbnail."""
    tags = parse_tags(text)
    present = [t for t in THUMB_TAGS if t in tags]
    if not present:
        return []
    findings = []
    if len(present) == 1:
        line = tags[present[0]][0]
        other = [t for t in THUMB_TAGS if t not in tags][0]
        return [(line, f"{present[0]} without {other}")]
    offset, length = number_of(tags, "ThumbnailOffset"), number_of(tags, "ThumbnailLength")
    line = tags["ThumbnailLength"][0]
    if offset is None or length is None or offset < 0 or length <= 0:
        findings.append((line, "thumbnail offset or length is not a positive number"))
    else:
        size = number_of(tags, "FileSize")
        if size is not None and offset + length > size:
            findings.append((line, f"thumbnail ends at byte {offset + length}, past FileSize {size}"))
    return findings


def run(args: list[str]) -> int:
    path = None
    quiet = False
    apply_fixes = False
    for arg in args:
        if arg.startswith("--"):
            print(f"quqew: unknown option {arg}", file=sys.stderr)
            return 2
        path = arg
    if path is None:
        print("usage: quqew [--no-output] [--apply] FILE", file=sys.stderr)
        return 2
    try:
        with open(path, encoding="utf-8") as handle:
            text = handle.read()
    except (OSError, UnicodeDecodeError) as exc:
        print(f"quqew: cannot read {path}: {exc}", file=sys.stderr)
        return 2
    findings = check(text)
    if not quiet:
        for line, message in findings:
            print(f"{path}:{line}: {message}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
