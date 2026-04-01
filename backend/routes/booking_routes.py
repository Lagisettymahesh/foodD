"""Booking routes."""
from flask import Blueprint, request, jsonify

booking_bp = Blueprint('booking', __name__)


def init_booking_routes(booking_service):
    """Initialize booking routes with service dependency."""

    @booking_bp.route('/request_food', methods=['POST'])
    def request_food():
        """NGO requests food from a listing."""
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        uid = data.get('uid') or request.headers.get('X-User-UID')
        if not uid:
            return jsonify({'error': 'User UID is required'}), 400

        result, status_code = booking_service.request_food(uid, data)
        return jsonify(result), status_code

    @booking_bp.route('/accept_request', methods=['POST'])
    def accept_request():
        """Restaurant accepts or rejects a food request."""
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        uid = data.get('uid') or request.headers.get('X-User-UID')
        if not uid:
            return jsonify({'error': 'User UID is required'}), 400

        result, status_code = booking_service.accept_request(uid, data)
        return jsonify(result), status_code

    @booking_bp.route('/complete_booking', methods=['POST'])
    def complete_booking():
        """Complete a booking (food picked up)."""
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        booking_id = data.get('booking_id')
        uid = data.get('uid') or request.headers.get('X-User-UID')

        if not booking_id or not uid:
            return jsonify({'error': 'booking_id and uid are required'}), 400

        result, status_code = booking_service.complete_booking(booking_id, uid)
        return jsonify(result), status_code

    @booking_bp.route('/bookings', methods=['GET'])
    def get_bookings():
        """Get bookings for a user."""
        uid = request.args.get('uid') or request.headers.get('X-User-UID')
        role = request.args.get('role')

        if not uid or not role:
            return jsonify({'error': 'uid and role are required'}), 400

        result, status_code = booking_service.get_bookings(uid, role)
        return jsonify(result), status_code

    @booking_bp.route('/food_requests/<food_id>', methods=['GET'])
    def get_food_requests(food_id):
        """Get all requests for a food listing."""
        uid = request.args.get('uid') or request.headers.get('X-User-UID')
        if not uid:
            return jsonify({'error': 'User UID is required'}), 400

        result, status_code = booking_service.get_food_requests(food_id, uid)
        return jsonify(result), status_code

    return booking_bp
