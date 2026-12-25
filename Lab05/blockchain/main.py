import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt5.QtCore import QProcess
from ui.blockchain import Ui_MainWindow

ROOT = Path(__file__).resolve().parent


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.test = QProcess(self)
        self.test.setWorkingDirectory(str(ROOT))
        self.test.setProcessChannelMode(QProcess.MergedChannels)
        self.test.finished.connect(self.display)
        self.ui.btn_run.clicked.connect(self.run_test)

    def run_test(self):
        self.ui.btn_run.setEnabled(False)
        self.ui.lbl_status.setText("Running...")
        self.test.start(sys.executable, ["-B", "-X", "utf8", "test_blockchain.py"])

    def display(self, code, status):
        text = bytes(self.test.readAllStandardOutput()).decode("utf-8", "replace")
        self.ui.txt_blocks.setPlainText(text)
        valid = "Is Blockchain Valid: True" in text
        self.ui.lbl_status.setText("Test failed" if code else ("Valid" if valid else "Invalid"))
        self.ui.btn_run.setEnabled(True)

    def closeEvent(self, event):
        if self.test.state():
            self.test.kill()
            self.test.waitForFinished(1500)
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
