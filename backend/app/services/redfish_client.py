import requests
from requests.auth import HTTPBasicAuth
import urllib3
import time

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

class RedfishClient:
    def __init__(self, ip, username, password, timeout=30, max_retries=2):
        self.base_url = f"https://{ip}/redfish/v1"
        self.auth = HTTPBasicAuth(username, password)
        self.timeout = timeout
        self.max_retries = max_retries
        self.session = requests.Session()
        self.session.auth = self.auth
        self.session.verify = False
        self.session.headers.update({'Content-Type': 'application/json'})
    
    def _strip_prefix(self, path):
        """去除@odata.id中的/redfish/v1前缀，避免与base_url重复拼接"""
        prefix = '/redfish/v1'
        if path.startswith(prefix):
            return path[len(prefix):]
        return path

    def _request(self, endpoint, method='GET'):
        # 自动去除@odata.id的/redfish/v1前缀
        endpoint = self._strip_prefix(endpoint)
        url = f"{self.base_url}{endpoint}"
        for attempt in range(self.max_retries):
            try:
                response = self.session.request(method, url, timeout=self.timeout)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                if attempt == self.max_retries - 1:
                    raise e
                time.sleep(1)
        return None
    
    def check_connectivity(self):
        try:
            print(f"[DEBUG] 检查连通性: {self.base_url}")
            response = self.session.get(self.base_url, timeout=self.timeout)
            print(f"[DEBUG] 响应状态码: {response.status_code}")
            return response.status_code in [200, 401]
        except Exception as e:
            print(f"[DEBUG] 连通性检查异常: {str(e)}")
            return False
    
    def get_system_info(self):
        try:
            systems = self._request('/Systems')
            if not systems or 'Members' not in systems:
                return None

            system_id = systems['Members'][0]['@odata.id'].split('/')[-1]
            system = self._request(f'/Systems/{system_id}')

            info = {
                'model': system.get('Model', 'Unknown'),
                'serial_number': system.get('SerialNumber', 'Unknown'),
                'manufacturer': system.get('Manufacturer', 'Unknown'),
                'status': system.get('Status', {}).get('Health', 'Unknown'),
                'power_state': system.get('PowerState', 'Unknown'),
                'bios_version': system.get('BiosVersion', ''),
                'system_type': system.get('SystemType', ''),
                'host_name': system.get('HostName', ''),
            }

            # Processor summary
            ps = system.get('ProcessorSummary', {})
            if ps:
                info['processor_summary'] = {
                    'count': ps.get('Count', 0),
                    'model': ps.get('Model', 'Unknown'),
                    'total_cores': ps.get('TotalCores', 0),
                    'total_threads': ps.get('TotalThreads', 0),
                }

            # Memory summary
            ms = system.get('MemorySummary', {})
            if ms:
                info['memory_summary'] = {
                    'count': ms.get('Count', 0),
                    'total_gib': ms.get('TotalSystemMemoryGiB', 0),
                }

            # H3C Healthstate
            hs = system.get('Healthstate', {})
            if hs:
                info['healthstate'] = {
                    'overall': hs.get('OverallHealth', 'Unknown'),
                    'processor': hs.get('processor', 'Unknown'),
                    'memory': hs.get('memory', 'Unknown'),
                    'storage': hs.get('storage', 'Unknown'),
                    'pcie': hs.get('pcie', 'Unknown'),
                    'power': hs.get('power', 'Unknown'),
                    'fans': hs.get('fans', 'Unknown'),
                    'temperature': hs.get('temperature', 'Unknown'),
                    'board': hs.get('board', 'Unknown'),
                }

            return info
        except Exception as e:
            print(f"Error getting system info: {e}")
            return None

    def get_chassis_info(self):
        try:
            chassis = self._request('/Chassis')
            if not chassis or 'Members' not in chassis:
                return {}
            ch_id = chassis['Members'][0]['@odata.id'].split('/')[-1]
            ch = self._request(f'/Chassis/{ch_id}')
            return {
                'name': ch.get('Name', 'Unknown'),
                'model': ch.get('Model', 'Unknown'),
                'manufacturer': ch.get('Manufacturer', 'Unknown'),
                'serial_number': ch.get('SerialNumber', 'Unknown'),
                'chassis_type': ch.get('ChassisType', 'Unknown'),
                'status': ch.get('Status', {}).get('Health', 'Unknown'),
                'state': ch.get('Status', {}).get('State', 'Unknown'),
            }
        except Exception as e:
            print(f"Error getting chassis info: {e}")
            return {}

    def get_manager_info(self):
        try:
            managers = self._request('/Managers')
            if not managers or 'Members' not in managers:
                return {}
            mgr_id = managers['Members'][0]['@odata.id'].split('/')[-1]
            mgr = self._request(f'/Managers/{mgr_id}')
            return {
                'firmware_version': mgr.get('FirmwareVersion', 'Unknown'),
                'model': mgr.get('Model', 'Unknown'),
                'status': mgr.get('Status', {}).get('Health', 'Unknown'),
                'state': mgr.get('Status', {}).get('State', 'Unknown'),
                'date_time': mgr.get('DateTime', ''),
            }
        except Exception as e:
            print(f"Error getting manager info: {e}")
            return {}

    def get_healthstate(self):
        try:
            info = self.get_system_info()
            if info and 'healthstate' in info:
                return info['healthstate']
            return {}
        except Exception as e:
            print(f"Error getting healthstate: {e}")
            return {}
    
    def get_cpu_info(self):
        try:
            systems = self._request('/Systems')
            system_id = systems['Members'][0]['@odata.id'].split('/')[-1]
            
            processors = self._request(f'/Systems/{system_id}/Processors')
            if not processors or 'Members' not in processors:
                return []
            
            cpu_list = []
            for member in processors['Members']:
                proc_id = member['@odata.id'].split('/')[-1]
                proc = self._request(f'/Systems/{system_id}/Processors/{proc_id}')
                
                cpu_list.append({
                    'id': proc_id,
                    'name': proc.get('Name', 'Unknown'),
                    'model': proc.get('Model', 'Unknown'),
                    'manufacturer': proc.get('Manufacturer', 'Unknown'),
                    'status': proc.get('Status', {}).get('Health', 'Unknown'),
                    'state': proc.get('Status', {}).get('State', 'Unknown'),
                    'cores': proc.get('TotalCores', 0),
                    'threads': proc.get('TotalThreads', 0),
                    'speed': proc.get('MaxSpeedMHz', 0),  # 兼容旧字段名
                    'max_speed': proc.get('MaxSpeedMHz', 0),
                    'current_speed': proc.get('Oem', {}).get('Public', {}).get('FrequencyMHz', 0),
                    'architecture': proc.get('ProcessorArchitecture', 'Unknown'),
                    'instruction_set': proc.get('InstructionSet', 'Unknown'),
                    'processor_type': proc.get('ProcessorType', 'Unknown'),
                    'socket': proc.get('Socket', ''),
                    'serial_number': proc.get('Oem', {}).get('Public', {}).get('SerialNumber', proc.get('Ppin', '')),
                    'temperature': proc.get('Oem', {}).get('Public', {}).get('Temperature', None),
                    'l1_cache_kib': proc.get('Oem', {}).get('Public', {}).get('L1CacheKiB', 0),
                    'l2_cache_kib': proc.get('Oem', {}).get('Public', {}).get('L2CacheKiB', 0),
                    'l3_cache_kib': proc.get('Oem', {}).get('Public', {}).get('L3CacheKiB', 0),
                })
            
            return cpu_list
        except Exception as e:
            print(f"Error getting CPU info: {e}")
            return []
    
    def get_memory_info(self):
        try:
            systems = self._request('/Systems')
            system_id = systems['Members'][0]['@odata.id'].split('/')[-1]
            
            memory = self._request(f'/Systems/{system_id}/Memory')
            if not memory or 'Members' not in memory:
                return []
            
            mem_list = []
            for member in memory['Members']:
                mem_id = member['@odata.id'].split('/')[-1]
                mem = self._request(f'/Systems/{system_id}/Memory/{mem_id}')
                
                ml = mem.get('MemoryLocation', {})
                mem_list.append({
                    'id': mem_id,
                    'name': mem.get('Name', 'Unknown'),
                    'device_locator': mem.get('DeviceLocator', ''),  # 物理槽位如 CPU1CH1A0
                    'memory_location': f"Socket {ml.get('Socket','?')} Ch{ml.get('Channel','?')} Slot{ml.get('Slot','?')}" if ml else '',
                    'manufacturer': mem.get('Manufacturer', 'Unknown'),
                    'serial_number': mem.get('SerialNumber', 'Unknown'),
                    'part_number': mem.get('PartNumber', 'Unknown'),
                    'capacity_mb': mem.get('CapacityMiB', 0),
                    'capacity_gib': round(mem.get('CapacityMiB', 0) / 1024, 1),
                    'type': mem.get('MemoryType', 'Unknown'),
                    'speed': mem.get('OperatingSpeedMHz', 0),
                    'base_module_type': mem.get('BaseModuleType', 'Unknown'),
                    'status': mem.get('Status', {}).get('Health', 'Unknown'),
                    'state': mem.get('Status', {}).get('State', 'Unknown'),
                    'technology': mem.get('Oem', {}).get('Public', {}).get('Technology', ''),
                    'voltage': mem.get('Oem', {}).get('Public', {}).get('VDDQVolt', ''),
                    'authenticity': mem.get('Oem', {}).get('Public', {}).get('Authenticity', ''),
                    'oem_model': mem.get('Oem', {}).get('Public', {}).get('Model', ''),
                })
            
            return mem_list
        except Exception as e:
            print(f"Error getting memory info: {e}")
            return []
    
    def get_fan_info(self):
        try:
            chassis = self._request('/Chassis')
            if not chassis or 'Members' not in chassis:
                return []
            
            fan_list = []
            for ch_member in chassis['Members']:
                ch_id = ch_member['@odata.id'].split('/')[-1]
                thermal = self._request(f'/Chassis/{ch_id}/Thermal')
                
                if thermal and 'Fans' in thermal:
                    for fan in thermal['Fans']:
                        fan_list.append({
                            'id': fan.get('@odata.id', '').split('/')[-1],
                            'name': fan.get('Name', 'Unknown'),
                            'status': fan.get('Status', {}).get('Health', 'Unknown'),
                            'speed_rpm': fan.get('Reading', 0),
                            'speed_percent': fan.get('SpeedRPM', 0)
                        })
            
            return fan_list
        except Exception as e:
            print(f"Error getting fan info: {e}")
            return []
    
    def get_power_info(self):
        try:
            chassis = self._request('/Chassis')
            if not chassis or 'Members' not in chassis:
                return []
            
            power_list = []
            for ch_member in chassis['Members']:
                ch_id = ch_member['@odata.id'].split('/')[-1]
                power = self._request(f'/Chassis/{ch_id}/Power')
                
                if power and 'PowerSupplies' in power:
                    for ps in power['PowerSupplies']:
                        power_list.append({
                            'id': ps.get('@odata.id', '').split('/')[-1],
                            'name': ps.get('Name', 'Unknown'),
                            'status': ps.get('Status', {}).get('Health', 'Unknown'),
                            'capacity_watts': ps.get('PowerCapacityWatts', 0),
                            'type': ps.get('PowerSupplyType', 'Unknown')
                        })
            
            return power_list
        except Exception as e:
            print(f"Error getting power info: {e}")
            return []
    
    def get_temperature_info(self):
        try:
            chassis = self._request('/Chassis')
            if not chassis or 'Members' not in chassis:
                return []
            
            temp_list = []
            for ch_member in chassis['Members']:
                ch_id = ch_member['@odata.id'].split('/')[-1]
                thermal = self._request(f'/Chassis/{ch_id}/Thermal')
                
                if thermal and 'Temperatures' in thermal:
                    for temp in thermal['Temperatures']:
                        temp_list.append({
                            'id': temp.get('@odata.id', '').split('/')[-1],
                            'name': temp.get('Name', 'Unknown'),
                            'reading_celsius': temp.get('ReadingCelsius', 0),
                            'upper_threshold': temp.get('UpperThresholdCritical', 0),
                            'status': temp.get('Status', {}).get('Health', 'Unknown')
                        })
            
            return temp_list
        except Exception as e:
            print(f"Error getting temperature info: {e}")
            return []
    
    def get_storage_info(self):
        try:
            storage_list = []

            # Try Chassis/Drives first (H3C main path)
            try:
                chassis = self._request('/Chassis')
                if chassis and 'Members' in chassis:
                    ch_id = chassis['Members'][0]['@odata.id'].split('/')[-1]
                    drives = self._request(f'/Chassis/{ch_id}/Drives')
                    if drives and 'Members' in drives:
                        for member in drives['Members']:
                            drive_id = member['@odata.id'].split('/')[-1]
                            drive = self._request(member['@odata.id'])
                            # OEM扩展字段
                            drive_oem = drive.get('Oem', {}).get('Public', {})
                            storage_list.append({
                                'id': drive_id,
                                'name': drive.get('Name', drive_id),
                                'model': drive.get('Model', 'Unknown'),
                                'serial_number': drive.get('SerialNumber', 'Unknown'),
                                'revision': drive.get('Revision', 'Unknown'),
                                'manufacturer': drive.get('Manufacturer', 'Unknown'),
                                'part_number': drive.get('PartNumber', ''),
                                'capacity_gb': int(drive.get('CapacityBytes', 0) // (1024**3)) if drive.get('CapacityBytes') else 0,
                                'raw_capacity_bytes': drive.get('CapacityBytes', 0),
                                'type': drive.get('MediaType', 'Unknown'),
                                'protocol': drive.get('Protocol', 'Unknown'),
                                'status': drive.get('Status', {}).get('Health', 'Unknown'),
                                'state': drive.get('Status', {}).get('State', 'Unknown'),
                                'predicted_life_left': drive.get('PredictedMediaLifeLeftPercent', None),
                                'location': drive.get('Location', [{}])[0].get('Info', '') if drive.get('Location') else '',
                                'speed_gbs': drive.get('NegotiatedSpeedGbs', 0),
                                'capable_speed_gbs': drive.get('CapableSpeedGbs', 0),
                                # OEM扩展
                                'firmware_status': drive_oem.get('FirmwareStatus', ''),
                                'drive_number_bios': drive_oem.get('DriveNumberInBios', ''),
                                'drive_number_os': drive_oem.get('DriveNumberInOS', ''),
                                'tri_mode': drive_oem.get('TriMode', ''),
                                'is_nvme_m2': drive_oem.get('IsNVMeM2', False),
                                'system_disk_number': drive_oem.get('SystemDiskNumber', None),
                            })
            except:
                pass

            # Fallback to Systems/Storage if no drives found
            if not storage_list:
                try:
                    systems = self._request('/Systems')
                    if systems and 'Members' in systems:
                        system_id = systems['Members'][0]['@odata.id'].split('/')[-1]
                        storage = self._request(f'/Systems/{system_id}/Storage')
                        if storage and 'Members' in storage:
                            for member in storage['Members']:
                                storage_id = member['@odata.id'].split('/')[-1]
                                sto = self._request(f'/Systems/{system_id}/Storage/{storage_id}')
                                if sto and 'Drives' in sto:
                                    for drive_ref in sto['Drives']:
                                        drive_id = drive_ref['@odata.id'].split('/')[-1]
                                        drive = self._request(drive_ref['@odata.id'])
                                        storage_list.append({
                                            'id': drive_id,
                                            'name': drive.get('Name', 'Unknown'),
                                            'model': drive.get('Model', 'Unknown'),
                                            'serial_number': drive.get('SerialNumber', 'Unknown'),
                                            'revision': drive.get('Revision', 'Unknown'),
                                            'capacity_gb': drive.get('CapacityBytes', 0) // (1024**3),
                                            'type': drive.get('MediaType', 'Unknown'),
                                            'status': drive.get('Status', {}).get('Health', 'Unknown')
                                        })
                except:
                    pass

            return storage_list
        except Exception as e:
            print(f"Error getting storage info: {e}")
            return []
    
    def get_network_info(self):
        try:
            network_list = []

            # Try Systems EthernetInterfaces first
            try:
                systems = self._request('/Systems')
                if systems and 'Members' in systems:
                    system_id = systems['Members'][0]['@odata.id'].split('/')[-1]
                    nics = self._request(f'/Systems/{system_id}/EthernetInterfaces')
                    if nics and 'Members' in nics:
                        for member in nics['Members']:
                            nic_id = member['@odata.id'].split('/')[-1]
                            nic = self._request(f'/Systems/{system_id}/EthernetInterfaces/{nic_id}')
                            network_list.append({
                                'id': nic_id,
                                'name': nic.get('Name', 'Unknown'),
                                'mac_address': nic.get('MACAddress', 'Unknown'),
                                'status': nic.get('Status', {}).get('Health', 'Unknown'),
                                'state': nic.get('Status', {}).get('State', 'Unknown'),
                                'speed_mbps': nic.get('SpeedMbps', 0),
                                'ipv4_addresses': nic.get('IPv4Addresses', [])
                            })
            except:
                pass

            # Also query Chassis NetworkAdapters
            try:
                chassis = self._request('/Chassis')
                if chassis and 'Members' in chassis:
                    ch_id = chassis['Members'][0]['@odata.id'].split('/')[-1]
                    adapters = self._request(f'/Chassis/{ch_id}/NetworkAdapters')
                    if adapters and 'Members' in adapters:
                        for member in adapters['Members']:
                            adapter_id = member['@odata.id'].split('/')[-1]
                            adapter = self._request(member['@odata.id'])
                            network_list.append({
                                'id': adapter_id,
                                'name': adapter.get('Name', 'Unknown'),
                                'manufacturer': adapter.get('Manufacturer', 'Unknown'),
                                'model': adapter.get('Model', 'Unknown'),
                                'serial_number': adapter.get('SerialNumber', ''),
                                'status': adapter.get('Status', {}).get('Health', 'Unknown'),
                                'state': adapter.get('Status', {}).get('State', 'Unknown'),
                                'ports': len(adapter.get('NetworkPorts', [])),
                                'controllers': len(adapter.get('Controllers', [])),
                            })
            except:
                pass

            return network_list
        except Exception as e:
            print(f"Error getting network info: {e}")
            return []
    
    def get_pcie_info(self):
        try:
            # Try Systems path first, fallback to Chassis
            pcie = None
            try:
                systems = self._request('/Systems')
                if systems and 'Members' in systems:
                    system_id = systems['Members'][0]['@odata.id'].split('/')[-1]
                    pcie = self._request(f'/Systems/{system_id}/PCIeDevices')
            except:
                pass

            if not pcie or 'Members' not in pcie or len(pcie['Members']) == 0:
                try:
                    chassis = self._request('/Chassis')
                    if chassis and 'Members' in chassis:
                        ch_id = chassis['Members'][0]['@odata.id'].split('/')[-1]
                        pcie = self._request(f'/Chassis/{ch_id}/PCIeDevices')
                except:
                    pass

            if not pcie or 'Members' not in pcie:
                return []

            pcie_list = []
            for member in pcie['Members']:
                device_id = member['@odata.id'].split('/')[-1]
                device = self._request(member['@odata.id'])

                oem = device.get('Oem', {}).get('Public', {})
                pcie_if = device.get('PCIeInterface', {})
                status_oem = device.get('Status', {}).get('Oem', {}).get('Public', {})

                pcie_list.append({
                    'id': device_id,
                    'name': device.get('Name', 'Unknown'),
                    'manufacturer': device.get('Manufacturer', 'Unknown'),
                    'model': device.get('Model', 'Unknown'),
                    'serial_number': device.get('SerialNumber', 'Unknown'),
                    'part_number': device.get('PartNumber', ''),
                    'description': device.get('Description', ''),
                    'firmware_version': device.get('FirmwareVersion', ''),
                    # PCIe接口信息
                    'lanes_in_use': pcie_if.get('LanesInUse', 0),
                    'max_lanes': pcie_if.get('MaxLanes', 0),
                    # OEM扩展字段
                    'chip_manufacturer': oem.get('ChipManufacturer', ''),
                    'chip_model': oem.get('ChipModel', ''),
                    'device_locator': oem.get('DeviceLocator', ''),
                    'card_type': oem.get('PCIeCardType', ''),
                    'position': oem.get('Position', ''),
                    'slot_number': oem.get('SlotNumber', ''),
                    'function_type': oem.get('FunctionType', ''),
                    'mcu_firmware': oem.get('McuFirmwareVersion', ''),
                    'power_watts': oem.get('PowerWatts', 0),
                    'power_capacity_watts': oem.get('PowerCapacityWatts', 0),
                    'memory_size_mib': oem.get('MemorySizeMiB', 0),
                    # 状态信息
                    'status': device.get('Status', {}).get('Health', 'Unknown'),
                    'state': device.get('Status', {}).get('State', 'Unknown'),
                    'severity': status_oem.get('Severity', ''),
                    'fault_description': status_oem.get('FaultDescription', ''),
                })

            return pcie_list
        except Exception as e:
            print(f"Error getting PCIe info: {e}")
            return []
    
    def get_all_apis(self):
        try:
            root = self._request('')
            apis = []
            
            def traverse(obj, path=''):
                if isinstance(obj, dict):
                    for key, value in obj.items():
                        if key == '@odata.id' and isinstance(value, str):
                            apis.append({
                                'path': value,
                                'method': 'GET',
                                'description': f'Access to {value}'
                            })
                        else:
                            traverse(value, f"{path}/{key}")
                elif isinstance(obj, list):
                    for item in obj:
                        traverse(item, path)
            
            traverse(root)
            return apis[:100]
        except Exception as e:
            print(f"Error getting APIs: {e}")
            return []
    
    def execute_api(self, path, method='GET'):
        try:
            return self._request(path, method)
        except Exception as e:
            print(f"Error executing API {path}: {e}")
            return {'error': str(e)}

    def get_health_status(self):
        try:
            alerts = []
            systems = self._request('/Systems')
            if systems and 'Members' in systems:
                system_id = systems['Members'][0]['@odata.id'].split('/')[-1]
                system = self._request(f'/Systems/{system_id}')
                health = system.get('Status', {}).get('Health', 'OK')
                if health and health.upper() not in ['OK', 'HEALTHY']:
                    alerts.append({
                        'alarm_type': '系统健康',
                        'content': f'系统健康状态异常: {health}',
                        'severity': 'critical' if health.upper() == 'CRITICAL' else 'warning'
                    })

            try:
                chassis = self._request('/Chassis')
                if chassis and 'Members' in chassis:
                    for ch_member in chassis['Members']:
                        ch_id = ch_member['@odata.id'].split('/')[-1]
                        ch_detail = self._request(f'/Chassis/{ch_id}')
                        ch_health = ch_detail.get('Status', {}).get('Health', 'OK')
                        if ch_health and ch_health.upper() not in ['OK', 'HEALTHY']:
                            alerts.append({
                                'alarm_type': '机箱健康',
                                'content': f'机箱 {ch_id} 状态异常: {ch_health}',
                                'severity': 'critical' if ch_health.upper() == 'CRITICAL' else 'warning'
                            })
            except:
                pass

            return alerts
        except Exception as e:
            print(f"Error getting health status: {e}")
            return []

    def close(self):
        self.session.close()
