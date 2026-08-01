def {{ function_name }}(path: Path, event: dict[str, Any]) -> None:
    """Append one JSON object followed by a newline."""
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(event, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    with destination.open("a", encoding="utf-8", newline="") as handle:
        handle.write(line + "\n")
        handle.flush()
