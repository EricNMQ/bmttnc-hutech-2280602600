import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
import base64
from ui.base64 import Ui_MainWindow

ROOT = Path(__file__).resolve().parent


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_encrypt.clicked.connect(self.encode)
        self.ui.btn_decrypt.clicked.connect(self.decode)
        self.ui.btn_load.clicked.connect(self.load)
        self.ui.btn_save.clicked.connect(self.save)
        self.path = ROOT / "data.txt"
        if self.path.exists():
            self.load()

    def encode(self):
        text = self.ui.txt_plain_text.toPlainText()
        self.ui.txt_cipher_text.setPlainText(base64.b64encode(text.encode()).decode())

    def decode(self):
        try:
            data = "".join(self.ui.txt_cipher_text.toPlainText().split())
            self.ui.txt_plain_text.setPlainText(base64.b64decode(data, validate=True).decode())
        except ValueError:
            QMessageBox.warning(self, "Base64", "Invalid Base64 or UTF-8 text.")

    def load(self):
        try:
            self.ui.txt_cipher_text.setPlainText(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Base64", str(error))

    def save(self):
        try:
            self.path.write_text(self.ui.txt_cipher_text.toPlainText(), encoding="utf-8")
        except OSError as error:
            QMessageBox.warning(self, "Base64", str(error))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
