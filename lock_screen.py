import sys
import os
import threading
from PyQt5 import QtWidgets, QtCore
from PyQt5.QtWidgets import QLineEdit, QLabel, QPushButton, QVBoxLayout, QWidget
import keyboard

PASSWORD_FILE = 'lock_password.txt'

class LockScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(QtCore.Qt.FramelessWindowHint | QtCore.Qt.WindowStaysOnTopHint)
        self.showFullScreen()
        self.setStyleSheet('background-color: black;')
        self.initUI()
        self.start_blocking_keys()
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.bring_to_front)
        self.timer.start(500)
    self.add_to_autostart()
    def add_to_autostart(self):
        import sys
        import shutil
        import os
        import getpass
        import winreg
        exe_path = sys.executable if getattr(sys, 'frozen', False) else os.path.abspath(__file__)
        reg_path = r'Software\\Microsoft\\Windows\\CurrentVersion\\Run'
        app_name = 'winLOCK'
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path, 0, winreg.KEY_SET_VALUE) as key:
                winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, exe_path)
        except Exception as e:
            pass

    def bring_to_front(self):
        self.raise_()
        self.activateWindow()
    def start_blocking_keys(self):
        def block_keys():
            # Блокуємо Win, Alt, Tab, Ctrl+Esc
            keyboard.block_key('windows')
            keyboard.block_key('alt')
            keyboard.block_key('tab')
            keyboard.block_key('ctrl')
            keyboard.block_key('esc')
            # Блокуємо комбінації
            keyboard.add_hotkey('alt+tab', lambda: None, suppress=True)
            keyboard.add_hotkey('ctrl+esc', lambda: None, suppress=True)
            keyboard.add_hotkey('win', lambda: None, suppress=True)
            keyboard.add_hotkey('alt+f4', lambda: None, suppress=True)
        t = threading.Thread(target=block_keys, daemon=True)
        t.start()

    def initUI(self):
        layout = QVBoxLayout()
        layout.setAlignment(QtCore.Qt.AlignCenter)

        self.label = QLabel('Введіть пароль для розблокування:')
        self.label.setStyleSheet('color: #f5f5f5; font-size: 28px; font-weight: bold; margin-bottom: 20px;')
        layout.addWidget(self.label)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Normal)
        self.password_input.setStyleSheet('font-size: 28px; padding: 10px; border-radius: 10px; border: 2px solid #2196f3; background: #222; color: #fff;')
        layout.addWidget(self.password_input)

        self.show_password_btn = QPushButton('👁️')
        self.show_password_btn.setCheckable(True)
        self.show_password_btn.setStyleSheet('font-size: 22px; background: #333; color: #fff; border-radius: 8px; width: 40px; height: 40px;')
        self.show_password_btn.setFixedWidth(50)
        self.show_password_btn.clicked.connect(self.toggle_password)
        layout.addWidget(self.show_password_btn)

        self.button = QPushButton('Розблокувати')
        self.button.setStyleSheet('font-size: 28px; background: #2196f3; color: #fff; border-radius: 10px; padding: 10px; margin-top: 20px;')
        self.button.clicked.connect(self.check_password)
        layout.addWidget(self.button)

        self.setLayout(layout)

        if not os.path.exists(PASSWORD_FILE):
            self.label.setText('Встановіть новий пароль:')
            self.button.setText('Зберегти пароль')
            self.button.clicked.disconnect()
            self.button.clicked.connect(self.set_password)

    def toggle_password(self):
        if self.show_password_btn.isChecked():
            self.password_input.setEchoMode(QLineEdit.Normal)
            self.show_password_btn.setText('🙈')
        else:
            self.password_input.setEchoMode(QLineEdit.Password)
            self.show_password_btn.setText('👁️')

    def set_password(self):
        password = self.password_input.text()
        if password:
            with open(PASSWORD_FILE, 'w') as f:
                f.write(password)
            self.label.setText('Введіть пароль для розблокування:')
            self.button.setText('Розблокувати')
            self.button.clicked.disconnect()
            self.button.clicked.connect(self.check_password)
            self.password_input.clear()
        else:
            self.label.setText('Пароль не може бути порожнім!')

    def check_password(self):
        password = self.password_input.text()
        with open(PASSWORD_FILE, 'r') as f:
            saved_password = f.read()
        if password == saved_password:
            QtWidgets.qApp.quit()
        else:
            self.label.setText('Невірний пароль!')
            self.password_input.clear()

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    lock = LockScreen()
    lock.show()
    sys.exit(app.exec_())
