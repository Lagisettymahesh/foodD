"""Food listing service for managing surplus food entries."""
from datetime import datetime


class FoodService:
    def __init__(self, db):
        self.db = db

    def add_food_listing(self, uid, data):
        """Add a new food listing by a restaurant."""
        try:
            # Get restaurant info
            restaurant_doc = self.db.collection('users').document(uid).get()
            if not restaurant_doc.exists:
                return {'error': 'Restaurant not found'}, 404

            restaurant = restaurant_doc.to_dict()
            if restaurant.get('role') != 'restaurant':
                return {'error': 'Only restaurants can add food listings'}, 403

            food_data = {
                'restaurant_uid': uid,
                'restaurant_name': restaurant.get('name', ''),
                'restaurant_phone': restaurant.get('phone', ''),
                'restaurant_location': restaurant.get('location', {}),
                'food_name': data.get('food_name'),
                'quantity': data.get('quantity'),
                'quantity_unit': data.get('quantity_unit', 'servings'),
                'food_type': data.get('food_type', 'veg'),  # veg, non-veg, vegan
                'category': data.get('category', 'cooked'),  # cooked, raw, packaged, bakery
                'description': data.get('description', ''),
                'expiry_time': data.get('expiry_time'),
                'pickup_address': data.get('pickup_address', restaurant.get('location', {}).get('address', '')),
                'pickup_lat': float(data.get('pickup_lat', restaurant.get('location', {}).get('lat', 0))),
                'pickup_lng': float(data.get('pickup_lng', restaurant.get('location', {}).get('lng', 0))),
                'status': 'available',  # available, requested, locked, completed, expired, unsafe
                'quality_status': 'safe',  # safe, warning, unsafe
                'locked_by': None,
                'locked_ngo_name': None,
                'created_at': datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat(),
                'requests': [],
                'image_url': data.get('image_url', '')
            }

            # Validate required fields
            if not food_data['food_name'] or not food_data['quantity']:
                return {'error': 'food_name and quantity are required'}, 400

            doc_ref = self.db.collection('food_listings').add(food_data)
            food_id = doc_ref[1].id

            # Create notification for nearby NGOs
            self._notify_nearby_ngos(food_data, food_id)

            return {
                'message': 'Food listing added successfully',
                'food_id': food_id,
                'data': food_data
            }, 201

        except Exception as e:
            return {'error': str(e)}, 500

    def get_all_food_listings(self, filters=None):
        """Get all available food listings with optional filters."""
        try:
            query = self.db.collection('food_listings')

            if filters:
                if filters.get('status'):
                    query = query.where('status', '==', filters['status'])
                if filters.get('food_type'):
                    query = query.where('food_type', '==', filters['food_type'])
                if filters.get('category'):
                    query = query.where('category', '==', filters['category'])
                if filters.get('restaurant_uid'):
                    query = query.where('restaurant_uid', '==', filters['restaurant_uid'])

            docs = query.stream()
            listings = []
            for doc in docs:
                listing = doc.to_dict()
                listing['id'] = doc.id
                listings.append(listing)

            # Sort by created_at descending
            listings.sort(key=lambda x: x.get('created_at', ''), reverse=True)

            return {'listings': listings, 'count': len(listings)}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def get_food_listing(self, food_id):
        """Get a single food listing by ID."""
        try:
            doc = self.db.collection('food_listings').document(food_id).get()
            if doc.exists:
                data = doc.to_dict()
                data['id'] = doc.id
                return data, 200
            return {'error': 'Food listing not found'}, 404
        except Exception as e:
            return {'error': str(e)}, 500

    def get_restaurant_listings(self, restaurant_uid):
        """Get all food listings by a specific restaurant."""
        try:
            docs = self.db.collection('food_listings').where(
                'restaurant_uid', '==', restaurant_uid
            ).stream()

            listings = []
            for doc in docs:
                listing = doc.to_dict()
                listing['id'] = doc.id
                listings.append(listing)

            listings.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            return {'listings': listings, 'count': len(listings)}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def update_food_listing(self, food_id, uid, data):
        """Update a food listing."""
        try:
            doc = self.db.collection('food_listings').document(food_id).get()
            if not doc.exists:
                return {'error': 'Food listing not found'}, 404

            listing = doc.to_dict()
            if listing['restaurant_uid'] != uid:
                return {'error': 'Unauthorized: You can only update your own listings'}, 403

            data['updated_at'] = datetime.utcnow().isoformat()
            self.db.collection('food_listings').document(food_id).update(data)

            return {'message': 'Food listing updated successfully'}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def delete_food_listing(self, food_id, uid):
        """Delete a food listing."""
        try:
            doc = self.db.collection('food_listings').document(food_id).get()
            if not doc.exists:
                return {'error': 'Food listing not found'}, 404

            listing = doc.to_dict()
            if listing['restaurant_uid'] != uid:
                return {'error': 'Unauthorized'}, 403

            if listing.get('status') == 'locked':
                return {'error': 'Cannot delete a locked listing'}, 400

            self.db.collection('food_listings').document(food_id).delete()
            return {'message': 'Food listing deleted successfully'}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def mark_food_unsafe(self, food_id):
        """Mark a food listing as unsafe based on sensor data."""
        try:
            doc = self.db.collection('food_listings').document(food_id).get()
            if not doc.exists:
                return {'error': 'Food listing not found'}, 404

            self.db.collection('food_listings').document(food_id).update({
                'quality_status': 'unsafe',
                'status': 'unsafe',
                'updated_at': datetime.utcnow().isoformat()
            })

            # Create alert notification
            listing = doc.to_dict()
            self._create_notification(
                listing['restaurant_uid'],
                'food_quality_alert',
                f"Food item '{listing['food_name']}' has been marked as UNSAFE based on sensor readings.",
                food_id
            )

            return {'message': 'Food marked as unsafe'}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def _create_notification(self, user_uid, notif_type, message, reference_id=''):
        """Create a notification in Firestore."""
        try:
            self.db.collection('notifications').add({
                'user_uid': user_uid,
                'type': notif_type,
                'message': message,
                'reference_id': reference_id,
                'read': False,
                'created_at': datetime.utcnow().isoformat()
            })
        except Exception:
            pass  # Non-critical operation

    def _notify_nearby_ngos(self, food_data, food_id):
        """Notify nearby NGOs about new food listing."""
        try:
            ngos = self.db.collection('ngos').stream()
            for ngo_doc in ngos:
                ngo = ngo_doc.to_dict()
                self._create_notification(
                    ngo.get('uid'),
                    'new_food_available',
                    f"New food available: {food_data['food_name']} from {food_data['restaurant_name']}",
                    food_id
                )
        except Exception:
            pass
