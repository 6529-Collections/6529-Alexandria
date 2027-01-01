"""Check the contributor entry points and local Markdown links without network access."""

import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

tracked = set(subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0"))
required = {"README.md", "AGENTS.md", "CONTRIBUTING.md", "SECURITY.md", "LICENSE"}
errors = [f"Missing {path}" for path in sorted(required - tracked)]
root = Path.cwd()
for name in sorted(tracked):
    if not name.endswith(".md"):
        continue
    page = Path(name)
    text = page.read_text(encoding="utf-8")
    if not text.strip():
        errors.append(f"{name} is empty")
    if "\u00e2\u20ac" in text:
        errors.append(f"{name} contains garbled UTF-8 punctuation")
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        url = urlsplit(target)
        if url.scheme or url.netloc or not url.path:
            continue
        path = (page.parent / unquote(url.path)).resolve()
        if not path.is_relative_to(root) or path.relative_to(root).as_posix() not in tracked:
            errors.append(f"{name} links to missing file {target}")
if errors:
    raise SystemExit("\n".join(errors))
