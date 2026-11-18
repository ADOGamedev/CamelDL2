from dataclasses import dataclass

@dataclass
class Browsers():
    supported_browsers = ["none", "brave", "chrome", "chromium", "edge", "firefox", "opera", "safari", "vivaldi", "whale"]

    none = "none"
    brave = "brave"
    chrome = "chrome"
    chromium = "chromium"
    edge = "edge"
    firefox = "firefox"
    opera = "opera"
    safari = "safari"
    vivaldi = "vivaldi"
    whale = "whale"

    def __getattribute__(self, var_name):
        return self.none

