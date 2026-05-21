import sqlite3
import os
from datetime import datetime

class Database:
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        conn = self.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hosts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip VARCHAR(15) NOT NULL UNIQUE,
                username VARCHAR(100) NOT NULL,
                password VARCHAR(255) NOT NULL,
                model VARCHAR(255),
                serial_number VARCHAR(100),
                status VARCHAR(20) DEFAULT '离线',
                device_type VARCHAR(50) DEFAULT '主机设备',
                protocol VARCHAR(20) DEFAULT 'redfish',
                alarm_status VARCHAR(20) DEFAULT '正常',
                power_state VARCHAR(20) DEFAULT '未知',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # 数据库迁移：为旧表添加新字段
        migrations = [
            "ALTER TABLE hosts ADD COLUMN device_type VARCHAR(50) DEFAULT '主机设备'",
            "ALTER TABLE hosts ADD COLUMN protocol VARCHAR(20) DEFAULT 'redfish'",
            "ALTER TABLE hosts ADD COLUMN alarm_status VARCHAR(20) DEFAULT '正常'",
            "ALTER TABLE hosts ADD COLUMN power_state VARCHAR(20) DEFAULT '未知'",
        ]
        for migration in migrations:
            try:
                cursor.execute(migration)
            except:
                pass

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                host_id INTEGER NOT NULL,
                host_ip VARCHAR(15) NOT NULL,
                device_type VARCHAR(50),
                alarm_type VARCHAR(50) NOT NULL,
                alarm_content TEXT NOT NULL,
                severity VARCHAR(20) DEFAULT 'warning',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (host_id) REFERENCES hosts(id)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hardware_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                host_id INTEGER NOT NULL,
                component_type VARCHAR(50) NOT NULL,
                component_data TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (host_id) REFERENCES hosts(id)
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS api_functions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                host_id INTEGER NOT NULL,
                api_path VARCHAR(255) NOT NULL,
                api_method VARCHAR(10) NOT NULL,
                description TEXT,
                FOREIGN KEY (host_id) REFERENCES hosts(id)
            )
        ''')

        conn.commit()
        conn.close()
