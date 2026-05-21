from flask import Blueprint, request, jsonify
from ..services.host_service import HostService
from config import Config

host_bp = Blueprint('hosts', __name__)
host_service = HostService(Config.DATABASE_PATH, Config.ENCRYPTION_KEY)

@host_bp.route('/api/hosts', methods=['GET'])
def get_hosts():
    try:
        hosts = host_service.get_all_hosts()
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': hosts
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500

@host_bp.route('/api/hosts', methods=['POST'])
def add_host():
    try:
        data = request.get_json()
        ip = data.get('ip')
        username = data.get('username')
        password = data.get('password')
        device_type = data.get('device_type', '主机设备')
        protocol = data.get('protocol', 'redfish')

        if not ip or not username or not password:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数',
                'data': None
            }), 400

        host, error = host_service.add_host(ip, username, password, device_type, protocol)
        
        if error:
            return jsonify({
                'code': 400,
                'message': error,
                'data': None
            }), 400
        
        return jsonify({
            'code': 200,
            'message': '主机添加成功',
            'data': host
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500

@host_bp.route('/api/hosts/<int:host_id>', methods=['DELETE'])
def delete_host(host_id):
    try:
        success, error = host_service.delete_host(host_id)
        
        if error:
            return jsonify({
                'code': 400,
                'message': error,
                'data': None
            }), 400
        
        return jsonify({
            'code': 200,
            'message': '主机删除成功',
            'data': None
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500

@host_bp.route('/api/hosts/<int:host_id>/info', methods=['GET'])
def get_host_info(host_id):
    try:
        host = host_service.get_host_by_id(host_id)
        
        if not host:
            return jsonify({
                'code': 404,
                'message': '主机不存在',
                'data': None
            }), 404
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': host
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500

@host_bp.route('/api/hosts/<int:host_id>/hardware', methods=['GET'])
def get_hardware(host_id):
    try:
        hardware, error = host_service.get_hardware_info(host_id)
        
        if error:
            return jsonify({
                'code': 400,
                'message': error,
                'data': None
            }), 400
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': hardware
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500

@host_bp.route('/api/hosts/<int:host_id>/apis', methods=['GET'])
def get_apis(host_id):
    try:
        apis, error = host_service.get_api_list(host_id)
        
        if error:
            return jsonify({
                'code': 400,
                'message': error,
                'data': None
            }), 400
        
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': apis
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500

@host_bp.route('/api/check-connectivity', methods=['POST'])
def check_connectivity():
    try:
        data = request.get_json()
        ip = data.get('ip')
        username = data.get('username')
        password = data.get('password')
        
        if not ip or not username or not password:
            return jsonify({
                'code': 400,
                'message': '缺少必要参数',
                'data': None
            }), 400
        
        connectivity = host_service.check_connectivity(ip, username, password)

        return jsonify({
            'code': 200,
            'message': '服务器可达' if connectivity else '服务器不可达',
            'data': {
                'connectivity': connectivity,
                'redfish': connectivity
            }
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


@host_bp.route('/api/hosts/refresh', methods=['POST'])
def refresh_hosts():
    try:
        updated = host_service.refresh_all_hosts()
        return jsonify({
            'code': 200,
            'message': f'刷新完成，更新{len(updated)}台设备',
            'data': updated
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


@host_bp.route('/api/alerts', methods=['GET'])
def get_alerts():
    try:
        alerts = host_service.get_alerts()
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': alerts
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500


@host_bp.route('/api/hosts/<int:host_id>/execute-api', methods=['POST'])
def execute_api(host_id):
    try:
        data = request.get_json()
        path = data.get('path')
        method = data.get('method', 'GET')

        if not path:
            return jsonify({
                'code': 400,
                'message': '缺少API路径',
                'data': None
            }), 400

        result, error = host_service.execute_redfish_api(host_id, path, method)

        if error:
            return jsonify({
                'code': 400,
                'message': error,
                'data': None
            }), 400

        return jsonify({
            'code': 200,
            'message': 'success',
            'data': result
        })
    except Exception as e:
        return jsonify({
            'code': 500,
            'message': str(e),
            'data': None
        }), 500
