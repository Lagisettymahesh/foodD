"""Authentication routes."""
from flask import Blueprint, request, jsonify

auth_bp = Blueprint('auth', __name__)


def init_auth_routes(auth_service):
    """Initialize auth routes with service dependency."""

    @auth_bp.route('/register', methods=['POST'])
    def register():
        """Register a new user."""
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        result, status_code = auth_service.register_user(data)
        return jsonify(result), status_code

    @auth_bp.route('/login', methods=['POST'])
    def login():
        """Login endpoint - validates token from Firebase client SDK."""
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        id_token = data.get('id_token')
        if not id_token:
            return jsonify({'error': 'id_token is required'}), 400

        result, status_code = auth_service.verify_token(id_token)
        if status_code == 200:
            uid = result.get('uid')
            profile, _ = auth_service.get_user_profile(uid)
            return jsonify({
                'message': 'Login successful',
                'uid': uid,
                'profile': profile
            }), 200
        return jsonify(result), status_code

    @auth_bp.route('/profile/<uid>', methods=['GET'])
    def get_profile(uid):
        """Get user profile."""
        result, status_code = auth_service.get_user_profile(uid)
        return jsonify(result), status_code

    @auth_bp.route('/profile/<uid>', methods=['PUT'])
    def update_profile(uid):
        """Update user profile."""
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        result, status_code = auth_service.update_user_profile(uid, data)
        return jsonify(result), status_code

    @auth_bp.route('/users/<role>', methods=['GET'])
    def get_users_by_role(role):
        """Get all users of a specific role."""
        result, status_code = auth_service.get_all_users_by_role(role)
        return jsonify(result), status_code

    return auth_bp
