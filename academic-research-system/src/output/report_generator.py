from datetime import datetime
from pathlib import Path


def save_markdown(content: str, output_directory: str, filename: str = "report.md") -> Path:
    directory = Path(output_directory)
    directory.mkdir(parents=True, exist_ok=True)
    requested = Path(filename)
    suffix = requested.suffix or ".md"
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = directory / "{}_{}{}".format(requested.stem, timestamp, suffix)
    counter = 2
    while path.exists():
        path = directory / "{}_{}_{}{}".format(
            requested.stem, timestamp, counter, suffix
        )
        counter += 1
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(content, encoding="utf-8")
    temporary.replace(path)
    return path
