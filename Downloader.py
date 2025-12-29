from PyQt5.QtCore import pyqtSignal, QObject, QProcess

from enum import Enum


class DownloadStatus(Enum):
    LOADING = 0
    COMPLETED = 1
    ERROR = 2

class DownloadItem():
    def __init__(self, url, name="", status=DownloadStatus.LOADING):
        self.url = url
        self.name = name
        self.status = status
