# TimeCop — Discord + Google Calendar Bot

A Discord bot that reads a Google Calendar and sends smart, priority-aware notifications: a weekly rundown, a monthly "most important dates" digest, and escalating reminders as important events approach.

## Working Agreement (read this first, Claude)

**The user is writing all the code themselves.** This is a learning project — act as a guide, not an implementer.

- Do NOT use Write/Edit/Bash to create or modify project files unless the user explicitly asks you to write a file (like this README).
- Give tasks one at a time, point to official documentation, and explain code line-by-line when reviewing what the user wrote — including *why* a line is needed and *where* that convention/requirement comes from (official docs, library source, etc.).
- The user wants to "shadow" how the code gets written, not receive finished code.
- Full plan history and decisions live in `C:\Users\nipot\.claude\plans\eventual-cooking-blum.md` (may not travel with a folder move — this README is the portable source of truth).

## Project Status

Currently on **Task 7: Escalation engine** (see syllabus below).

## Syllabus / Task List

1. ✅ **Project setup** — folder structure, venv, requirements.txt, config files
2. ✅ **Google Calendar OAuth + API wrapper**
3. ✅ **Priority mapping module** (color → tier) — includes a 5th **Holiday** tier (Peacock / `colorId 7`)
4. ✅ **Discord bot skeleton + config loader**
5. ✅ **Weekly/monthly digest embeds**
6. ✅ **Scheduler** (APScheduler jobs)
7. **Escalation engine** ⬅ *current* — scoped down deliberately (see Feature Spec below); more elaborate cascades are being left to the future AI phase instead of hand-rolled rules
8. **Error handling + polish**

See also: [Future Phase — AI Assistant](#future-phase--ai-assistant) below, planned for after Task 8.

## Feature Spec

### 1. Weekly Digest
Sent every **Saturday at 8:00 AM (Asia/Manila)** to a dedicated Discord channel. One embed, all events for the coming week, grouped and color-coded by priority.

### 2. Monthly Important Dates
Sent on the **1st of each month at 9:00 AM (Asia/Manila)**. Shows only CRITICAL and Important events for the whole month.

### 3. Escalating Reminders

Deliberately kept simple for now — the original idea of a multi-step day-count cascade (14/7/5/3/2/1/0 days out) is being left to the future AI assistant phase instead of a hand-rolled rule table.

| Time Until Event | CRITICAL | Important |
|---|---|---|
| 4 weeks before | In weekly digest only | — |
| Final 7 days | Daily standalone alert | — |
| 1 day before | Standalone alert | Standalone alert |
| Day of | Standalone alert | Standalone alert |

### 4. Daily "Today" Digest (planned)
A daily standalone digest of everything happening *today*, across Critical/Important/Normal/Recurring (Holiday intentionally excluded). Separate job from the escalation alerts above.

## Google Calendar Organization System

Priority is driven entirely by **Google Calendar's built-in event colors** — no title tags, no separate calendars, no description metadata. Set the color when creating an event.

| Priority Tier | Calendar Color(s) | `eventColorId` | Discord Embed Color | Habit |
|---|---|---|---|---|
| **CRITICAL** | Tomato | 11 | `#ED4245` (red) | Deadlines, exams, anything unmissable |
| **Important** | Tangerine, Flamingo | 6, 4 | `#FFA500` (orange) | Meetings, appointments that matter |
| **Normal** | Default, Lavender, Blueberry | (none), 1, 9 | `#5865F2` (blurple) | Everyday tasks, low-stakes reminders |
| **Recurring** | Sage, Basil | 2, 10 | `#57F287` (green) | Weekly routines (gym, study group) |

Color ID reference: [Google Calendar API — Colors](https://developers.google.com/calendar/api/v3/reference/colors/get)

## Tech Stack

| Component | Library | Docs |
|---|---|---|
| Discord bot | `discord.py` ≥2.4.0 | https://discordpy.readthedocs.io/ |
| Google Calendar API | `google-api-python-client`, `google-auth-httplib2`, `google-auth-oauthlib` | https://developers.google.com/calendar/api/quickstart/python |
| Scheduler | `APScheduler` (AsyncIOScheduler) | https://apscheduler.readthedocs.io/ |
| Config | `pydantic-settings` (.env) + `pyyaml` (config.yaml) | https://docs.pydantic.dev/latest/concepts/pydantic_settings/ |
| Timezone | `zoneinfo` (stdlib) | — |

## Project Structure

```
TimeCop/
├── bot/
│   ├── __init__.py
│   ├── main.py              # Entry point — starts bot + scheduler
│   ├── config.py             # Loads .env + config.yaml via pydantic-settings
│   ├── calendar_client.py    # Google Calendar API wrapper (list/filter events)
│   ├── notifications.py      # Discord embed builders (weekly, monthly, alerts)
│   ├── scheduler.py          # APScheduler jobs (weekly, monthly, daily escalation)
│   └── priority.py           # Color ID → priority tier mapping
├── config.yaml               # User preferences (schedule, channel, timezone, escalation)
├── .env.example               # Template for secrets (never commit the real .env)
├── .gitignore
├── requirements.txt
└── README.md
```

## Configuration Reference

`.env` (gitignored):
```
DISCORD_TOKEN=
GOOGLE_CREDENTIALS_PATH=./credentials.json
GOOGLE_TOKEN_PATH=./token.json
```

`config.yaml`:
```yaml
discord:
  channel_id: 0

calendar:
  calendar_id: "primary"
  timezone: "Asia/Manila"

schedule:
  weekly_digest:
    day: "saturday"
    time: "08:00"
  monthly_digest:
    day: 1
    time: "09:00"

escalation:
  critical:
    daily_alert_days_before: 7
  important:
    standalone_alert_days: [1, 0]

priority_colors:
  critical: [11]
  important: [6, 4]
  recurring: [2, 10]
  holiday: [7]
```

## Hosting Plan

**Oracle Cloud Always Free tier** (2 ARM VMs, 1GB RAM each, free forever) — chosen over Railway/Fly.io/Google Cloud because it's a real always-on VM with no cold starts and enough headroom for multiple bots later. Deployed as a **systemd service** (auto-restart on crash, starts on boot).

```
# /etc/systemd/system/timecop.service
[Unit]
Description=TimeCop Discord Bot
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/timecop
ExecStart=/home/ubuntu/timecop/venv/bin/python -m bot.main
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

## Google Calendar API Setup (one-time, manual)

1. [Google Cloud Console](https://console.cloud.google.com/) → new project "TimeCop"
2. Enable the **Google Calendar API**
3. Create OAuth 2.0 credentials (Desktop application type)
4. Download as `credentials.json` into project root
5. First run opens a browser for OAuth consent
6. Token saved locally as `token.json` (auto-refreshes)

## Future Phase — AI Assistant

Planned for **after Task 8**, as its own separate phase — not part of the current syllabus.

A conversational AI assistant ("sort of like Jarvis"), living in its **own Discord channel**, separate from the digest/alert notifications above:

- Proactively reasons about calendar events — e.g. *"Hey Sean, the critical event/task X is really big in scope, you might want to start now."*
- Notices long-lead-time events and suggests supporting sub-tasks — e.g. spotting a flight 6 months out and suggesting Japanese lessons, then asking whether to schedule recurring practice sessions.
- Two-way conversation, not just outbound alerts.
- **Requires a calendar OAuth scope upgrade** from `calendar.readonly` to a write scope (e.g. `calendar.events`) before it can create/modify events — a deliberate decision to revisit when this phase starts, not an incidental change.
