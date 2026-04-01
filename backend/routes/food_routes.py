"""Food listing routes."""
from flask import Blueprint, request, jsonify

food_bp = Blueprint('food', __name__)


def init_food_routes(food_service):
    """Initialize food routes with service dependency."""

    @food_bp.route('/add_food', methods=['POST'])
    def add_food():
        """Add a new food listing."""
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        uid = data.get('uid') or request.headers.get('X-User-UID')
        if not uid:
            return jsonify({'error': 'User UID is required'}), 400

        result, status_code = food_service.add_food_listing(uid, data)
        return jsonify(result), status_code

    @food_bp.route('/food_list', methods=['GET'])
    def get_food_list():
        """Get all food listings with optional filters."""
        filters = {
            'status': request.args.get('status', 'available'),
            'food_type': request.args.get('food_type'),
            'category': request.args.get('category'),
            'restaurant_uid': request.args.get('restaurant_uid')
        }
        # Remove None values
        filters = {k: v for k, v in filters.items() if v}

        result, status_code = food_service.get_all_food_listings(filters if filters else None)
        return jsonify(result), status_code

    @food_bp.route('/food/<food_id>', methods=['GET'])
    def get_food(food_id):
        """Get a single food listing."""
        result, status_code = food_service.get_food_listing(food_id)
        return jsonify(result), status_code

    @food_bp.route('/my_listings', methods=['GET'])
    def my_listings():
        """Get food listings for the authenticated restaurant."""
        uid = request.args.get('uid') or request.headers.get('X-User-UID')
        if not uid:
            return jsonify({'error': 'User UID is required'}), 400

        result, status_code = food_service.get_restaurant_listings(uid)
        return jsonify(result), status_code

    @food_bp.route('/food/<food_id>', methods=['PUT'])
    def update_food(food_id):
        """Update a food listing."""
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        uid = data.get('uid') or request.headers.get('X-User-UID')
        if not uid:
            return jsonify({'error': 'User UID is required'}), 400

        result, status_code = food_service.update_food_listing(food_id, uid, data)
        return jsonify(result), status_code

    @food_bp.route('/food/<food_id>', methods=['DELETE'])
    def delete_food(food_id):
        """Delete a food listing."""
        uid = request.args.get('uid') or request.headers.get('X-User-UID')
        if not uid:
            return jsonify({'error': 'User UID is required'}), 400

        result, status_code = food_service.delete_food_listing(food_id, uid)
        return jsonify(result), status_code

    return food_bp
