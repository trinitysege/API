from collections import Counter

_EVENTS: Counter[str] = Counter()


def record_event(event_name: str) -> None:
    _EVENTS[event_name] += 1


def get_metrics() -> dict[str, int]:
    return dict(sorted(_EVENTS.items()))


def reset_metrics() -> None:
    """Reset in-process counters; intended for isolated automated tests."""
    _EVENTS.clear()
