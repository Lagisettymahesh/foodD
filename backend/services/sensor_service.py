"""Sensor data service for IoT food quality detection."""
from datetime import datetime
from config import SENSOR_THRESHOLDS


class SensorService:
    def __init__(self, db):
        self.db = db

    def process_sensor_data(self, data):
        """Process incoming sensor data and evaluate food quality."""
        try:
            food_id = data.get('food_id')
            device_id = data.get('device_id', 'unknown')

            sensor_readings = {
                'ammonia': float(data.get('ammonia', 0)),
                'co2': float(data.get('co2', 0)),
                'methane': float(data.get('methane', 0)),
                'voc': float(data.get('voc', 0)),
                'temperature': float(data.get('temperature', 25)),
                'humidity': float(data.get('humidity', 50))
            }

            # Evaluate food quality
            quality_result = self._evaluate_quality(sensor_readings)

            # Store sensor data
            sensor_entry = {
                'food_id': food_id,
                'device_id': device_id,
                'readings': sensor_readings,
                'quality_status': quality_result['status'],
                'alerts': quality_result['alerts'],
                'overall_score': quality_result['score'],
                'timestamp': datetime.utcnow().isoformat(),
                'created_at': datetime.utcnow().isoformat()
            }

            doc_ref = self.db.collection('sensor_data').add(sensor_entry)
            sensor_id = doc_ref[1].id

            # If food_id is provided and quality is unsafe, update food listing
            if food_id and quality_result['status'] == 'unsafe':
                self._mark_food_unsafe(food_id, sensor_readings, quality_result)

            elif food_id and quality_result['status'] == 'warning':
                self._mark_food_warning(food_id, sensor_readings, quality_result)

            return {
                'message': 'Sensor data processed successfully',
                'sensor_id': sensor_id,
                'quality_status': quality_result['status'],
                'score': quality_result['score'],
                'alerts': quality_result['alerts'],
                'readings': sensor_readings
            }, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def _evaluate_quality(self, readings):
        """Evaluate food quality based on sensor readings."""
        alerts = []
        score = 100  # Start with perfect score

        # Check each reading against thresholds
        for sensor, value in readings.items():
            threshold = SENSOR_THRESHOLDS.get(sensor, float('inf'))

            if value >= threshold:
                alerts.append({
                    'sensor': sensor,
                    'value': value,
                    'threshold': threshold,
                    'severity': 'critical',
                    'message': f'{sensor.upper()} level ({value}) exceeds safe threshold ({threshold})'
                })
                score -= 25
            elif value >= threshold * 0.75:
                alerts.append({
                    'sensor': sensor,
                    'value': value,
                    'threshold': threshold,
                    'severity': 'warning',
                    'message': f'{sensor.upper()} level ({value}) approaching threshold ({threshold})'
                })
                score -= 10

        score = max(0, score)

        if score < 30:
            status = 'unsafe'
        elif score < 60:
            status = 'warning'
        else:
            status = 'safe'

        return {
            'status': status,
            'score': score,
            'alerts': alerts
        }

    def _mark_food_unsafe(self, food_id, readings, quality_result):
        """Mark food as unsafe and create alerts."""
        try:
            food_doc = self.db.collection('food_listings').document(food_id).get()
            if food_doc.exists:
                food = food_doc.to_dict()

                self.db.collection('food_listings').document(food_id).update({
                    'quality_status': 'unsafe',
                    'status': 'unsafe',
                    'last_sensor_reading': readings,
                    'quality_score': quality_result['score'],
                    'updated_at': datetime.utcnow().isoformat()
                })

                # Notify restaurant
                self.db.collection('notifications').add({
                    'user_uid': food.get('restaurant_uid'),
                    'type': 'food_quality_alert',
                    'message': f"⚠️ ALERT: '{food.get('food_name')}' detected as UNSAFE! Quality score: {quality_result['score']}/100",
                    'reference_id': food_id,
                    'read': False,
                    'created_at': datetime.utcnow().isoformat()
                })

                # If food was locked by an NGO, notify them too
                if food.get('locked_by'):
                    self.db.collection('notifications').add({
                        'user_uid': food['locked_by'],
                        'type': 'food_quality_alert',
                        'message': f"⚠️ ALERT: '{food.get('food_name')}' from {food.get('restaurant_name')} has been marked UNSAFE!",
                        'reference_id': food_id,
                        'read': False,
                        'created_at': datetime.utcnow().isoformat()
                    })

        except Exception:
            pass

    def _mark_food_warning(self, food_id, readings, quality_result):
        """Mark food with warning status."""
        try:
            self.db.collection('food_listings').document(food_id).update({
                'quality_status': 'warning',
                'last_sensor_reading': readings,
                'quality_score': quality_result['score'],
                'updated_at': datetime.utcnow().isoformat()
            })
        except Exception:
            pass

    def get_sensor_history(self, food_id):
        """Get sensor data history for a food item."""
        try:
            docs = self.db.collection('sensor_data').where(
                'food_id', '==', food_id
            ).stream()

            history = []
            for doc in docs:
                entry = doc.to_dict()
                entry['id'] = doc.id
                history.append(entry)

            history.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            return {'history': history, 'count': len(history)}, 200

        except Exception as e:
            return {'error': str(e)}, 500

    def get_latest_reading(self, food_id):
        """Get the latest sensor reading for a food item."""
        try:
            docs = self.db.collection('sensor_data').where(
                'food_id', '==', food_id
            ).stream()

            readings = []
            for doc in docs:
                entry = doc.to_dict()
                entry['id'] = doc.id
                readings.append(entry)

            if not readings:
                return {'message': 'No sensor data found for this food item'}, 404

            readings.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            return readings[0], 200

        except Exception as e:
            return {'error': str(e)}, 500

    def get_all_sensor_data(self, limit=50):
        """Get recent sensor data entries."""
        try:
            docs = self.db.collection('sensor_data').stream()

            entries = []
            for doc in docs:
                entry = doc.to_dict()
                entry['id'] = doc.id
                entries.append(entry)

            entries.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
            return {'data': entries[:limit], 'count': len(entries[:limit])}, 200

        except Exception as e:
            return {'error': str(e)}, 500
