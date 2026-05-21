from datetime import datetime

class Host:
    def __init__(self, id=None, ip=None, username=None, password=None,
                 model=None, serial_number=None, status='离线',
                 device_type='主机设备', protocol='redfish', alarm_status='正常',
                 power_state='未知',
                 created_at=None, updated_at=None):
        self.id = id
        self.ip = ip
        self.username = username
        self.password = password
        self.model = model
        self.serial_number = serial_number
        self.status = status
        self.device_type = device_type
        self.protocol = protocol
        self.alarm_status = alarm_status
        self.power_state = power_state
        self.created_at = created_at
        self.updated_at = updated_at

    def to_dict(self):
        return {
            'id': self.id,
            'ip': self.ip,
            'username': self.username,
            'model': self.model,
            'serial_number': self.serial_number,
            'status': self.status,
            'device_type': self.device_type,
            'protocol': self.protocol,
            'alarm_status': self.alarm_status,
            'power_state': self.power_state,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }


class Alert:
    def __init__(self, id=None, host_id=None, host_ip=None, device_type=None,
                 alarm_type=None, alarm_content=None, severity='warning',
                 created_at=None):
        self.id = id
        self.host_id = host_id
        self.host_ip = host_ip
        self.device_type = device_type
        self.alarm_type = alarm_type
        self.alarm_content = alarm_content
        self.severity = severity
        self.created_at = created_at

    def to_dict(self):
        return {
            'id': self.id,
            'host_id': self.host_id,
            'host_ip': self.host_ip,
            'device_type': self.device_type,
            'alarm_type': self.alarm_type,
            'alarm_content': self.alarm_content,
            'severity': self.severity,
            'created_at': self.created_at
        }
