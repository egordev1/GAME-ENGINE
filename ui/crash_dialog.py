# ui/crash_dialog.py
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTextEdit, QFrame, QScrollArea  # ✅ Добавлен QScrollArea
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class CrashDialog(QDialog):
    def __init__(self, error_message, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Lady Bug — Crash Reporter 🐞")
        self.resize(700, 500)
        self.setModal(True)

        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
                color: #e0e0e0;
                font-family: 'Consolas', 'Courier New', monospace;
            }
            QLabel#title_label {
                color: #ffcc00;
                font-size: 16px;
                font-weight: bold;
            }
            QLabel#subtitle {
                color: #aaaaaa;
                font-size: 13px;
            }
            QTextEdit {
                background-color: #111;
                color: #00ff00;
                font-family: 'Consolas', 'Courier New', monospace;
                font-size: 12px;
                border: 1px solid #333;
                padding: 10px;
            }
            QPushButton {
                background-color: #333;
                border: 1px solid #555;
                padding: 10px 15px;
                border-radius: 6px;
            }
            QPushButton#save_btn {
                background-color: #006633;
                color: #ccffcc;
                font-weight: bold;
            }
            QPushButton#close_btn {
                background-color: #5a0000;
                color: #ffcccc;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        bug_icon = QLabel("🐞")
        bug_icon.setFont(QFont("Arial", 28))
        title = QLabel("Lady Bug — Отладочный Агент")
        title.setObjectName("title_label")
        subtitle = QLabel("Произошёл критический сбой в Reproject Engine")
        subtitle.setObjectName("subtitle")

        header.addWidget(bug_icon)
        header.addWidget(title)
        header.addWidget(subtitle)
        header.addStretch()

        layout.addLayout(header)

        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setFrameShadow(QFrame.Sunken)
        line.setStyleSheet("background-color: #444;")
        layout.addWidget(line)

        desc = QLabel("Движок столкнулся с непредвиденной ошибкой. Ниже — техническая информация.")
        desc.setStyleSheet("color: #cccccc; font-style: italic;")
        layout.addWidget(desc)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("border: 1px solid #444;")

        self.error_text = QTextEdit()
        self.error_text.setPlainText(error_message)
        self.error_text.setReadOnly(True)
        self.error_text.setFont(QFont("Consolas", 11))

        scroll.setWidget(self.error_text)
        layout.addWidget(scroll, 1)

        btn_layout = QHBoxLayout()
        btn_layout.addStretch()

        self.save_btn = QPushButton("💾 Сохранить отчёт")
        self.save_btn.setObjectName("save_btn")
        self.save_btn.clicked.connect(self.save_report)

        self.close_btn = QPushButton("❌ Закрыть редактор")
        self.close_btn.setObjectName("close_btn")
        self.close_btn.clicked.connect(self.reject)

        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.close_btn)
        layout.addLayout(btn_layout)

    def save_report(self):
        from datetime import datetime
        import os

        os.makedirs("crash_reports", exist_ok=True)
        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        filename = f"crash_reports/report_{timestamp}.txt"

        with open(filename, "w", encoding="utf-8") as f:
            f.write("=" * 60 + "\n")
            f.write("Lady Bug — Crash Report\n")
            f.write("Reproject Engine — Отладочный Агент\n")
            f.write(f"Время: {timestamp}\n")
            f.write(f"Версия: 0.1\n")
            f.write("=" * 60 + "\n\n")
            f.write("Трассировка ошибки:\n")
            f.write(self.error_text.toPlainText())
            f.write("\n\nСистема: Windows\n")

        self.error_text.append(f"\n[✓] Отчёт сохранён: {filename}")
        self.save_btn.setText("✅ Сохранено")
        self.save_btn.setEnabled(False)