from PySide6.QtCore import *


class WorkerSignals(QObject):
    finished = Signal(dict)

class SearchWorker(QRunnable):
    finished = Signal(dict)
    is_running = True

    def __init__(self, fn, *args, **kwargs) -> None:
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs
        self.signals = WorkerSignals()

    @Slot()
    def run(self):
        result = None
        try:
            result = self.fn(*self.args, **self.kwargs)
        finally:
            if self.is_running:
                self.signals.finished.emit(result)

    def stop(self) -> None:
        self.is_running = False