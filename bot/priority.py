def color_priority(color_id: str | None) -> str:
    """
    Maps a Google Calendar event's colorId to a TimeCop priority tier.
    """
    if color_id == "11":
        return "Critical"
    elif color_id in ("6", "4"):
        return "Important"
    elif color_id in ("1", "9") or color_id is None:
        return "Normal"
    elif color_id in ("2", "10"):
        return "Recurring"
    elif color_id == "7":
        return "Holiday"
    else:
        raise ValueError(f"Unknown eventColorId: {color_id!r}")