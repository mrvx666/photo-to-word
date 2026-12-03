from PySide6.QtCore import QThread, Signal

from photo_to_word.models.export_options import ExportOptions
from photo_to_word.models.export_result import ExportResult
from photo_to_word.services.word_exporter import export_word


class ExportWorker(QThread):
    progress = Signal(int, int, str)
    completed = Signal(object)
    failed = Signal(str)

    def __init__(self, options: ExportOptions, parent=None) -> None:
        super().__init__(parent)
        self.options = options

    def run(self) -> None:
        try:
            self.completed.emit(export_word(self.options, self.progress.emit))
        except Exception as error:
            self.failed.emit(str(error))
