import os
import glob
import json
import csv
from google.cloud import pubsub_v1
import time

# Set up authentication and get project ID from service account JSON
json_files = glob.glob('*.json')
credentials_path = json_files[0]
os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path

# Read project ID from service account JSON
with open(credentials_path, 'r') as f:
    credentials_data = json.load(f)
    project_id = credentials_data['project_id']

# Configuration
topic_name = "weather-readings-storage"

# Create publisher
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path(project_id, topic_name)

print(f"Publishing to topic: {topic_path}")
print("This will store data in MySQL via Integration Connector\n")

def is_valid_number(value):
    """Check if a value can be converted to float"""
    try:
        float(value)
        return True
    except (ValueError, TypeError):
        return False

# Read and publish CSV records
try:
    with open('Labels.csv', 'r') as csv_file:
        csv_reader = csv.DictReader(csv_file)
        
        message_count = 0
        skipped_count = 0
        
        for row_num, row in enumerate(csv_reader, start=2):  # start=2 because row 1 is header
            # Check for missing or invalid values
            if not all([
                row.get('time', '').strip(),
                row.get('profileName', '').strip(),
                is_valid_number(row.get('temperature', '')),
                is_valid_number(row.get('humidity', '')),
                is_valid_number(row.get('pressure', ''))
            ]):
                skipped_count += 1
                print(f"   Skipping row {row_num}: Missing or invalid data")
                print(f"    Data: {row}")
                continue
            
            message_count += 1
            
            try:
                # Create record with auto-increment ID
                record_dict = {
                    "ID": message_count,
                    "time": int(float(row['time'])),
                    "profileName": row['profileName'].strip(),
                    "temperature": float(row['temperature']),
                    "humidity": float(row['humidity']),
                    "pressure": float(row['pressure'])
                }
                
                # Serialize dictionary to JSON string, then to bytes
                message_json = json.dumps(record_dict)
                message_bytes = message_json.encode('utf-8')
                
                # Publish message to topic
                future = publisher.publish(topic_path, message_bytes)
                message_id = future.result()
                
                print(f"Published message {message_count}: {record_dict['profileName']} "
                      f"at {record_dict['time']} - Temp: {record_dict['temperature']:.2f}°C")
                
                # Small delay to avoid overwhelming the connector
                time.sleep(0.1)
                
            except Exception as e:
                print(f"  Error processing row {row_num}: {e}")
                print(f"    Data: {row}")
                skipped_count += 1
                continue
            
        print(f"\n{'=' * 60}")
        print(f"  Total messages published: {message_count}")
        print(f"   Total rows skipped: {skipped_count}")
        print(f"{'=' * 60}")
        print("Data is being stored in MySQL via Integration Connector")
        print("Wait a few seconds for the connector to process all messages")
        
except FileNotFoundError:
    print("Error: Labels.csv file not found!")
except Exception as e:
    print(f"Error occurred: {e}")