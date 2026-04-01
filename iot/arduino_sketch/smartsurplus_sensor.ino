/*
 * SmartSurplus IoT - Arduino/NodeMCU Sensor Code
 * Reads MQ135 and BME680 sensor data and sends to Flask API
 * 
 * Wiring:
 *   MQ135 → A0 (analog pin)
 *   BME680 → I2C (SDA/SCL)
 * 
 * Libraries needed:
 *   - ESP8266WiFi (for NodeMCU)
 *   - ESP8266HTTPClient
 *   - ArduinoJson
 *   - Adafruit_BME680
 */

#include <ESP8266WiFi.h>
#include <ESP8266HTTPClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <Adafruit_BME680.h>

// ============== CONFIGURATION ==============
const char* WIFI_SSID = "YOUR_WIFI_SSID";
const char* WIFI_PASSWORD = "YOUR_WIFI_PASSWORD";
const char* API_URL = "http://YOUR_SERVER_IP:5000/api/sensor_data";
const char* FOOD_ID = "YOUR_FOOD_LISTING_ID";
const char* DEVICE_ID = "NODEMCU-001";

const int READING_INTERVAL = 30000; // 30 seconds
const int MQ135_PIN = A0;
// ============================================

Adafruit_BME680 bme;

void setup() {
    Serial.begin(115200);
    delay(1000);
    
    Serial.println("\n========================================");
    Serial.println("  SmartSurplus IoT Sensor Module");
    Serial.println("========================================");
    
    // Connect to WiFi
    WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
    Serial.print("Connecting to WiFi");
    
    int attempts = 0;
    while (WiFi.status() != WL_CONNECTED && attempts < 30) {
        delay(500);
        Serial.print(".");
        attempts++;
    }
    
    if (WiFi.status() == WL_CONNECTED) {
        Serial.println("\n✅ WiFi Connected!");
        Serial.print("   IP: ");
        Serial.println(WiFi.localIP());
    } else {
        Serial.println("\n❌ WiFi connection failed!");
    }
    
    // Initialize BME680
    if (!bme.begin()) {
        Serial.println("❌ BME680 sensor not found!");
    } else {
        Serial.println("✅ BME680 initialized");
        bme.setTemperatureOversampling(BME680_OS_8X);
        bme.setHumidityOversampling(BME680_OS_2X);
        bme.setPressureOversampling(BME680_OS_4X);
        bme.setIIRFilterSize(BME680_FILTER_SIZE_3);
        bme.setGasHeater(320, 150); // 320°C for 150 ms
    }
    
    // MQ135 warmup
    Serial.println("⏳ MQ135 warming up (2 min)...");
    // In production, wait 2 minutes. For testing:
    delay(5000);
    Serial.println("✅ MQ135 ready");
}

void loop() {
    if (WiFi.status() == WL_CONNECTED) {
        // Read sensors
        float ammonia = readMQ135();
        
        float temperature = 25.0;
        float humidity = 50.0;
        float voc = 100.0;
        
        if (bme.performReading()) {
            temperature = bme.temperature;
            humidity = bme.humidity;
            voc = bme.gas_resistance / 1000.0; // Convert to approximate ppb
        }
        
        // Estimate gas levels from MQ135 reading
        float co2 = map(analogRead(MQ135_PIN), 0, 1023, 400, 2000);
        float methane = ammonia * 0.6; // Approximate
        
        // Print readings
        Serial.println("\n--- Sensor Readings ---");
        Serial.printf("  NH3: %.2f ppm\n", ammonia);
        Serial.printf("  CO2: %.2f ppm\n", co2);
        Serial.printf("  CH4: %.2f ppm\n", methane);
        Serial.printf("  VOC: %.2f ppb\n", voc);
        Serial.printf("  Temp: %.2f °C\n", temperature);
        Serial.printf("  Humidity: %.2f %%\n", humidity);
        
        // Send to API
        sendToAPI(ammonia, co2, methane, voc, temperature, humidity);
    } else {
        Serial.println("⚠️ WiFi disconnected. Reconnecting...");
        WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
        delay(5000);
    }
    
    delay(READING_INTERVAL);
}

float readMQ135() {
    int rawValue = analogRead(MQ135_PIN);
    // Convert to approximate ppm (calibration needed for accuracy)
    float voltage = rawValue * (3.3 / 1024.0);
    float ppm = voltage * 20.0; // Simplified conversion
    return ppm;
}

void sendToAPI(float ammonia, float co2, float methane, float voc, float temperature, float humidity) {
    HTTPClient http;
    WiFiClient client;
    
    http.begin(client, API_URL);
    http.addHeader("Content-Type", "application/json");
    
    // Create JSON payload
    StaticJsonDocument<512> doc;
    doc["food_id"] = FOOD_ID;
    doc["device_id"] = DEVICE_ID;
    doc["ammonia"] = ammonia;
    doc["co2"] = co2;
    doc["methane"] = methane;
    doc["voc"] = voc;
    doc["temperature"] = temperature;
    doc["humidity"] = humidity;
    
    String payload;
    serializeJson(doc, payload);
    
    int httpCode = http.POST(payload);
    
    if (httpCode > 0) {
        String response = http.getString();
        Serial.printf("📡 API Response (%d): %s\n", httpCode, response.c_str());
    } else {
        Serial.printf("❌ HTTP Error: %s\n", http.errorToString(httpCode).c_str());
    }
    
    http.end();
}
