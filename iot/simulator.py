"""
IoT Sensor Data Simulator
Simulates MQ135/BME680 sensor readings and sends to Flask API.
Use this for testing when physical sensors are not available.
"""
import requests
import random
import time
import json
import sys

API_URL = "http://localhost:5000/api/sensor_data"

# Simulate different food conditions
FOOD_CONDITIONS = {
    'fresh': {
        'ammonia': (1, 8),
        'co2': (400, 600),
        'methane': (1, 10),
        'voc': (50, 150),
        'temperature': (4, 20),
        'humidity': (40, 60)
    },
    'slightly_old': {
        'ammonia': (10, 20),
        'co2': (600, 900),
        'methane': (15, 35),
        'voc': (150, 250),
        'temperature': (20, 30),
        'humidity': (55, 75)
    },
    'spoiled': {
        'ammonia': (30, 80),
        'co2': (1200, 2500),
        'methane': (60, 150),
        'voc': (350, 800),
        'temperature': (30, 45),
        'humidity': (80, 95)
    }
}


def generate_reading(condition='fresh'):
    """Generate simulated sensor readings based on food condition."""
    ranges = FOOD_CONDITIONS.get(condition, FOOD_CONDITIONS['fresh'])

    return {
        'ammonia': round(random.uniform(*ranges['ammonia']), 2),
        'co2': round(random.uniform(*ranges['co2']), 2),
        'methane': round(random.uniform(*ranges['methane']), 2),
        'voc': round(random.uniform(*ranges['voc']), 2),
        'temperature': round(random.uniform(*ranges['temperature']), 2),
        'humidity': round(random.uniform(*ranges['humidity']), 2)
    }


def send_sensor_data(food_id=None, device_id='SIM-001', condition='fresh'):
    """Send simulated sensor data to the API."""
    reading = generate_reading(condition)
    reading['food_id'] = food_id or 'test-food-001'
    reading['device_id'] = device_id

    try:
        response = requests.post(API_URL, json=reading)
        result = response.json()
        print(f"\n📡 Sensor Data Sent ({condition.upper()}):")
        print(f"   Device: {device_id}")
        print(f"   Food ID: {reading['food_id']}")
        print(f"   Readings:")
        print(f"     NH3 (Ammonia): {reading['ammonia']} ppm")
        print(f"     CO2: {reading['co2']} ppm")
        print(f"     CH4 (Methane): {reading['methane']} ppm")
        print(f"     VOC: {reading['voc']} ppb")
        print(f"     Temperature: {reading['temperature']} °C")
        print(f"     Humidity: {reading['humidity']} %")
        print(f"   Quality Status: {result.get('quality_status', 'N/A')}")
        print(f"   Score: {result.get('score', 'N/A')}/100")

        if result.get('alerts'):
            print(f"   ⚠️  Alerts:")
            for alert in result['alerts']:
                print(f"     - {alert.get('message', '')}")

        return result

    except requests.ConnectionError:
        print("❌ Cannot connect to API. Make sure the Flask server is running.")
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def run_continuous_simulation(food_id=None, interval=10, condition='fresh'):
    """Run continuous sensor simulation."""
    print("=" * 60)
    print("🔬 SmartSurplus IoT Sensor Simulator")
    print("=" * 60)
    print(f"   Condition: {condition}")
    print(f"   Interval: {interval} seconds")
    print(f"   API: {API_URL}")
    print(f"   Press Ctrl+C to stop")
    print("=" * 60)

    iteration = 0
    while True:
        try:
            iteration += 1
            print(f"\n--- Reading #{iteration} ---")
            send_sensor_data(food_id, f'SIM-{random.randint(1, 5):03d}', condition)
            time.sleep(interval)
        except KeyboardInterrupt:
            print("\n\n🛑 Simulation stopped.")
            break


def run_degradation_simulation(food_id=None, interval=5, cycles=15):
    """Simulate food degradation over time (fresh → slightly_old → spoiled)."""
    print("=" * 60)
    print("🔬 SmartSurplus Food Degradation Simulator")
    print("=" * 60)

    conditions = (['fresh'] * (cycles // 3)) + \
                 (['slightly_old'] * (cycles // 3)) + \
                 (['spoiled'] * (cycles // 3 + cycles % 3))

    for i, condition in enumerate(conditions):
        print(f"\n--- Stage {i + 1}/{len(conditions)} ({condition}) ---")
        send_sensor_data(food_id, 'SIM-DEGRADE-001', condition)
        if i < len(conditions) - 1:
            time.sleep(interval)

    print("\n✅ Degradation simulation complete.")


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='IoT Sensor Simulator for SmartSurplus')
    parser.add_argument('--food-id', type=str, default=None, help='Food listing ID to associate with')
    parser.add_argument('--mode', choices=['single', 'continuous', 'degrade'], default='single',
                        help='Simulation mode')
    parser.add_argument('--condition', choices=['fresh', 'slightly_old', 'spoiled'], default='fresh',
                        help='Food condition to simulate')
    parser.add_argument('--interval', type=int, default=10, help='Interval between readings (seconds)')
    parser.add_argument('--cycles', type=int, default=15, help='Number of cycles for degradation mode')

    args = parser.parse_args()

    if args.mode == 'single':
        send_sensor_data(args.food_id, condition=args.condition)
    elif args.mode == 'continuous':
        run_continuous_simulation(args.food_id, args.interval, args.condition)
    elif args.mode == 'degrade':
        run_degradation_simulation(args.food_id, args.interval, args.cycles)
