import yaml
from pydantic import BaseModel
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    discord_token: str
    google_credentials_path: str
    google_token_path: str

    class Config:
        env_file = ".env"

class DiscordConfig(BaseModel):
    channel_id: int

class CalendarConfig(BaseModel):
    calendar_id: str
    timezone: str

class WeeklyDigestSchedule(BaseModel):
    day: str 
    time: str

class MonthlyDigestSchedule(BaseModel):
    day: int
    time: str

class CriticalEscalation(BaseModel):
    daily_alert_days_before: int

class ImportantEscalation(BaseModel):
    standalone_alert_days: list[int]

class EscalationConfig(BaseModel):
    critical: CriticalEscalation
    important: ImportantEscalation

class EscalationCheckSchedule(BaseModel):
    time: str

class TodayDigestSchedule(BaseModel):
    time: str

class ScheduleConfig(BaseModel):
    weekly_digest: WeeklyDigestSchedule
    monthly_digest: MonthlyDigestSchedule
    escalation_check: EscalationCheckSchedule
    today_digest: TodayDigestSchedule
class PriorityColors(BaseModel):
    critical: list[int]
    important: list[int]
    recurring: list[int]

class AppConfig(BaseModel):
    discord: DiscordConfig
    calendar: CalendarConfig
    schedule: ScheduleConfig
    escalation: EscalationConfig
    priority_colors: PriorityColors

def load_config(path: str = "config.yaml") -> AppConfig:
    with open(path, "r") as f:
        raw = yaml.safe_load(f)
    return AppConfig.model_validate(raw)