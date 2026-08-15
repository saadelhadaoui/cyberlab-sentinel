from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CyberLab Sentinel"
    environment: str = "development"
    app_version: str = "0.1.0"
    api_v1_prefix: str = "/api/v1"
    database_url: str
    secret_key: str = Field(min_length=32)
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7
    cors_origins: str = ""
    bootstrap_admin_username: str | None = None
    bootstrap_admin_email: str | None = None
    bootstrap_admin_password: str | None = Field(default=None, min_length=12)
    collector_api_key: str | None = Field(default=None, min_length=32)
    detection_rules_path: str = "app/rules/detection_rules.yml"
    alert_stream_poll_seconds: float = Field(default=2.0, ge=0.5, le=30)
    machine_offline_after_seconds: int = Field(default=30, ge=5, le=3600)
    response_actions_enabled: bool = False

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @model_validator(mode="after")
    def validate_bootstrap_admin(self):
        values = (
            self.bootstrap_admin_username,
            self.bootstrap_admin_email,
            self.bootstrap_admin_password,
        )
        if any(values) and not all(values):
            raise ValueError(
                "BOOTSTRAP_ADMIN_USERNAME, BOOTSTRAP_ADMIN_EMAIL, and "
                "BOOTSTRAP_ADMIN_PASSWORD must be configured together"
            )
        return self


settings = Settings()  # type: ignore[call-arg]
