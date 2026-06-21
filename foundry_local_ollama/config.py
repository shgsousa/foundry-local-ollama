"""Configuration models and settings"""

from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
import yaml


class ServerConfig(BaseSettings):
    """Server configuration"""

    host: str = Field(default="localhost", description="Server host")
    port: int = Field(default=11434, description="Server port")


class FoundryLocalConfig(BaseSettings):
    """Foundry Local configuration"""

    api_url: str = Field(
        default="http://localhost:11454", description="Foundry Local API endpoint"
    )
    timeout: int = Field(default=300, description="Request timeout in seconds")
    models_refresh_interval: int = Field(
        default=300, description="Model list refresh interval in seconds"
    )


class LoggingConfig(BaseSettings):
    """Logging configuration"""

    level: str = Field(default="INFO", description="Logging level")


class Config(BaseSettings):
    """Application configuration"""

    model_config = SettingsConfigDict(env_prefix="FOUNDRY_OLLAMA_", env_nested_delimiter="__")

    server: ServerConfig = Field(default_factory=ServerConfig)
    foundry_local: FoundryLocalConfig = Field(default_factory=FoundryLocalConfig)
    logging: LoggingConfig = Field(default_factory=LoggingConfig)

    @classmethod
    def from_yaml(cls, path: Path | str) -> "Config":
        """Load configuration from YAML file"""
        config_path = Path(path)
        if not config_path.exists():
            return cls()

        with open(config_path) as f:
            data = yaml.safe_load(f)

        return cls(**data if data else {})


def load_config(config_path: Optional[Path | str] = None) -> Config:
    """Load configuration from file or environment"""
    if config_path:
        return Config.from_yaml(config_path)

    # Try to load from default locations
    default_paths = [
        Path("config.yaml"),
        Path("config.yml"),
        Path.home() / ".foundry-local-ollama" / "config.yaml",
    ]

    for path in default_paths:
        if path.exists():
            return Config.from_yaml(path)

    # Return default config if no file found
    return Config()
