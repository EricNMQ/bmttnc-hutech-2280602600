import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
from PyQt5.QtWidgets import QFileDialog
from PIL import Image
from ui.img_hidden import Ui_MainWindow

ROOT = Path(__file__).resolve().parent


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.ui.btn_open.clicked.connect(self.choose)
        self.ui.btn_encrypt.clicked.connect(self.encode)
        self.ui.btn_decrypt.clicked.connect(self.decode)
        self.preview(ROOT / "image.jpg")

    def preview(self, path):
        self.ui.txt_path.setText(str(path))
        label = self.ui.lbl_preview
        label.setPixmap(QPixmap(str(path)).scaled(label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.ui.txt_result.clear()

    def choose(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Image", str(ROOT), "Images (*.jpg *.jpeg *.png)")
        if path:
            self.preview(path)

    def encode(self):
        text = self.ui.txt_message.text()
        if not text:
            self.ui.txt_result.setPlainText("Enter a message.")
            return
        try:
            with Image.open(self.ui.txt_path.text()) as image:
                img = image.convert("RGBA" if "A" in image.getbands() else "RGB")
            data = text.encode("utf-8") + b"\xff\xfe"
            if len(data) * 8 > img.width * img.height * 3:
                self.ui.txt_result.setPlainText("Image too small.")
                return
            path, _ = QFileDialog.getSaveFileName(self, "Save Image", str(ROOT / "encoded_image.png"), "PNG (*.png)")
            if not path:
                return
            for i in range(len(data) * 8):
                pos, channel = divmod(i, 3)
                xy = (pos % img.width, pos // img.width)
                pixel = list(img.getpixel(xy))
                bit = (data[i // 8] >> (7 - i % 8)) & 1
                pixel[channel] = (pixel[channel] & 254) | bit
                img.putpixel(xy, tuple(pixel))
            img.save(path, "PNG")
            self.preview(path)
            self.ui.txt_result.setPlainText("Image saved.")
        except (OSError, ValueError) as error:
            QMessageBox.warning(self, "Image", str(error))

    def decode(self):
        try:
            with Image.open(self.ui.txt_path.text()) as image:
                pixels = image.convert("RGB").tobytes()
            data = bytearray()
            value = 0
            for i, color in enumerate(pixels, 1):
                value = (value << 1) | (color & 1)
                if i % 8 == 0:
                    data.append(value)
                    value = 0
                    # Match the 16-bit end marker in encrypt.py.
                    if data.endswith(b"\xff\xfe"):
                        self.ui.txt_result.setPlainText(data[:-2].decode("utf-8"))
                        return
            self.ui.txt_result.setPlainText("No message found.")
        except UnicodeError:
            self.ui.txt_result.setPlainText("No valid UTF-8 message found.")
        except OSError as error:
            QMessageBox.warning(self, "Image", str(error))


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
