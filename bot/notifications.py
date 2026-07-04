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
        lines = [f"{_event_datetime(e)} — {e['summary']}" for e in tier_events]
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
        lines = [f"{_event_datetime(e)} — {e['summary']}" for e in tier_events]
        embed.add_field(
            name=f"{TIER_EMOJI[tier]} {tier}",
            value="\n".join(lines),
            inline=False,
        )

    return embed