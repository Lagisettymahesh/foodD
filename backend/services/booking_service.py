"""Booking service for managing food requests between NGOs and restaurants."""
from datetime import datetime


class BookingService:
    def __init__(self, db):
        self.db = db

    def request_food(self, ngo_uid, data):
        """NGO requests food from a restaurant listing."""
        try:
            food_id = data.get('food_id')
            if not food_id:
                return {'error': 'food_id is required'}, 400

            # Get the food listing
            food_doc = self.db.collection('food_listings').document(food_id).get()
            if not food_doc.exists:
                return {'error': 'Food listing not found'}, 404

            food = food_doc.to_dict()

            # Check if food is still available
            if food['status'] != 'available':
                return {'error': f'Food is not available. Current status: {food["status"]}'}, 400

            # Get NGO info
            ngo_doc = self.db.collection('users').document(ngo_uid).get()
            if not ngo_doc.exists:
                return {'error': 'NGO not found'}, 404

            ngo = ngo_doc.to_dict()
            if ngo.get('role') != 'ngo':
                return {'error': 'Only NGOs can request food'}, 403

            # Check if NGO already requested this food
            existing = self.db.collection('bookings').where(
                'food_id', '==', food_id
            ).where(
                'ngo_uid', '==', ngo_uid
            ).where(
                'status', 'in', ['pending', 'accepted']
            ).stream()

            if any(True for _ in existing):
                return {'error': 'You have already requested this food item'}, 400

            # Create booking
            booking_data = {
                'food_id': food_id,
                'food_name': food.get('food_name', ''),
                'ngo_uid': ngo_uid,
                'ngo_name': ngo.get('name', ''),
                'ngo_phone': ngo.get('phone', ''),
                'ngo_location': ngo.get('location', {}),
                'restaurant_uid': food.get('restaurant_uid', ''),
                'restaurant_name': food.get('restaurant_name', ''),
                'restaurant_phone': food.get('restaurant_phone', ''),
                'restaurant_location': food.get('restaurant_location', {}),
                'quantity_requested': data.get('quantity_requested', food.get('quantity')),
                'pickup_time': data.get('pickup_time', ''),
                'notes': data.get('notes', ''),
                'status': 'pending',  # pending, accepted, rejected, completed, cancelled
                'created_at': datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat()
            }

            doc_ref = self.db.collection('bookings').add(booking_data)
            booking_id = doc_ref[1].id

            # Update food listing status to 'requested'
            self.db.collection('food_listings').document(food_id).update({
                'status': 'requested',
                'updated_at': datetime.utcnow().isoformat()
            })

            # Notify restaurant
            self.db.collection('notifications').add({
                'user_uid': food.get('restaurant_uid'),
                'type': 'food_request',
                'message': f"{ngo.get('name')} has requested '{food.get('food_name')}'",
                'reference_id': booking_id,
                'read': False,
                'created_at': datetime.utcnow().isoformat()
            })

            return {
                'message': 'Food request submitted successfully',
                'booking_id': booking_id,
                'data': booking_data
            }, 201

        except Exception as e:
            return {'error': str(e)}, 500

    def accept_request(self, restaurant_uid, data):
        """Restaurant accepts or rejects an NGO's food request."""
        try:
            booking_id = data.get('booking_id')
            action = data.get('action')  # 'accept' or 'reject'

            if not booking_id or not action:
                return {'error': 'booking_id and action are required'}, 400

            if action not in ['accept', 'reject']:
                return {'error': 'Action must be "accept" or "reject"'}, 400

            # Get booking
            booking_doc = self.db.collection('bookings').document(booking_id).get()
            if not booking_doc.exists:
                return {'error': 'Booking not found'}, 404

            booking = booking_doc.to_dict()

            # Verify restaurant authorization
            if booking['restaurant_uid'] != restaurant_uid:
                return {'error': 'Unauthorized'}, 403

            if booking['status'] != 'pending':
                return {'error': f'Booking is already {booking["status"]}'}, 400

            food_id = booking['food_id']

            if action == 'accept':
                # Update booking status
                self.db.collection('bookings').document(booking_id).update({
                    'status': 'accepted',
                    'updated_at': datetime.utcnow().isoformat()
                })

                # Lock the food listing
                self.db.collection('food_listings').document(food_id).update({
                    'status': 'locked',
                    'locked_by': booking['ngo_uid'],
                    'locked_ngo_name': booking['ngo_name'],
                    'updated_at': datetime.utcnow().isoformat()
                })

                # Reject all other pending bookings for this food
                other_bookings = self.db.collection('bookings').where(
                    'food_id', '==', food_id
                ).where(
                    'status', '==', 'pending'
                ).stream()

                for other_doc in other_bookings:
                    if other_doc.id != booking_id:
                        self.db.collection('bookings').document(other_doc.id).update({
                            'status': 'rejected',
                            'updated_at': datetime.utcnow().isoformat()
                        })
                        # Notify rejected NGOs
                        other_booking = other_doc.to_dict()
                        self.db.collection('notifications').add({
                            'user_uid': other_booking['ngo_uid'],
                            'type': 'request_rejected',
                            'message': f"Your request for '{booking['food_name']}' was not accepted (food claimed by another NGO)",
                            'reference_id': other_doc.id,
                            'read': False,
                            'created_at': datetime.utcnow().isoformat()
                        })

                # Notify accepted NGO
                self.db.collection('notifications').add({
                    'user_uid': booking['ngo_uid'],
                    'type': 'request_accepted',
                    'message': f"Your request for '{booking['food_name']}' has been accepted by {booking['restaurant_name']}!",
                    'reference_id': booking_id,
                    'read': False,
                    'created_at': datetime.utcnow().isoformat()
                })

                return {
                    'message': 'Request accepted. Food listing is now locked.',
                    'booking_id': booking_id,
                    'ngo_details': {
                        'name': booking['ngo_name'],
                        'phone': booking['ngo_phone'],
                        'location': booking['ngo_location']
                    }
                }, 200

            else:  # reject
                self.db.collection('bookings').document(booking_id).update({
                    'status': 'rejected',
                    'updated_at': datetime.utcnow().isoformat()
                })

                # Check if there are other pending requests
                pending = self.db.collection('bookings').where(
                    'food_id', '==', food_id
                ).where(
                    'status', '==', 'pending'
                ).stream()

                has_pending = any(True for _ in pending)

                if not has_pending:
                    # No more pending requests, set food back to available
                    self.db.collection('food_listings').document(food_id).update({
                        'status': 'available',
                        'updated_at': datetime.utcnow().isoformat()
                    })

                # Notify NGO
                self.db.collection('notifications').add({
                    'user_uid': booking['ngo_uid'],
                    'type': 'request_rejected',
                    'message': f"Your request for '{booking['food_name']}' was rejected by {booking['restaurant_name']}",
                    'reference_id': booking_id,
                    'read': False,
                    'created_at': datetime.utcnow().isoformat()
                })

                return {'message': 'Request rejected', 'booking_id': booking_id}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def complete_booking(self, booking_id, uid):
        """Mark a booking as completed (food picked up)."""
        try:
            booking_doc = self.db.collection('bookings').document(booking_id).get()
            if not booking_doc.exists:
                return {'error': 'Booking not found'}, 404

            booking = booking_doc.to_dict()
            if booking['restaurant_uid'] != uid and booking['ngo_uid'] != uid:
                return {'error': 'Unauthorized'}, 403

            if booking['status'] != 'accepted':
                return {'error': 'Only accepted bookings can be completed'}, 400

            self.db.collection('bookings').document(booking_id).update({
                'status': 'completed',
                'completed_at': datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat()
            })

            # Update food listing
            self.db.collection('food_listings').document(booking['food_id']).update({
                'status': 'completed',
                'updated_at': datetime.utcnow().isoformat()
            })

            return {'message': 'Booking completed successfully'}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def get_bookings(self, uid, role):
        """Get all bookings for a user."""
        try:
            field = 'restaurant_uid' if role == 'restaurant' else 'ngo_uid'
            docs = self.db.collection('bookings').where(field, '==', uid).stream()

            bookings = []
            for doc in docs:
                booking = doc.to_dict()
                booking['id'] = doc.id
                bookings.append(booking)

            bookings.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            return {'bookings': bookings, 'count': len(bookings)}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def get_food_requests(self, food_id, restaurant_uid):
        """Get all requests for a specific food listing."""
        try:
            # Verify ownership
            food_doc = self.db.collection('food_listings').document(food_id).get()
            if not food_doc.exists:
                return {'error': 'Food listing not found'}, 404

            food = food_doc.to_dict()
            if food['restaurant_uid'] != restaurant_uid:
                return {'error': 'Unauthorized'}, 403

            docs = self.db.collection('bookings').where('food_id', '==', food_id).stream()

            requests = []
            for doc in docs:
                req = doc.to_dict()
                req['id'] = doc.id
                requests.append(req)

            requests.sort(key=lambda x: x.get('created_at', ''), reverse=True)
            return {'requests': requests, 'count': len(requests)}, 200

        except Exception as e:
            return {'error': str(e)}, 500
