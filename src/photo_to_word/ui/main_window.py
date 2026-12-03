from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QButtonGroup, QCheckBox, QFileDialog, QFrame, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QProgressBar, QPushButton, QRadioButton, QVBoxLayout, QWidget

from photo_to_word.models.export_options import ExportOptions, LayoutMode, PaperOrientation
from photo_to_word.models.export_result import ExportResult
from photo_to_word.services.image_scanner import scan_images
from photo_to_word.services.output_guard import normalize_output_path, validate_output_path
from photo_to_word.ui.theme import application_stylesheet
from photo_to_word.ui.workers import ExportWorker


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.images: list[Path] = []
        self.worker: ExportWorker | None = None
        self.setWindowTitle("照片插入 Word 工具")
        self.resize(820, 550)
        self.setMinimumWidth(700)
        self.setStyleSheet(application_stylesheet())
        self._build_ui()

    def _card(self, title: str) -> tuple[QFrame, QVBoxLayout]:
        card = QFrame()
        card.setObjectName("surfaceCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(8)
        label = QLabel(title)
        label.setObjectName("surfaceTitle")
        layout.addWidget(label)
        return card, layout

    def _build_ui(self) -> None:
        root = QWidget()
        root.setObjectName("appRoot")
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 22, 28, 22)
        layout.setSpacing(14)

        title = QLabel("照片插入 Word 工具")
        title.setObjectName("appTitle")
        layout.addWidget(title)

        folder, folder_layout = self._card("照片文件夹")
        folder_row = QHBoxLayout()
        self.folder_edit = QLineEdit()
        self.folder_edit.setReadOnly(True)
        choose_folder = QPushButton("选择照片文件夹")
        choose_folder.setObjectName("secondaryActionButton")
        choose_folder.clicked.connect(self.choose_folder)
        folder_row.addWidget(self.folder_edit, 1)
        folder_row.addWidget(choose_folder)
        folder_layout.addLayout(folder_row)
        self.scan_status = QLabel("请选择包含 JPG、JPEG 或 PNG 的文件夹")
        self.scan_status.setObjectName("statusHint")
        folder_layout.addWidget(self.scan_status)
        layout.addWidget(folder)

        self.settings_row = QWidget()
        settings_layout = QHBoxLayout(self.settings_row)
        settings_layout.setContentsMargins(0, 0, 0, 0)
        settings_layout.setSpacing(14)
        self.layout_card, layout_form = self._card("页面排版")
        self.a4_radio = QRadioButton("A4（每页 2 × 2）")
        self.a3_radio = QRadioButton("A3（每页 3 × 3）")
        self.a4_radio.setChecked(True)
        layout_group = QButtonGroup(self)
        layout_group.addButton(self.a4_radio)
        layout_group.addButton(self.a3_radio)
        layout_form.addWidget(self.a4_radio)
        layout_form.addWidget(self.a3_radio)
        self.orientation_card, orientation_form = self._card("纸张方向")
        self.landscape_radio = QRadioButton("横向")
        self.portrait_radio = QRadioButton("竖向")
        self.landscape_radio.setChecked(True)
        orientation_group = QButtonGroup(self)
        orientation_group.addButton(self.landscape_radio)
        orientation_group.addButton(self.portrait_radio)
        orientation_form.addWidget(self.landscape_radio)
        orientation_form.addWidget(self.portrait_radio)
        settings_layout.addWidget(self.layout_card, 1)
        settings_layout.addWidget(self.orientation_card, 1)
        layout.addWidget(self.settings_row)

        output, output_layout = self._card("输出 Word 文件")
        output_row = QHBoxLayout()
        self.output_edit = QLineEdit()
        choose_output = QPushButton("选择输出位置")
        choose_output.setObjectName("secondaryActionButton")
        choose_output.clicked.connect(self.choose_output)
        output_row.addWidget(self.output_edit, 1)
        output_row.addWidget(choose_output)
        output_layout.addLayout(output_row)
        layout.addWidget(output)

        self.progress = QProgressBar()
        self.progress.setVisible(False)
        layout.addWidget(self.progress)
        self.result_label = QLabel("准备就绪")
        self.result_label.setObjectName("statusHint")
        layout.addWidget(self.result_label)
        layout.addStretch(1)

        self.action_bar = QFrame()
        action_layout = QHBoxLayout(self.action_bar)
        action_layout.setContentsMargins(0, 0, 0, 0)
        action_layout.setSpacing(10)
        action_layout.addStretch()
        self.auto_open_checkbox = QCheckBox("生成完成后自动打开 Word")
        self.auto_open_checkbox.setChecked(True)
        self.open_button = QPushButton("打开所在文件夹")
        self.open_button.setObjectName("secondaryActionButton")
        self.open_button.setVisible(False)
        self.open_button.clicked.connect(self.open_folder)
        self.generate_button = QPushButton("生成 Word")
        self.generate_button.setObjectName("primaryActionButton")
        self.generate_button.setEnabled(False)
        self.generate_button.clicked.connect(self.generate)
        action_layout.addWidget(self.auto_open_checkbox)
        action_layout.addWidget(self.open_button)
        action_layout.addWidget(self.generate_button)
        layout.addWidget(self.action_bar)

    def set_photo_folder(self, folder: Path) -> None:
        self.images = scan_images(folder)
        self.folder_edit.setText(str(folder))
        self.output_edit.setText(str(folder / "照片汇总.docx"))
        self.scan_status.setText(f"已找到 {len(self.images)} 张可导出照片")
        self.generate_button.setEnabled(bool(self.images))

    def choose_folder(self) -> None:
        value = QFileDialog.getExistingDirectory(self, "选择照片文件夹")
        if value:
            self.set_photo_folder(Path(value))

    def choose_output(self) -> None:
        value, _ = QFileDialog.getSaveFileName(self, "选择输出位置", self.output_edit.text() or "照片汇总.docx", "Word 文档 (*.docx)")
        if value:
            self.output_edit.setText(str(normalize_output_path(value)))

    def generate(self) -> None:
        try:
            target = normalize_output_path(self.output_edit.text())
            validate_output_path(target)
        except ValueError as error:
            QMessageBox.warning(self, "无法生成", str(error))
            return
        if target.exists() and QMessageBox.question(self, "确认覆盖", "目标文件已存在，是否覆盖？") != QMessageBox.StandardButton.Yes:
            return
        layout_mode = LayoutMode.A4 if self.a4_radio.isChecked() else LayoutMode.A3
        orientation = PaperOrientation.LANDSCAPE if self.landscape_radio.isChecked() else PaperOrientation.PORTRAIT
        self.worker = ExportWorker(ExportOptions(self.images, target, layout_mode, orientation), self)
        self.progress.setRange(0, len(self.images))
        self.progress.setVisible(True)
        self.generate_button.setEnabled(False)
        self.worker.progress.connect(lambda done, total, name: self.progress.setValue(done))
        self.worker.completed.connect(self.done)
        self.worker.failed.connect(self.failed)
        self.worker.start()

    def done(self, result: ExportResult) -> None:
        self.progress.setVisible(False)
        self.generate_button.setEnabled(True)
        self.result_label.setText(f"已生成 {result.exported_count} 张照片：{result.output_path}")
        self.open_button.setVisible(True)
        if self.auto_open_checkbox.isChecked():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(result.output_path)))

    def failed(self, message: str) -> None:
        self.progress.setVisible(False)
        self.generate_button.setEnabled(True)
        QMessageBox.critical(self, "生成失败", message)

    def open_folder(self) -> None:
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(normalize_output_path(self.output_edit.text()).parent)))
