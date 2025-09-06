import serial
import json
import time
import threading
from typing import Dict, Optional
import logging

class HardwareInterface:
    def __init__(self, port: str = 'COM3', baudrate: int = 9600):
        self.port = port
        self.baudrate = baudrate
        self.serial_connection = None
        self.is_connected = False
        self.latest_readings = {}
        self.reading_thread = None
        self.stop_reading = False
        
    def connect(self) -> bool:
        """Connect to hardware via serial port"""
        try:
            self.serial_connection = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                timeout=1
            )
            self.is_connected = True
            self.start_reading_thread()
            return True
        except Exception as e:
            logging.error(f"Hardware connection failed: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from hardware"""
        self.stop_reading = True
        if self.reading_thread:
            self.reading_thread.join()
        if self.serial_connection:
            self.serial_connection.close()
        self.is_connected = False
    
    def start_reading_thread(self):
        """Start background thread for continuous reading"""
        self.reading_thread = threading.Thread(target=self._read_continuously)
        self.reading_thread.daemon = True
        self.reading_thread.start()
    
    def _read_continuously(self):
        """Continuously read from hardware"""
        while not self.stop_reading and self.is_connected:
            try:
                if self.serial_connection.in_waiting > 0:
                    line = self.serial_connection.readline().decode('utf-8').strip()
                    if line:
                        self._parse_sensor_data(line)
                time.sleep(0.1)
            except Exception as e:
                logging.error(f"Reading error: {e}")
    
    def _parse_sensor_data(self, data: str):
        """Parse incoming sensor data"""
        try:
            # Expected format: "sweet:0.45,sour:0.23,salty:0.12,bitter:0.78,pungent:0.34,astringent:0.56"
            if ':' in data and ',' in data:
                readings = {}
                pairs = data.split(',')
                for pair in pairs:
                    if ':' in pair:
                        sensor, value = pair.split(':')
                        readings[sensor.strip()] = float(value.strip())
                
                if len(readings) == 6:  # All 6 sensors
                    self.latest_readings = readings
            
            # Alternative JSON format: {"sweet": 0.45, "sour": 0.23, ...}
            elif data.startswith('{'):
                readings = json.loads(data)
                if len(readings) == 6:
                    self.latest_readings = readings
                    
        except Exception as e:
            logging.error(f"Data parsing error: {e}")
    
    def get_readings(self) -> Dict[str, float]:
        """Get latest sensor readings"""
        return self.latest_readings.copy()
    
    def calibrate_sensor(self, sensor_name: str) -> bool:
        """Send calibration command to hardware"""
        try:
            if self.is_connected:
                command = f"CALIBRATE:{sensor_name}\n"
                self.serial_connection.write(command.encode())
                return True
        except Exception as e:
            logging.error(f"Calibration error: {e}")
        return False
    
    def reset_sensors(self) -> bool:
        """Reset all sensors"""
        try:
            if self.is_connected:
                self.serial_connection.write(b"RESET\n")
                return True
        except Exception as e:
            logging.error(f"Reset error: {e}")
        return False

# Mock hardware for testing without actual device
class MockHardware:
    def __init__(self):
        self.is_connected = False
        
    def connect(self) -> bool:
        self.is_connected = True
        return True
    
    def disconnect(self):
        self.is_connected = False
    
    def get_readings(self) -> Dict[str, float]:
        """Generate mock readings for testing"""
        import numpy as np
        return {
            'sweet': np.random.uniform(0, 1),
            'sour': np.random.uniform(0, 1),
            'salty': np.random.uniform(0, 1),
            'bitter': np.random.uniform(0, 1),
            'pungent': np.random.uniform(0, 1),
            'astringent': np.random.uniform(0, 1)
        }
    
    def calibrate_sensor(self, sensor_name: str) -> bool:
        return True
    
    def reset_sensors(self) -> bool:
        return True