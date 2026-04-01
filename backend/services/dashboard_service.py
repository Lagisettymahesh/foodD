"""Dashboard analytics service."""
from datetime import datetime, timedelta


class DashboardService:
    def __init__(self, db):
        self.db = db

    def get_dashboard_stats(self, uid=None, role=None):
        """Get dashboard statistics."""
        try:
            stats = {}

            if role == 'restaurant' and uid:
                stats = self._get_restaurant_stats(uid)
            elif role == 'ngo' and uid:
                stats = self._get_ngo_stats(uid)
            else:
                stats = self._get_overall_stats()

            return stats, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def _get_overall_stats(self):
        """Get overall system statistics."""
        # Count food listings by status
        all_food = list(self.db.collection('food_listings').stream())
        all_bookings = list(self.db.collection('bookings').stream())
        all_restaurants = list(self.db.collection('restaurants').stream())
        all_ngos = list(self.db.collection('ngos').stream())
        all_sensor = list(self.db.collection('sensor_data').stream())

        food_by_status = {}
        total_quantity = 0
        for doc in all_food:
            data = doc.to_dict()
            status = data.get('status', 'unknown')
            food_by_status[status] = food_by_status.get(status, 0) + 1
            try:
                total_quantity += int(data.get('quantity', 0))
            except (ValueError, TypeError):
                pass

        booking_by_status = {}
        for doc in all_bookings:
            data = doc.to_dict()
            status = data.get('status', 'unknown')
            booking_by_status[status] = booking_by_status.get(status, 0) + 1

        unsafe_count = sum(1 for doc in all_sensor if doc.to_dict().get('quality_status') == 'unsafe')

        return {
            'total_restaurants': len(all_restaurants),
            'total_ngos': len(all_ngos),
            'total_food_listings': len(all_food),
            'total_bookings': len(all_bookings),
            'total_quantity_shared': total_quantity,
            'food_by_status': food_by_status,
            'bookings_by_status': booking_by_status,
            'total_sensor_readings': len(all_sensor),
            'unsafe_detections': unsafe_count,
            'food_saved_percentage': round(
                (booking_by_status.get('completed', 0) / max(len(all_food), 1)) * 100, 1
            )
        }

    def _get_restaurant_stats(self, uid):
        """Get statistics for a specific restaurant."""
        food_docs = list(self.db.collection('food_listings').where(
            'restaurant_uid', '==', uid
        ).stream())

        booking_docs = list(self.db.collection('bookings').where(
            'restaurant_uid', '==', uid
        ).stream())

        food_by_status = {}
        for doc in food_docs:
            data = doc.to_dict()
            status = data.get('status', 'unknown')
            food_by_status[status] = food_by_status.get(status, 0) + 1

        booking_by_status = {}
        for doc in booking_docs:
            data = doc.to_dict()
            status = data.get('status', 'unknown')
            booking_by_status[status] = booking_by_status.get(status, 0) + 1

        return {
            'total_listings': len(food_docs),
            'active_listings': food_by_status.get('available', 0) + food_by_status.get('requested', 0),
            'completed_donations': booking_by_status.get('completed', 0),
            'pending_requests': booking_by_status.get('pending', 0),
            'food_by_status': food_by_status,
            'bookings_by_status': booking_by_status,
            'total_requests': len(booking_docs)
        }

    def _get_ngo_stats(self, uid):
        """Get statistics for a specific NGO."""
        booking_docs = list(self.db.collection('bookings').where(
            'ngo_uid', '==', uid
        ).stream())

        booking_by_status = {}
        for doc in booking_docs:
            data = doc.to_dict()
            status = data.get('status', 'unknown')
            booking_by_status[status] = booking_by_status.get(status, 0) + 1

        return {
            'total_requests': len(booking_docs),
            'accepted_requests': booking_by_status.get('accepted', 0),
            'completed_pickups': booking_by_status.get('completed', 0),
            'pending_requests': booking_by_status.get('pending', 0),
            'rejected_requests': booking_by_status.get('rejected', 0),
            'bookings_by_status': booking_by_status
        }
