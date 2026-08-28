"""Presentation helpers for the Streamlit webapp."""

STATUS_BADGES = {
    "pending": ":orange[● Pending]",
    "done": ":green[● Done]",
}


def status_badge(status: str) -> str:
    return STATUS_BADGES.get(status, status)


def summarize(todos: list[dict]) -> dict:
    total = len(todos)
    done = sum(1 for todo in todos if todo["status"] == "done")
    return {"total": total, "pending": total - done, "done": done}
