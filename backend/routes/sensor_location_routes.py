"""Sensor data and location routes."""
from flask import Blueprint, request, jsonify

sensor_bp = Blueprint('sensor', __name__)
location_bp = Blueprint('location', __name__)


def init_sensor_routes(sensor_service):
    """Initialize sensor routes with service dependency."""

    @sensor_bp.route('/sensor_data', methods=['POST'])
    def submit_sensor_data():
        """Submit sensor data from IoT device."""
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        result, status_code = sensor_service.process_sensor_data(data)
        return jsonify(result), status_code

    @sensor_bp.route('/sensor_history/<food_id>', methods=['GET'])
    def get_sensor_history(food_id):
        """Get sensor data history for a food item."""
        result, status_code = sensor_service.get_sensor_history(food_id)
        return jsonify(result), status_code

    @sensor_bp.route('/sensor_latest/<food_id>', methods=['GET'])
    def get_latest_reading(food_id):
        """Get latest sensor reading for a food item."""
        result, status_code = sensor_service.get_latest_reading(food_id)
        return jsonify(result), status_code

    @sensor_bp.route('/sensor_data', methods=['GET'])
    def get_all_sensor_data():
        """Get all recent sensor data."""
        limit = request.args.get('limit', 50, type=int)
        result, status_code = sensor_service.get_all_sensor_data(limit)
        return jsonify(result), status_code

    return sensor_bp


def init_location_routes(location_service):
    """Initialize location routes with service dependency."""

    @location_bp.route('/nearby_food', methods=['GET'])
    def nearby_food():
        """Get nearby food listings."""
        lat = request.args.get('lat', type=float)
        lng = request.args.get('lng', type=float)
        radius = request.args.get('radius', type=float)

        if lat is None or lng is None:
            return jsonify({'error': 'lat and lng are required'}), 400

        result, status_code = location_service.get_nearby_food(lat, lng, radius)
        return jsonify(result), status_code

    @location_bp.route('/nearby_restaurants', methods=['GET'])
    def nearby_restaurants():
        """Get nearby restaurants."""
        lat = request.args.get('lat', type=float)
        lng = request.args.get('lng', type=float)
        radius = request.args.get('radius', type=float)

        if lat is None or lng is None:
            return jsonify({'error': 'lat and lng are required'}), 400

        result, status_code = location_service.get_nearby_restaurants(lat, lng, radius)
        return jsonify(result), status_code

    @location_bp.route('/nearby_ngos', methods=['GET'])
    def nearby_ngos():
        """Get nearby NGOs."""
        lat = request.args.get('lat', type=float)
        lng = request.args.get('lng', type=float)
        radius = request.args.get('radius', type=float)

        if lat is None or lng is None:
            return jsonify({'error': 'lat and lng are required'}), 400

        result, status_code = location_service.get_nearby_ngos(lat, lng, radius)
        return jsonify(result), status_code

    return location_bp
