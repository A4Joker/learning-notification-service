from flask import Flask
from flask_cors import CORS
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__)
    CORS(app)
    
    # Configuration
    app.config['API_SERVICE_URL'] = os.getenv('API_SERVICE_URL', 'http://localhost:5000')
    app.config['MOBILE_APP_URL'] = os.getenv('MOBILE_APP_URL', 'http://localhost:5001')
    app.config['REDIS_URL'] = os.getenv('REDIS_URL', 'redis://localhost:6379/1')
    
    # Register blueprints
    from app.routes import notification_bp, engagement_bp, achievement_bp
    app.register_blueprint(notification_bp)
    app.register_blueprint(engagement_bp)
    app.register_blueprint(achievement_bp)
    
    logger.info("Learning Notification Service initialized")
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5002)
