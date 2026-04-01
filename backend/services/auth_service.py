"""Authentication service for Firebase Auth integration."""
from firebase_admin import auth, firestore
from datetime import datetime


class AuthService:
    def __init__(self, db):
        self.db = db

    def register_user(self, data):
        """Register a new user with Firebase Auth and store profile in Firestore."""
        try:
            email = data.get('email')
            password = data.get('password')
            name = data.get('name')
            phone = data.get('phone', '')
            role = data.get('role')  # 'restaurant' or 'ngo'
            location = data.get('location', {})

            if not all([email, password, name, role]):
                return {'error': 'Missing required fields: email, password, name, role'}, 400

            if role not in ['restaurant', 'ngo']:
                return {'error': 'Role must be "restaurant" or "ngo"'}, 400

            # Create user in Firebase Auth
            user_record = auth.create_user(
                email=email,
                password=password,
                display_name=name,
                phone_number=phone if phone else None
            )

            # Store user profile in Firestore
            user_data = {
                'uid': user_record.uid,
                'name': name,
                'email': email,
                'phone': phone,
                'role': role,
                'location': {
                    'address': location.get('address', ''),
                    'lat': float(location.get('lat', 0)),
                    'lng': float(location.get('lng', 0))
                },
                'created_at': datetime.utcnow().isoformat(),
                'updated_at': datetime.utcnow().isoformat(),
                'is_active': True
            }

            # Store in users collection
            self.db.collection('users').document(user_record.uid).set(user_data)

            # Also store in role-specific collection
            role_collection = 'restaurants' if role == 'restaurant' else 'ngos'
            self.db.collection(role_collection).document(user_record.uid).set(user_data)

            return {
                'message': 'User registered successfully',
                'uid': user_record.uid,
                'role': role
            }, 201

        except auth.EmailAlreadyExistsError:
            return {'error': 'Email already registered'}, 409
        except Exception as e:
            return {'error': str(e)}, 500

    def get_user_profile(self, uid):
        """Get user profile from Firestore."""
        try:
            doc = self.db.collection('users').document(uid).get()
            if doc.exists:
                return doc.to_dict(), 200
            return {'error': 'User not found'}, 404
        except Exception as e:
            return {'error': str(e)}, 500

    def update_user_profile(self, uid, data):
        """Update user profile in Firestore."""
        try:
            data['updated_at'] = datetime.utcnow().isoformat()
            self.db.collection('users').document(uid).update(data)

            # Update role-specific collection too
            user_doc = self.db.collection('users').document(uid).get()
            if user_doc.exists:
                role = user_doc.to_dict().get('role')
                role_collection = 'restaurants' if role == 'restaurant' else 'ngos'
                self.db.collection(role_collection).document(uid).update(data)

            return {'message': 'Profile updated successfully'}, 200
        except Exception as e:
            return {'error': str(e)}, 500

    def verify_token(self, id_token):
        """Verify Firebase ID token."""
        try:
            decoded_token = auth.verify_id_token(id_token)
            return decoded_token, 200
        except Exception as e:
            return {'error': f'Invalid token: {str(e)}'}, 401

    def get_all_users_by_role(self, role):
        """Get all users of a specific role."""
        try:
            collection = 'restaurants' if role == 'restaurant' else 'ngos'
            docs = self.db.collection(collection).stream()
            users = []
            for doc in docs:
                user_data = doc.to_dict()
                # Don't expose sensitive info
                user_data.pop('password', None)
                users.append(user_data)
            return users, 200
        except Exception as e:
            return {'error': str(e)}, 500
