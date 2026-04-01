import os
import json
import firebase_admin
from firebase_admin import credentials, firestore, auth
from dotenv import load_dotenv

load_dotenv()

def initialize_firebase():
    """Initialize Firebase Admin SDK."""
    if not firebase_admin._apps:
        # Try loading from environment variable first
        cred_path = os.getenv('FIREBASE_CREDENTIALS_PATH', 
                              os.path.join(os.path.dirname(__file__), 'firebase_credentials.json'))
        
        if os.path.exists(cred_path):
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
        else:
            # Try from environment variable JSON string
            cred_json = os.getenv('FIREBASE_CREDENTIALS_JSON')
            if cred_json:
                cred_dict = json.loads(cred_json)
                cred = credentials.Certificate(cred_dict)
                firebase_admin.initialize_app(cred)
            else:
                raise FileNotFoundError(
                    "Firebase credentials not found. Place 'firebase_credentials.json' "
                    "in the backend directory or set FIREBASE_CREDENTIALS_PATH env variable."
                )
    
    return firestore.client()

# Sensor thresholds for food quality detection
SENSOR_THRESHOLDS = {
    'ammonia': 25.0,      # ppm - threshold for unsafe food
    'co2': 1000.0,        # ppm - elevated CO2 indicates decomposition
    'methane': 50.0,      # ppm - methane from rotting food
    'voc': 300.0,         # ppb - volatile organic compounds
    'temperature': 40.0,  # °C - above this food may be unsafe
    'humidity': 85.0      # % - high humidity accelerates spoilage
}

# Distance threshold for nearby matching (km)
NEARBY_DISTANCE_KM = 15.0

# Flask configuration
class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'smartsurplus-secret-key-2024')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    HOST = os.getenv('FLASK_HOST', '0.0.0.0')
    PORT = int(os.getenv('FLASK_PORT', 5000))
