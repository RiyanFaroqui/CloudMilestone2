import os
import glob
import json
import mysql.connector
from mysql.connector import Error
import time

# Set up authentication and get project ID
json_files = glob.glob('*.json')
credentials_path = json_files[0]

with open(credentials_path, 'r') as f:
    credentials_data = json.load(f)
    project_id = credentials_data['project_id']

# MySQL Configuration
MYSQL_HOST = "34.124.118.219"  # Replace with your MySQL external IP
MYSQL_USER = "usr"
MYSQL_PASSWORD = "sofe4630u"
MYSQL_DATABASE = "Readings"

print("=" * 60)
print("Weather Data Consumer - Reading from MySQL Storage")
print("=" * 60)

def connect_to_mysql():
    """Establish connection to MySQL database"""
    try:
        connection = mysql.connector.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        if connection.is_connected():
            print(f" Connected to MySQL Server at {MYSQL_HOST}\n")
            return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

def fetch_all_readings(connection):
    """Fetch all weather readings from MySQL"""
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT ID, time, profileName, temperature, humidity, pressure
            FROM WeatherReadings
            ORDER BY ID
        """
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        return results
    except Error as e:
        print(f"Error fetching data: {e}")
        return []

def fetch_by_location(connection, location):
    """Fetch weather readings for specific location"""
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT ID, time, profileName, temperature, humidity, pressure
            FROM WeatherReadings
            WHERE profileName = %s
            ORDER BY time
        """
        cursor.execute(query, (location,))
        results = cursor.fetchall()
        cursor.close()
        return results
    except Error as e:
        print(f"Error fetching data: {e}")
        return []

def fetch_temperature_range(connection, min_temp, max_temp):
    """Fetch readings within temperature range"""
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT ID, time, profileName, temperature, humidity, pressure
            FROM WeatherReadings
            WHERE temperature BETWEEN %s AND %s
            ORDER BY temperature DESC
        """
        cursor.execute(query, (min_temp, max_temp))
        results = cursor.fetchall()
        cursor.close()
        return results
    except Error as e:
        print(f"Error fetching data: {e}")
        return []

def display_readings(readings, title="Weather Readings"):
    """Display weather readings in formatted output"""
    print(f"\n{'=' * 80}")
    print(f"{title} ({len(readings)} records)")
    print(f"{'=' * 80}")
    
    if not readings:
        print("No records found.")
        return
    
    for reading in readings:
        print(f"\n--- Record ID: {reading['ID']} ---")
        print(f"  Time: {reading['time']:.4f}")  # Format as float
        print(f"  Location: {reading['profileName']}")
        print(f"  Temperature: {reading['temperature']:.2f}°C")
        print(f"  Humidity: {reading['humidity']:.2f}%")
        print(f"  Pressure: {reading['pressure']:.6f} bar")

def get_statistics(connection):
    """Get statistical summary of weather data"""
    try:
        cursor = connection.cursor(dictionary=True)
        query = """
            SELECT 
                profileName,
                COUNT(*) as record_count,
                AVG(temperature) as avg_temp,
                MIN(temperature) as min_temp,
                MAX(temperature) as max_temp,
                AVG(humidity) as avg_humidity,
                AVG(pressure) as avg_pressure
            FROM WeatherReadings
            GROUP BY profileName
            ORDER BY profileName
        """
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        
        print(f"\n{'=' * 80}")
        print("Statistical Summary by Location")
        print(f"{'=' * 80}")
        
        for stat in results:
            print(f"\nLocation: {stat['profileName']}")
            print(f"  Records: {stat['record_count']}")
            print(f"  Avg Temperature: {stat['avg_temp']:.2f}°C")
            print(f"  Min/Max Temperature: {stat['min_temp']:.2f}°C / {stat['max_temp']:.2f}°C")
            print(f"  Avg Humidity: {stat['avg_humidity']:.2f}%")
            print(f"  Avg Pressure: {stat['avg_pressure']:.6f} bar")
            
    except Error as e:
        print(f"Error fetching statistics: {e}")

def main():
    # Connect to MySQL
    connection = connect_to_mysql()
    
    if not connection:
        print("Failed to connect to MySQL. Exiting.")
        return
    
    try:
        # Wait a bit for integration to process messages
        print("Waiting 3 seconds for integration to process messages...\n")
        time.sleep(3)
        
        # 1. Fetch and display all readings
        all_readings = fetch_all_readings(connection)
        display_readings(all_readings, "All Weather Readings")
        
        # 2. Fetch readings for a specific location
        print("\n" + "=" * 80)
        location = "boston"
        print(f"Filtering by Location: {location}")
        boston_readings = fetch_by_location(connection, location)
        display_readings(boston_readings, f"Weather Readings for {location}")
        
        # 3. Fetch readings in temperature range
        print("\n" + "=" * 80)
        min_temp, max_temp = 30, 70
        print(f"Filtering by Temperature Range: {min_temp}°C - {max_temp}°C")
        temp_readings = fetch_temperature_range(connection, min_temp, max_temp)
        display_readings(temp_readings, f"Readings with Temperature {min_temp}-{max_temp}°C")
        
        # 4. Display statistics
        get_statistics(connection)
        
        print(f"\n{'=' * 80}")
        print(" Consumer finished successfully")
        print(f"{'=' * 80}\n")
        
    finally:
        if connection.is_connected():
            connection.close()
            print(" MySQL connection closed")

if __name__ == "__main__":
    main()