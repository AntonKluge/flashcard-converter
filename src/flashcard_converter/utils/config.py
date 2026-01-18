import os

from dotenv import load_dotenv


class Config:
    def __init__(self) -> None:
        self._configs: dict[str, str | None] = {}
        load_dotenv()
        self._configs["NOTION_TOKEN"] = os.environ.get("NOTION_TOKEN")

    def set_config(self, key: str, value: str) -> None:
        self._configs[key] = value

    def get_config(self, key: str) -> str:
        if key not in self._configs:
            raise KeyError(f"Config key '{key}' does not exist.")
        config_value = self._configs[key]
        if config_value is None:
            raise ValueError(f"Config value for '{key}' is not set.")
        return config_value

    def get_config_optional(self, key: str) -> str | None:
        """Get config value, returning None if not set."""
        return self._configs.get(key)

    def has_config(self, key: str) -> bool:
        """Check if config key exists and has a value."""
        return key in self._configs and self._configs[key] is not None


config = Config()
