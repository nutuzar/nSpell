import os
import json

CONFIG_FILE = "settings.json"

class Config:
    def __init__(self):
        self.tmdb_api_key = ""
        self.ignore_circumflex = False
        self.target_lang = "tr"
        self.load()

    def load(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.tmdb_api_key = data.get("tmdb_api_key", "")
                    self.ignore_circumflex = data.get("ignore_circumflex", False)
                    self.target_lang = data.get("target_lang", "tr")
            except Exception as e:
                print(f"Ayar dosyası okuma hatası: {e}")

    def save(self):
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump({
                    "tmdb_api_key": self.tmdb_api_key,
                    "ignore_circumflex": self.ignore_circumflex,
                    "target_lang": self.target_lang
                }, f, indent=4)
        except Exception as e:
            print(f"Ayar dosyası yazma hatası: {e}")

# Global instance
settings = Config()
