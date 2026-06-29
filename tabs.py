from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QComboBox, QLineEdit, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QMessageBox)
from PyQt6.QtCore import Qt

class DashboardTab(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        layout = QVBoxLayout(self)
        
        header = QLabel("DETECÇÃO DE DISPOSITIVOS")
        header.setStyleSheet("font-size: 18px; color: #00F0FF; font-weight: bold;")
        layout.addWidget(header)

        self.device_table = QTableWidget(0, 6)
        self.device_table.setHorizontalHeaderLabels(["Serial", "Marca", "Modelo", "Android", "Status", "Modo"])
        self.device_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.device_table)

        btn_layout = QHBoxLayout()
        refresh_btn = QPushButton("ATUALIZAR DISPOSITIVOS")
        refresh_btn.clicked.connect(self.refresh_devices)
        btn_layout.addWidget(refresh_btn)
        layout.addLayout(btn_layout)

    def refresh_devices(self):
        devices = self.parent.adb.get_devices()
        self.device_table.setRowCount(0)
        for dev in devices:
            info = self.parent.adb.get_device_info(dev["serial"])
            row = self.device_table.rowCount()
            self.device_table.insertRow(row)
            self.device_table.setItem(row, 0, QTableWidgetItem(info["serial"]))
            self.device_table.setItem(row, 1, QTableWidgetItem(info["brand"]))
            self.device_table.setItem(row, 2, QTableWidgetItem(info["model"]))
            self.device_table.setItem(row, 3, QTableWidgetItem(info["android_version"]))
            self.device_table.setItem(row, 4, QTableWidgetItem(dev["status"]))
            self.device_table.setItem(row, 5, QTableWidgetItem(info["mode"]))
            
            self.parent.db.update_device(info["serial"], info["brand"], info["model"], 
                                         info["android_version"], info["security_patch"])

class DNSTab(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("CONFIGURAÇÃO DE DNS PRIVADO"))
        
        self.dns_combo = QComboBox()
        self.dns_options = {
            "Cloudflare": "1dot1dot1dot1.cloudflare-dns.com",
            "Google": "dns.google",
            "AdGuard": "dns.adguard.com",
            "Quad9": "dns.quad9.net",
            "Personalizado": "custom"
        }
        self.dns_combo.addItems(self.dns_options.keys())
        layout.addWidget(self.dns_combo)

        self.custom_dns = QLineEdit()
        self.custom_dns.setPlaceholderText("DNS Personalizado (ex: dns.exemplo.com)")
        self.custom_dns.setEnabled(False)
        self.dns_combo.currentTextChanged.connect(lambda t: self.custom_dns.setEnabled(t == "Personalizado"))
        layout.addWidget(self.custom_dns)

        apply_btn = QPushButton("APLICAR DNS")
        apply_btn.setObjectName("PrimaryBtn")
        apply_btn.clicked.connect(self.apply_dns)
        layout.addWidget(apply_btn)

        reset_btn = QPushButton("RESETAR DNS (OFF)")
        reset_btn.clicked.connect(self.reset_dns)
        layout.addWidget(reset_btn)
        
        layout.addStretch()

    def apply_dns(self):
        serial = self.get_selected_serial()
        if not serial: return
        
        dns_key = self.dns_combo.currentText()
        dns_val = self.custom_dns.text() if dns_key == "Personalizado" else self.dns_options[dns_key]
        
        out, err = self.parent.adb.apply_dns(serial, dns_val)
        res = "Sucesso" if not err else f"Erro: {err}"
        self.parent.db.log_action(self.parent.current_user, serial, "APPLY_DNS", dns_val, "adb shell settings...", res)
        QMessageBox.information(self, "DNS", f"Resultado: {res}")

    def reset_dns(self):
        serial = self.get_selected_serial()
        if not serial: return
        out, err = self.parent.adb.apply_dns(serial, "off")
        QMessageBox.information(self, "DNS", "DNS resetado para padrão.")

    def get_selected_serial(self):
        # Simplificação: pega o primeiro dispositivo ou pede seleção
        devices = self.parent.adb.get_devices()
        if not devices:
            QMessageBox.warning(self, "Erro", "Nenhum dispositivo conectado")
            return None
        return devices[0]["serial"]

class AppBlockerTab(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("BLOQUEADOR DE APLICATIVOS"))
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Buscar pacote (ex: com.android.chrome)")
        layout.addWidget(self.search_input)

        self.app_list = QTableWidget(0, 2)
        self.app_list.setHorizontalHeaderLabels(["Pacote", "Ação"])
        self.app_list.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.app_list)

        load_btn = QPushButton("LISTAR APPS DO DISPOSITIVO")
        load_btn.clicked.connect(self.load_apps)
        layout.addWidget(load_btn)

    def load_apps(self):
        devices = self.parent.adb.get_devices()
        if not devices: return
        serial = devices[0]["serial"]
        packages = self.parent.adb.list_packages(serial)
        self.app_list.setRowCount(0)
        for pkg in packages:
            row = self.app_list.rowCount()
            self.app_list.insertRow(row)
            self.app_list.setItem(row, 0, QTableWidgetItem(pkg))
            btn = QPushButton("Bloquear")
            btn.clicked.connect(lambda checked, p=pkg: self.block_app(serial, p))
            self.app_list.setCellWidget(row, 1, btn)

    def block_app(self, serial, package):
        out, err = self.parent.adb.toggle_app(serial, package, enable=False)
        res = "Bloqueado" if not err else f"Erro: {err}"
        self.parent.db.log_action(self.parent.current_user, serial, "BLOCK_APP", package, "pm disable-user", res)
        QMessageBox.information(self, "App Blocker", f"App {package}: {res}")

class LogsTab(QWidget):
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        layout = QVBoxLayout(self)
        
        layout.addWidget(QLabel("LOGS DE ATIVIDADE"))
        
        self.log_table = QTableWidget(0, 5)
        self.log_table.setHorizontalHeaderLabels(["Data", "Dispositivo", "Ação", "Alvo", "Resultado"])
        self.log_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.log_table)

        btn_layout = QHBoxLayout()
        refresh_btn = QPushButton("ATUALIZAR LOGS")
        refresh_btn.clicked.connect(self.refresh_logs)
        btn_layout.addWidget(refresh_btn)
        
        export_btn = QPushButton("EXPORTAR CSV")
        export_btn.clicked.connect(lambda: self.parent.logs.export_csv("logs_export.csv"))
        btn_layout.addWidget(export_btn)
        
        layout.addLayout(btn_layout)

    def refresh_logs(self):
        df = self.parent.logs.get_all_logs()
        self.log_table.setRowCount(0)
        for _, row in df.iterrows():
            r = self.log_table.rowCount()
            self.log_table.insertRow(r)
            self.log_table.setItem(r, 0, QTableWidgetItem(str(row['timestamp'])))
            self.log_table.setItem(r, 1, QTableWidgetItem(row['device_serial']))
            self.log_table.setItem(r, 2, QTableWidgetItem(row['action_type']))
            self.log_table.setItem(r, 3, QTableWidgetItem(row['target']))
            self.log_table.setItem(r, 4, QTableWidgetItem(row['result']))
