import sys
import time
import psutil
 
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem,
    QLineEdit, QLabel, QMessageBox, QMenu
)
 
from PyQt6.QtCore import QTimer, Qt
 

def get_processes():
    processes = []
 
    for proc in psutil.process_iter(['pid', 'name', 'memory_percent']):
        try:
            processes.append({
                "pid": proc.info['pid'],
                "name": proc.info['name'],
                "memory": round(proc.info['memory_percent'], 2)
            })
        except:
            pass
 
    return processes
 
 
def kill_process(pid):
    try:
        psutil.Process(pid).terminate()
        return True
    except:
        return False
 

class ProcessManagerGUI(QWidget):
 
    def __init__(self):
        super().__init__()
        #параметры основного окна
        self.setWindowTitle("Process Manager")
        self.setFixedSize(800,600)
 
        layout = QVBoxLayout()
 
        #Дата и время в верхней части окна
        top_layout = QHBoxLayout()
 
        self.date_label = QLabel()
        self.uptime_label = QLabel()
 
        top_layout.addWidget(self.date_label)
        top_layout.addStretch()
        top_layout.addWidget(self.uptime_label)
 
        layout.addLayout(top_layout)
 
        #строка поиска
        self.search = QLineEdit()
        self.search.setPlaceholderText("Поиск...")
        layout.addWidget(self.search)
 
        #создание таблицы
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["PID", "Name", "RAM %"])
        layout.addWidget(self.table)

        #кнопки завершения и обновления
        btn_layout = QHBoxLayout()
 
        self.refresh_btn = QPushButton("Обновить")
        self.kill_btn = QPushButton("Завершить")
 
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addWidget(self.kill_btn)
 
        layout.addLayout(btn_layout)
 
        self.setLayout(layout)

        #подключение функций к кнопкам
        self.refresh_btn.clicked.connect(self.update_table)
        self.kill_btn.clicked.connect(self.kill_selected)
        self.search.returnPressed.connect(self.update_table)
 
        #меню
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.open_menu)
 
        #таймер
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
 
        self.update_time()
        self.update_table()
 
    #функци даты и времени
    def update_time(self):
 
        now = time.localtime()
 
        date_text = time.strftime("%A %d.%m.%Y %H:%M:%S", now)
        self.date_label.setText(date_text)
 
        boot = psutil.boot_time()
        uptime = int(time.time() - boot)
 
        h = uptime // 3600
        m = (uptime % 3600) // 60
        s = uptime % 60
 
        self.uptime_label.setText(f"Uptime: {h:02}:{m:02}:{s:02}")
 
    # функция обновления таблицы
    def update_table(self):
 
        processes = get_processes()
        text = self.search.text().lower()
 
        if text:
            processes = [p for p in processes if text in p["name"].lower()]
 
        self.table.setRowCount(len(processes))
 
        for row, p in enumerate(processes):
            self.table.setItem(row, 0, QTableWidgetItem(str(p["pid"])))
            self.table.setItem(row, 1, QTableWidgetItem(p["name"]))
            self.table.setItem(row, 2, QTableWidgetItem(str(p["memory"])))
 
    # терминация процесса
    def kill_selected(self):
 
        row = self.table.currentRow()
 
        if row == -1:
            return
 
        pid = int(self.table.item(row, 0).text())
 
        if kill_process(pid):
            QMessageBox.information(self, "OK", "Процесс завершён")
        else:
            QMessageBox.warning(self, "Ошибка", "Не удалось завершить")
 
        self.update_table()
 
    # функция меню
    def open_menu(self, pos):
 
        row = self.table.currentRow()
 
        if row == -1:
            return
 
        menu = QMenu()
 
        action = menu.addAction("Показать путь")
        action.triggered.connect(self.show_path)
 
        menu.exec(self.table.mapToGlobal(pos))
 
    #  путь процесса
    def show_path(self):
 
        row = self.table.currentRow()
 
        if row == -1:
            return
 
        pid = int(self.table.item(row, 0).text())
 
        try:
            path = psutil.Process(pid).exe()
            QMessageBox.information(self, "Путь", path)
        except:
            QMessageBox.warning(self, "Ошибка", "Нет доступа")
 
 
def start_gui():
    app = QApplication(sys.argv)
    window = ProcessManagerGUI()
    window.show()
    sys.exit(app.exec())
    start_gui()
