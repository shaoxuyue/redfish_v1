from ..models.database import Database
from ..models.host import Host, Alert
from ..utils.crypto import CryptoUtil
from .redfish_client import RedfishClient
import json
from datetime import datetime

class HostService:
    def __init__(self, db_path, encryption_key):
        self.db = Database(db_path)
        self.crypto = CryptoUtil(encryption_key)
    
    def get_all_hosts(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM hosts')
        rows = cursor.fetchall()
        conn.close()
        
        hosts = []
        for row in rows:
            host = Host(
                id=row['id'],
                ip=row['ip'],
                username=row['username'],
                model=row['model'],
                serial_number=row['serial_number'],
                status=row['status'],
                device_type=row['device_type'] if 'device_type' in row.keys() else '主机设备',
                protocol=row['protocol'] if 'protocol' in row.keys() else 'redfish',
                alarm_status=row['alarm_status'] if 'alarm_status' in row.keys() else '正常',
                power_state=row['power_state'] if 'power_state' in row.keys() else '未知',
                created_at=row['created_at'],
                updated_at=row['updated_at']
            )
            hosts.append(host.to_dict())
        
        return hosts
    
    def add_host(self, ip, username, password, device_type='主机设备', protocol='redfish'):
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT id FROM hosts WHERE ip = ?', (ip,))
        if cursor.fetchone():
            conn.close()
            return None, '主机已存在'

        client = RedfishClient(ip, username, password)

        if not client.check_connectivity():
            conn.close()
            return None, '服务器不可达或不支持Redfish协议'

        system_info = client.get_system_info()
        if not system_info:
            conn.close()
            client.close()
            return None, '认证失败或无法获取系统信息，请检查用户名和密码'

        encrypted_password = self.crypto.encrypt(password)

        alarm_status = '正常'
        if system_info.get('status', 'OK').upper() not in ['OK', 'HEALTHY', 'UNKNOWN']:
            alarm_status = '告警'

        power_state = system_info.get('power_state', '未知')

        cursor.execute('''
            INSERT INTO hosts (ip, username, password, model, serial_number, status,
                               device_type, protocol, alarm_status, power_state)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (ip, username, encrypted_password, system_info['model'],
              system_info['serial_number'], '在线',
              device_type, protocol, alarm_status, power_state))

        host_id = cursor.lastrowid

        if alarm_status != '正常':
            cursor.execute('''
                INSERT INTO alerts (host_id, host_ip, device_type, alarm_type, alarm_content, severity)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (host_id, ip, device_type, '系统健康',
                  f'添加设备时检测到系统健康状态异常: {system_info.get("status")}', 'warning'))

        # 通过Redfish检测硬件告警
        health_alerts = client.get_health_status()
        for alert in health_alerts:
            cursor.execute('''
                INSERT INTO alerts (host_id, host_ip, device_type, alarm_type, alarm_content, severity)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (host_id, ip, device_type, alert['alarm_type'], alert['content'], alert['severity']))
            if alarm_status == '正常':
                alarm_status = '告警'
                cursor.execute('UPDATE hosts SET alarm_status = ? WHERE id = ?', (alarm_status, host_id))

        conn.commit()
        conn.close()
        client.close()

        return {
            'id': host_id,
            'ip': ip,
            'model': system_info['model'],
            'serial_number': system_info['serial_number'],
            'status': '在线',
            'device_type': device_type,
            'protocol': protocol,
            'alarm_status': alarm_status,
            'power_state': power_state
        }, None
    
    def delete_host(self, host_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM hosts WHERE id = ?', (host_id,))
        if not cursor.fetchone():
            conn.close()
            return False, '主机不存在'
        
        cursor.execute('DELETE FROM hardware_cache WHERE host_id = ?', (host_id,))
        cursor.execute('DELETE FROM api_functions WHERE host_id = ?', (host_id,))
        cursor.execute('DELETE FROM hosts WHERE id = ?', (host_id,))
        
        conn.commit()
        conn.close()
        
        return True, None
    
    def get_host_by_id(self, host_id):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM hosts WHERE id = ?', (host_id,))
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        host = Host(
            id=row['id'],
            ip=row['ip'],
            username=row['username'],
            model=row['model'],
            serial_number=row['serial_number'],
            status=row['status'],
            device_type=row['device_type'] if 'device_type' in row.keys() else '主机设备',
            protocol=row['protocol'] if 'protocol' in row.keys() else 'redfish',
            alarm_status=row['alarm_status'] if 'alarm_status' in row.keys() else '正常',
            power_state=row['power_state'] if 'power_state' in row.keys() else '未知',
            created_at=row['created_at'],
            updated_at=row['updated_at']
        )

        return host.to_dict()

    def get_hardware_info(self, host_id):
        host = self.get_host_by_id(host_id)
        if not host:
            return None, '主机不存在'
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT password FROM hosts WHERE id = ?', (host_id,))
        row = cursor.fetchone()
        encrypted_password = row['password']
        password = self.crypto.decrypt(encrypted_password)
        conn.close()
        
        client = RedfishClient(host['ip'], host['username'], password)
        
        hardware = {
            'system_summary': client.get_system_info(),
            'chassis': client.get_chassis_info(),
            'manager': client.get_manager_info(),
            'healthstate': client.get_healthstate(),
            'cpu': client.get_cpu_info(),
            'memory': client.get_memory_info(),
            'fans': client.get_fan_info(),
            'power': client.get_power_info(),
            'temperature': client.get_temperature_info(),
            'storage': client.get_storage_info(),
            'network': client.get_network_info(),
            'pcie': client.get_pcie_info()
        }
        
        client.close()
        
        return hardware, None
    
    def get_api_list(self, host_id):
        host = self.get_host_by_id(host_id)
        if not host:
            return None, '主机不存在'
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT password FROM hosts WHERE id = ?', (host_id,))
        row = cursor.fetchone()
        encrypted_password = row['password']
        password = self.crypto.decrypt(encrypted_password)
        conn.close()
        
        client = RedfishClient(host['ip'], host['username'], password)
        apis = client.get_all_apis()
        client.close()
        
        return apis, None
    
    def get_alerts(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM alerts ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()

        alerts = []
        for row in rows:
            alert = Alert(
                id=row['id'],
                host_id=row['host_id'],
                host_ip=row['host_ip'],
                device_type=row['device_type'],
                alarm_type=row['alarm_type'],
                alarm_content=row['alarm_content'],
                severity=row['severity'],
                created_at=row['created_at']
            )
            alerts.append(alert.to_dict())
        return alerts

    def execute_redfish_api(self, host_id, path, method='GET'):
        host = self.get_host_by_id(host_id)
        if not host:
            return None, '主机不存在'

        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT password FROM hosts WHERE id = ?', (host_id,))
        row = cursor.fetchone()
        encrypted_password = row['password']
        password = self.crypto.decrypt(encrypted_password)
        conn.close()

        client = RedfishClient(host['ip'], host['username'], password)
        result = client.execute_api(path, method)
        client.close()

        return result, None

    def refresh_all_hosts(self):
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, ip, username, password FROM hosts')
        rows = cursor.fetchall()
        conn.close()

        updated = []
        for row in rows:
            try:
                password = self.crypto.decrypt(row['password'])
                client = RedfishClient(row['ip'], row['username'], password)
                info = client.get_system_info()
                if info:
                    conn = self.db.get_connection()
                    cursor = conn.cursor()
                    alarm_status = '正常'
                    if info.get('healthstate', {}).get('overall', 'OK') not in ['OK', 'Unknown']:
                        alarm_status = '告警'
                    cursor.execute('''
                        UPDATE hosts SET status=?, alarm_status=?, power_state=?, model=?, serial_number=?, updated_at=CURRENT_TIMESTAMP
                        WHERE id=?
                    ''', ('在线', alarm_status, info.get('power_state', '未知'), info.get('model', ''), info.get('serial_number', ''), row['id']))
                    conn.commit()
                    conn.close()
                    updated.append({'id': row['id'], 'ip': row['ip'], 'status': '在线', 'power_state': info.get('power_state', '未知'), 'alarm_status': alarm_status})
                client.close()
            except Exception as e:
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute('UPDATE hosts SET status=?, updated_at=CURRENT_TIMESTAMP WHERE id=?', ('离线', row['id']))
                conn.commit()
                conn.close()
                updated.append({'id': row['id'], 'ip': row['ip'], 'status': '离线', 'error': str(e)[:100]})

        return updated

    def check_connectivity(self, ip, username, password):
        client = RedfishClient(ip, username, password)
        connectivity = client.check_connectivity()
        client.close()
        
        return connectivity
