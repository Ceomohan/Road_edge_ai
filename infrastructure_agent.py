import time
import csv
import os

class InfrastructureAgent:
    def __init__(self):
        self.log_file = "road_damage_log.csv"
        # Create header only once
        if not os.path.exists(self.log_file) or os.stat(self.log_file).st_size == 0:
            with open(self.log_file, mode='w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["Timestamp", "Type", "Latitude", "Longitude"])

    def get_current_location(self):
        # Simulated GPS for Puducherry
        lat, lon = 11.9416, 79.8083 
        return lat, lon

    def report_damage(self, damage_type):
        lat, lon = self.get_current_location()
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        
        with open(self.log_file, mode='a', newline='') as f:
            writer = csv.writer(f)
            # variables (lat, lon) passed directly to save as numbers
            writer.writerow([timestamp, damage_type, lat, lon])
        
        print(f"[LOG] {damage_type} saved at {lat}, {lon}")