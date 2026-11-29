import json
import os
import sys
import platformdirs

from pathlib import Path


class Settings():
    settings = {
        "spotdl_threads": 4,
        "max_download_tasks": 2,
        "search_results_limit": 20,
        "default_path": platformdirs.user_music_dir(),
        "browser": "None",
        "album_subfolder": True
    }


    def __init__(self) -> None:
        config_dir = self._config_dir()
        
        self.CONFIG_PATH = config_dir / "config.json"
        # I use a fixed location for cookies. When the user selects their cookies file it get copied into config_dir/cookies.txt
        self.COOKIES_FILE = config_dir / "cookies.txt"
        self.DEFAULT_CONFIG_PATH = self._resource_path("config.default.json")

        self.load_config()


    def load_config(self) -> None:
        if self.CONFIG_PATH.exists():
            try:
                with self.CONFIG_PATH.open("r", encoding="utf-8") as f:
                    self.settings = json.load(f)
            
            except (json.JSONDecodeError, OSError) as e:
                pass
        
        else:
            with self.DEFAULT_CONFIG_PATH.open("r", encoding="utf-8") as f:
                self.settings = json.load(f)
                if self.settings["default_path"] == "":
                    self.settings["default_path"] = platformdirs.user_music_dir()
    

    def save_config(self) -> None:
        self.CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)

        with self.CONFIG_PATH.open("w", encoding="utf-8") as f:
            json.dump(self.settings, f, indent=4, ensure_ascii=False)

    def set_config(self, config_name : str, val) -> None:
        self.settings[config_name] = val

    def get_config(self, config_name : str):
        return self.settings[config_name]


    def _resource_path(self, name : str) -> Path:
        meipass = getattr(sys, "_MEIPASS", None)
        if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
            base = Path(str(meipass))
        else:
            base = Path(__file__).resolve().parents[2]

        return base / name


    def _config_dir(self) -> Path:
        if sys.platform == "win32":
            base = Path(os.getenv("APPDATA", Path.home() / "AppData" / "Roaming"))
        else:
            base = Path.home() / ".config"
        
        return base / "ADOGames" / "CamelDL"
            


settings = Settings()