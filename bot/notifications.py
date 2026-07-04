import datetime

import discord
from bot.priority import color_priority

TIER_EMOJI = {
    "Critical": "🔴",
    "Important": "🟠",
    "Normal": "🔵",
    "Recurring": "🟢",
    "Holiday": "🎉",
}
TIER_ORDER = ["Critical", "Important", "Normal", "Recurring", "Holiday"]

def _event_datetime(event: dict) -> str:
    start = event["start"]
    return start.get("dateTime", start.get("date"))

def _format_event_line(event: dict) -> str:
    start = event["start"]
    if "dateTime" in start:
        dt = datetime.datetime.fromisoformat(start["dateTime"])
        when = f"<t:{int(dt.timestamp())}:F>"
    else:
        dt = datetime.date.fromisoformat(start["date"])
        ts = int(datetime.datetime.combine(dt, datetime.time.min, tzinfo=datetime.timezone.utc).timestamp())
        when = f"<t:{ts}:D>"
    return f"• **{event['summary']}** — {when}"
#Note: For future reference -> Field length limits
def build_weekly_digest(events: list[dict]) -> discord.Embed:
    embed = discord.Embed(title="Weekly digest", color=0x5865F2)

    grouped = {tier: [] for tier in TIER_ORDER}
    for event in events:
        tier = color_priority(event.get("colorId"))
        grouped[tier].append(event)

    for tier in TIER_ORDER:
        tier_events = grouped[tier]
        if not tier_events:
            continue
        lines = [_format_event_line(e) for e in tier_events]
        embed.add_field(
            name=f"{TIER_EMOJI[tier]} {tier}",
            value="\n".join(lines),
            inline=False,
        )

    return embed

def build_monthly_digest(events: list[dict]) -> discord.Embed:
    embed = discord.Embed(title="Monthly digest", color=0x5865F2)

    grouped = {tier: [] for tier in TIER_ORDER}
    for event in events:
        tier = color_priority(event.get("colorId"))
        grouped[tier].append(event)

    for tier in ("Critical", "Important"):
        tier_events = grouped[tier]
        if not tier_events:
            continue
        lines = [_format_event_line(e) for e in tier_events]
        embed.add_field(
            name=f"{TIER_EMOJI[tier]} {tier}",
            value="\n".join(lines),
            inline=False,
        )

    return embed

def build_today_digest(events: list[dict]) -> discord.Embed:
    embed = discord.Embed(title="Today", color=0x5865F2)

    grouped = {tier: [] for tier in TIER_ORDER}
    for event in events:
        tier = color_priority(event.get("colorId"))
        grouped[tier].append(event)

    for tier in ("Critical", "Important", "Normal", "Recurring"):
        tier_events = grouped[tier]
        if not tier_events:
            continue
        lines = [_format_event_line(e) for e in tier_events]
        embed.add_field(
            name=f"{TIER_EMOJI[tier]} {tier}",
            value="\n".join(lines),
            inline=False,
        )

    return embed

def build_escalation_alert(event: dict, days_until: int, tier: str) -> discord.Embed:
    color = 0xED4245 if tier == "Critical" else 0xFFA500
    if days_until == 0:
        countdown = "Today"
    elif days_until == 1:
        countdown = "Tomorrow"
    else:
        countdown = f"In {days_until} days"

    return discord.Embed(
        title=f"{TIER_EMOJI[tier]} {tier} — {countdown}",
        description=_format_event_line(event),
        color=color,
    )