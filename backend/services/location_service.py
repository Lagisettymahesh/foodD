"""Location service for nearby matching feature."""
import math
from config import NEARBY_DISTANCE_KM


class LocationService:
    def __init__(self, db):
        self.db = db

    def get_nearby_food(self, lat, lng, radius_km=None):
        """Get food listings near a given location."""
        try:
            radius = radius_km if radius_km else NEARBY_DISTANCE_KM
            lat = float(lat)
            lng = float(lng)

            # Get all available food listings
            docs = self.db.collection('food_listings').where(
                'status', '==', 'available'
            ).stream()

            nearby = []
            for doc in docs:
                listing = doc.to_dict()
                listing['id'] = doc.id

                food_lat = listing.get('pickup_lat', 0)
                food_lng = listing.get('pickup_lng', 0)

                if food_lat and food_lng:
                    distance = self._haversine(lat, lng, food_lat, food_lng)
                    if distance <= radius:
                        listing['distance_km'] = round(distance, 2)
                        nearby.append(listing)

            # Sort by distance
            nearby.sort(key=lambda x: x.get('distance_km', float('inf')))

            return {
                'listings': nearby,
                'count': len(nearby),
                'search_radius_km': radius,
                'center': {'lat': lat, 'lng': lng}
            }, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def get_nearby_restaurants(self, lat, lng, radius_km=None):
        """Get restaurants near a given location."""
        try:
            radius = radius_km if radius_km else NEARBY_DISTANCE_KM
            lat = float(lat)
            lng = float(lng)

            docs = self.db.collection('restaurants').stream()

            nearby = []
            for doc in docs:
                restaurant = doc.to_dict()
                restaurant['id'] = doc.id

                r_lat = restaurant.get('location', {}).get('lat', 0)
                r_lng = restaurant.get('location', {}).get('lng', 0)

                if r_lat and r_lng:
                    distance = self._haversine(lat, lng, r_lat, r_lng)
                    if distance <= radius:
                        restaurant['distance_km'] = round(distance, 2)
                        nearby.append(restaurant)

            nearby.sort(key=lambda x: x.get('distance_km', float('inf')))
            return {'restaurants': nearby, 'count': len(nearby)}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def get_nearby_ngos(self, lat, lng, radius_km=None):
        """Get NGOs near a given location."""
        try:
            radius = radius_km if radius_km else NEARBY_DISTANCE_KM
            lat = float(lat)
            lng = float(lng)

            docs = self.db.collection('ngos').stream()

            nearby = []
            for doc in docs:
                ngo = doc.to_dict()
                ngo['id'] = doc.id

                n_lat = ngo.get('location', {}).get('lat', 0)
                n_lng = ngo.get('location', {}).get('lng', 0)

                if n_lat and n_lng:
                    distance = self._haversine(lat, lng, n_lat, n_lng)
                    if distance <= radius:
                        ngo['distance_km'] = round(distance, 2)
                        nearby.append(ngo)

            nearby.sort(key=lambda x: x.get('distance_km', float('inf')))
            return {'ngos': nearby, 'count': len(nearby)}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    @staticmethod
    def _haversine(lat1, lon1, lat2, lon2):
        """Calculate distance between two coordinates using Haversine formula."""
        R = 6371  # Earth's radius in kilometers

        lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        c = 2 * math.asin(math.sqrt(a))

        return R * c
