"""Dashboard routes."""
from flask import Blueprint, request, jsonify

dashboard_bp = Blueprint('dashboard', __name__)


def init_dashboard_routes(dashboard_service, db):
    """Initialize dashboard routes."""

    @dashboard_bp.route('/dashboard', methods=['GET'])
    def get_dashboard():
        """Get dashboard statistics."""
        uid = request.args.get('uid')
        role = request.args.get('role')

        result, status_code = dashboard_service.get_dashboard_stats(uid, role)
        return jsonify(result), status_code

    @dashboard_bp.route('/notifications', methods=['GET'])
    def get_notifications():
        """Get notifications for a user."""
        uid = request.args.get('uid') or request.headers.get('X-User-UID')
        if not uid:
            return jsonify({'error': 'User UID is required'}), 400

        try:
            docs = db.collection('notifications').where(
                'user_uid', '==', uid
            ).stream()

            notifications = []
            for doc in docs:
                notif = doc.to_dict()
                notif['id'] = doc.id
                notifications.append(notif)

            notifications.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            return jsonify({
                'notifications': notifications[:50],
                'unread_count': sum(1 for n in notifications if not n.get('read', True))
            }), 200

        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @dashboard_bp.route('/notifications/<notif_id>/read', methods=['PUT'])
    def mark_notification_read(notif_id):
        """Mark a notification as read."""
        try:
            db.collection('notifications').document(notif_id).update({'read': True})
            return jsonify({'message': 'Notification marked as read'}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @dashboard_bp.route('/notifications/read_all', methods=['PUT'])
    def mark_all_read():
        """Mark all notifications as read for a user."""
        uid = request.args.get('uid') or request.headers.get('X-User-UID')
        if not uid:
            return jsonify({'error': 'User UID is required'}), 400

        try:
            docs = db.collection('notifications').where(
                'user_uid', '==', uid
            ).where('read', '==', False).stream()

            for doc in docs:
                db.collection('notifications').document(doc.id).update({'read': True})

            return jsonify({'message': 'All notifications marked as read'}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return dashboard_bp
