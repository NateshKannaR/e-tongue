# Hardware Communication Protocol

## Serial Communication Setup
- **Baud Rate**: 9600
- **Data Bits**: 8
- **Stop Bits**: 1
- **Parity**: None
- **Flow Control**: None

## Data Format Options

### Option 1: CSV Format
Send sensor readings as comma-separated values:
```
sweet:0.45,sour:0.23,salty:0.12,bitter:0.78,pungent:0.34,astringent:0.56
```

### Option 2: JSON Format
Send sensor readings as JSON object:
```json
{"sweet": 0.45, "sour": 0.23, "salty": 0.12, "bitter": 0.78, "pungent": 0.34, "astringent": 0.56}
```

## Commands from Software to Hardware

### Calibration Commands
- `CALIBRATE:sweet` - Calibrate sweet sensor
- `CALIBRATE:sour` - Calibrate sour sensor
- `CALIBRATE:salty` - Calibrate salty sensor
- `CALIBRATE:bitter` - Calibrate bitter sensor
- `CALIBRATE:pungent` - Calibrate pungent sensor
- `CALIBRATE:astringent` - Calibrate astringent sensor

### System Commands
- `RESET` - Reset all sensors
- `STATUS` - Get system status

## Arduino Example Code

```cpp
void setup() {
  Serial.begin(9600);
  // Initialize your sensors here
}

void loop() {
  // Read sensor values (0.0 to 1.0)
  float sweet = readSweetSensor();
  float sour = readSourSensor();
  float salty = readSaltySensor();
  float bitter = readBitterSensor();
  float pungent = readPungentSensor();
  float astringent = readAstringentSensor();
  
  // Send data in CSV format
  Serial.print("sweet:");
  Serial.print(sweet, 3);
  Serial.print(",sour:");
  Serial.print(sour, 3);
  Serial.print(",salty:");
  Serial.print(salty, 3);
  Serial.print(",bitter:");
  Serial.print(bitter, 3);
  Serial.print(",pungent:");
  Serial.print(pungent, 3);
  Serial.print(",astringent:");
  Serial.println(astringent, 3);
  
  delay(1000); // Send data every second
}
```

## Sensor Value Range
- All sensor values should be normalized to 0.0 - 1.0 range
- 0.0 = No detection
- 1.0 = Maximum detection