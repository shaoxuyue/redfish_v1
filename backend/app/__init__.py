from flask import Flask
from flask_cors import CORS
from app.controllers.host_controller import host_bp
from config import Config

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = Config.SECRET_KEY
    
    CORS(app)
    
    app.register_blueprint(host_bp)
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=5000, debug=True)
