import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt5.QtCore import QProcess
from ui.ssl import Ui_MainWindow

ROOT = Path(__file__).resolve().parent


class MyApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.server = self.process()
        self.client = self.process()
        self.ui.btn_start.clicked.connect(lambda: self.start(self.server, "server.py"))
        self.ui.btn_connect.clicked.connect(lambda: self.start(self.client, "client.py"))
        self.ui.btn_stop.clicked.connect(self.stop)
        self.ui.btn_send.clicked.connect(self.send)
        self.ui.txt_message.returnPressed.connect(self.send)
        self.update_buttons()

    def process(self):
        proc = QProcess(self)
        proc.setWorkingDirectory(str(ROOT))
        proc.setProcessChannelMode(QProcess.MergedChannels)
        proc.readyReadStandardOutput.connect(lambda: self.read_log(proc))
        proc.stateChanged.connect(self.update_buttons)
        return proc

    def read_log(self, proc):
        text = bytes(proc.readAllStandardOutput()).decode("utf-8", "replace")
        self.ui.txt_log.appendPlainText(text.rstrip())

    def start(self, proc, script):
        proc.start(sys.executable, ["-B", "-X", "utf8", "-u", script])

    def update_buttons(self):
        self.ui.btn_start.setEnabled(self.server.state() == QProcess.NotRunning)
        self.ui.btn_connect.setEnabled(self.client.state() == QProcess.NotRunning)
        self.ui.btn_send.setEnabled(self.client.state() == QProcess.Running)

    def send(self):
        text = self.ui.txt_message.text()
        if text and self.ui.btn_send.isEnabled():
            self.client.write((text + "\n").encode())
            self.ui.txt_message.clear()

    def stop(self):
        for proc in (self.server, self.client):
            if proc.state():
                proc.kill()
                proc.waitForFinished(1500)
        self.ui.txt_log.appendPlainText("Stopped.")

    def closeEvent(self, event):
        self.stop()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MyApp()
    window.show()
    sys.exit(app.exec_())
