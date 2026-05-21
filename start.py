import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

try:
    from app import create_app
    print("[OK] Flask应用创建成功")
    
    app = create_app()
    print("[OK] 应用初始化成功")
    
    print("\n启动Flask开发服务器...")
    print("地址: http://localhost:5000")
    print("按Ctrl+C停止服务\n")
    
    app.run(host='0.0.0.0', port=5000, debug=False, threaded=True)
    
except Exception as e:
    print(f"[ERROR] 启动失败: {str(e)}")
    import traceback
    traceback.print_exc()
