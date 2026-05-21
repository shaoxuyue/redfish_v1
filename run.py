import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app import create_app

app = create_app()

if __name__ == '__main__':
    print("=" * 50)
    print("Redfish主机管理系统后端服务")
    print("=" * 50)
    print("服务地址: http://localhost:5001")
    print("API文档: http://localhost:5001/api/hosts")
    print("=" * 50)
    app.run(host='0.0.0.0', port=5001, debug=True)
