"""
SmartSurplus: IoT-Based Food Redistribution & Quality Verification System
Main Flask Application
"""
from flask import Flask, jsonify
from flask_cors import CORS
from config import Config, initialize_firebase

# Import services
from services.auth_service import AuthService
from services.food_service import FoodService
from services.booking_service import BookingService
from services.sensor_service import SensorService
from services.location_service import LocationService
from services.dashboard_service import DashboardService

# Import route initializers
from routes.auth_routes import auth_bp, init_auth_routes
from routes.food_routes import food_bp, init_food_routes
from routes.booking_routes import booking_bp, init_booking_routes
from routes.sensor_location_routes import sensor_bp, location_bp, init_sensor_routes, init_location_routes
from routes.dashboard_routes import dashboard_bp, init_dashboard_routes


def create_app():
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Enable CORS for React frontend
    CORS(app, resources={
        r"/api/*": {
            "origins": ["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],
            "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
            "allow_headers": ["Content-Type", "Authorization", "X-User-UID"]
        }
    })

    # Initialize Firebase
    try:
        db = initialize_firebase()
        print("✅ Firebase initialized successfully")
    except FileNotFoundError as e:
        print(f"⚠️  Firebase credentials not found: {e}")
        print("⚠️  Running in demo mode without Firebase")
        db = None
    except Exception as e:
        print(f"⚠️  Firebase initialization error: {e}")
        print("⚠️  Running in demo mode without Firebase")
        db = None

    if db:
        # Initialize services
        auth_service = AuthService(db)
        food_service = FoodService(db)
        booking_service = BookingService(db)
        sensor_service = SensorService(db)
        location_service = LocationService(db)
        dashboard_service = DashboardService(db)

        # Initialize routes with services
        init_auth_routes(auth_service)
        init_food_routes(food_service)
        init_booking_routes(booking_service)
        init_sensor_routes(sensor_service)
        init_location_routes(location_service)
        init_dashboard_routes(dashboard_service, db)

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/api')
    app.register_blueprint(food_bp, url_prefix='/api')
    app.register_blueprint(booking_bp, url_prefix='/api')
    app.register_blueprint(sensor_bp, url_prefix='/api')
    app.register_blueprint(location_bp, url_prefix='/api')
    app.register_blueprint(dashboard_bp, url_prefix='/api')

    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({
            'status': 'running',
            'service': 'SmartSurplus API',
            'version': '1.0.0',
            'firebase_connected': db is not None
        }), 200

    # Root endpoint
    @app.route('/', methods=['GET'])
    def root():
        return jsonify({
            'message': 'SmartSurplus API - IoT-Based Food Redistribution System',
            'version': '1.0.0',
            'endpoints': {
                'health': '/api/health',
                'register': 'POST /api/register',
                'login': 'POST /api/login',
                'add_food': 'POST /api/add_food',
                'food_list': 'GET /api/food_list',
                'request_food': 'POST /api/request_food',
                'accept_request': 'POST /api/accept_request',
                'nearby_food': 'GET /api/nearby_food',
                'sensor_data': 'POST /api/sensor_data',
                'dashboard': 'GET /api/dashboard',
                'notifications': 'GET /api/notifications',
                'bookings': 'GET /api/bookings'
            }
        }), 200

    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404

    @app.errorhandler(500)
    def server_error(error):
        return jsonify({'error': 'Internal server error'}), 500

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(
        host=Config.HOST,
        port=Config.PORT,
        debug=Config.DEBUG
    )
