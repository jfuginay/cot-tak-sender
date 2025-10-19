# CoT TAK Sender

A Python script to receive location data, convert it to CoT (Cursor on Target) XML format compliant with MIL-STD-2525D, and send it to a TAK (Team Awareness Kit) server.

## Features

- **MIL-STD-2525D Compliant**: Supports all 7 standard affiliations
- **Flexible Protocol Support**: UDP or TCP communication
- **Simple API**: Easy to use programmatically or via command line
- **No External Dependencies**: Uses only Python standard library
- **Localhost & Network Ready**: Works with local or remote TAK servers

## Installation

```bash
# Clone or download this project
cd cot-tak-sender

# No dependencies to install - uses Python standard library only!
# Optional: Install optional dependencies if needed
# pip install -r requirements.txt
```

## Quick Start

### Command Line Usage

Send a friendly marker at a specific location:

```bash
python3 cot_sender.py 37.7749 -122.4194 --callsign "SF-1" --affiliation friendly
```

### Python API Usage

```python
from cot_sender import CoTSender

# Create sender (default: localhost:8087 UDP)
sender = CoTSender(server_host='localhost', server_port=8087, protocol='udp')

# Send a location
sender.send_location(
    latitude=37.7749,
    longitude=-122.4194,
    callsign="MyUnit",
    affiliation="friendly",
    altitude=100.0,
    speed=5.5
)
```

## MIL-STD-2525D Affiliations

The script supports 7 standard affiliations:

| Affiliation | Code | Color | Description |
|------------|------|-------|-------------|
| `pending` | p | Gray | Classification in progress |
| `unknown` | u | Yellow | Identity not determined |
| `assumed_friend` | a | Amber/Orange | Likely friendly |
| `friendly` | f | Cyan/Blue | Confirmed friendly |
| `neutral` | n | Green | Non-combatant |
| `suspect` | s | Dark Orange | Suspicious |
| `hostile` | h | Red | Confirmed threat |

## Command Line Arguments

### Required Arguments

- `latitude` - Latitude in decimal degrees (e.g., 37.7749)
- `longitude` - Longitude in decimal degrees (e.g., -122.4194)

### Optional Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--host` | string | localhost | TAK server hostname or IP |
| `--port` | integer | 8087 | TAK server port |
| `--protocol` | udp/tcp | udp | Connection protocol |
| `--callsign` | string | auto | Display name/callsign |
| `--uid` | string | auto | Unique identifier (UUID) |
| `--affiliation` | string | friendly | Affiliation type (see table above) |
| `--altitude` | float | 0.0 | Altitude in meters HAE |
| `--course` | float | 0.0 | Course/heading (0-360 degrees) |
| `--speed` | float | 0.0 | Speed in meters per second |
| `--stale` | integer | 5 | Marker stale time in minutes |
| `--verbose` / `-v` | flag | false | Enable verbose logging |

## Usage Examples

### Example 1: Basic Location

Send a friendly marker in San Francisco:

```bash
python3 cot_sender.py 37.7749 -122.4194
```

### Example 2: Moving Vehicle

Send a moving vehicle with speed and course:

```bash
python3 cot_sender.py 37.7749 -122.4194 \
  --callsign "TRUCK-1" \
  --affiliation friendly \
  --altitude 15.0 \
  --speed 12.5 \
  --course 270
```

### Example 3: Hostile Contact

Report a hostile contact:

```bash
python3 cot_sender.py 37.7800 -122.4100 \
  --callsign "HOSTILE-1" \
  --affiliation hostile \
  --host 192.168.1.100 \
  --port 8087
```

### Example 4: Unknown Aircraft

Track an unknown aircraft at altitude:

```bash
python3 cot_sender.py 37.7900 -122.4000 \
  --callsign "AIRCRAFT-UNK" \
  --affiliation unknown \
  --altitude 1500.0 \
  --speed 75.0 \
  --course 180
```

### Example 5: TCP Connection

Send via TCP instead of UDP:

```bash
python3 cot_sender.py 37.7749 -122.4194 \
  --protocol tcp \
  --host 192.168.1.50 \
  --port 8087
```

### Example 6: Verbose Logging

Enable debug output to see the generated XML:

```bash
python3 cot_sender.py 37.7749 -122.4194 --verbose
```

## Python API Examples

### Example 1: Multiple Locations

```python
from cot_sender import CoTSender

sender = CoTSender(server_host='localhost', server_port=8087)

locations = [
    {"lat": 37.7749, "lon": -122.4194, "callsign": "UNIT-1"},
    {"lat": 37.7800, "lon": -122.4100, "callsign": "UNIT-2"},
    {"lat": 37.7850, "lon": -122.4000, "callsign": "UNIT-3"}
]

for loc in locations:
    sender.send_location(
        latitude=loc["lat"],
        longitude=loc["lon"],
        callsign=loc["callsign"],
        affiliation="friendly"
    )
```

### Example 2: GPS Tracking Loop

```python
from cot_sender import CoTSender
import time

sender = CoTSender()

def get_gps_location():
    # Replace with actual GPS reading
    return {"lat": 37.7749, "lon": -122.4194, "alt": 10.0, "speed": 5.0}

while True:
    gps = get_gps_location()
    sender.send_location(
        latitude=gps["lat"],
        longitude=gps["lon"],
        altitude=gps["alt"],
        speed=gps["speed"],
        callsign="TRACKER-1"
    )
    time.sleep(10)  # Update every 10 seconds
```

### Example 3: Create Custom CoT Message

```python
from cot_sender import CoTSender

sender = CoTSender(server_host='192.168.1.100')

# Create CoT message without sending
cot_xml = sender.create_cot_message(
    latitude=37.7749,
    longitude=-122.4194,
    callsign="CUSTOM",
    affiliation="neutral",
    entity_type="G-E-V",  # Ground-Equipment-Vehicle
    altitude=50.0,
    course=90.0,
    speed=10.0,
    stale_minutes=10
)

print(cot_xml)

# Send it later
sender.send_cot(cot_xml)
```

## CoT Message Format

The script generates CoT XML messages in this format:

```xml
<event version="2.0" uid="cot-sender-12345" type="a-f-G-E-V" how="m-g"
       time="2025-10-18T19:30:00.000Z" start="2025-10-18T19:30:00.000Z"
       stale="2025-10-18T19:35:00.000Z">
  <point lat="37.7749" lon="-122.4194" hae="0.0" ce="9999999.0" le="9999999.0"/>
  <detail>
    <contact callsign="MyUnit"/>
    <track course="0.0" speed="0.0"/>
    <remarks>Generated by CoT Sender - Affiliation: friendly</remarks>
  </detail>
</event>
```

### CoT Type String Format

Format: `a-{affiliation}-{entity_type}`

Examples:
- `a-f-G-E-V` - Friendly Ground Equipment Vehicle
- `a-h-G-E-V` - Hostile Ground Equipment Vehicle
- `a-u-A-F-F` - Unknown Air Fixed-Wing
- `a-n-G-E-V` - Neutral Ground Equipment Vehicle

## TAK Server Configuration

### Default Ports

- **UDP CoT**: 8087
- **TCP CoT**: 8087
- **SSL/TLS**: 8089

### Testing with Local TAK Server

If you're running a TAK server locally (localhost):

```bash
# Default configuration works out of the box
python3 cot_sender.py 37.7749 -122.4194
```

### Connecting to Network TAK Server

```bash
# Replace with your TAK server IP
python3 cot_sender.py 37.7749 -122.4194 --host 192.168.1.100
```

## Troubleshooting

### Connection Issues

If messages aren't appearing on your TAK server:

1. **Check server is running**: Ensure TAK server is active and listening
2. **Verify port**: Default is 8087 for CoT (check your server config)
3. **Check firewall**: Make sure port 8087 UDP/TCP is open
4. **Network connectivity**: Ping the TAK server IP to verify connection
5. **Use verbose mode**: Run with `--verbose` to see detailed logs

### Common Errors

**"Connection refused"** - TAK server not running or wrong port

```bash
# Try different port
python3 cot_sender.py 37.7749 -122.4194 --port 8088
```

**"No route to host"** - Network connectivity issue

```bash
# Verify server IP is reachable
ping 192.168.1.100
```

**Messages not visible** - Wrong affiliation or map filter

```bash
# Try different affiliation
python3 cot_sender.py 37.7749 -122.4194 --affiliation unknown
```

## Integration Examples

### Integration with GPS Receiver

```python
# Example with gpsd (requires gpsd-py3 package)
from cot_sender import CoTSender
import gpsd

gpsd.connect()
sender = CoTSender()

while True:
    packet = gpsd.get_current()
    if packet.mode >= 2:  # 2D fix or better
        sender.send_location(
            latitude=packet.lat,
            longitude=packet.lon,
            altitude=packet.alt or 0.0,
            speed=packet.hspeed or 0.0,
            course=packet.track or 0.0,
            callsign="GPS-TRACKER"
        )
```

### Integration with JSON Input

```python
import json
from cot_sender import CoTSender

sender = CoTSender()

# Read location from JSON
with open('location.json', 'r') as f:
    data = json.load(f)

sender.send_location(
    latitude=data['latitude'],
    longitude=data['longitude'],
    callsign=data.get('callsign', 'JSON-INPUT'),
    affiliation=data.get('affiliation', 'friendly')
)
```

### Integration with REST API

```python
from flask import Flask, request, jsonify
from cot_sender import CoTSender

app = Flask(__name__)
sender = CoTSender()

@app.route('/send_location', methods=['POST'])
def send_location():
    data = request.json
    success = sender.send_location(
        latitude=data['lat'],
        longitude=data['lon'],
        callsign=data.get('callsign'),
        affiliation=data.get('affiliation', 'friendly')
    )
    return jsonify({"success": success})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

## License

This project is provided as-is for use with TAK systems.

## Related Projects

- **AffiliPro**: ATAK plugin for dynamic affiliation changes
- **TAK Server**: Team Awareness Kit server
- **ATAK**: Android Team Awareness Kit

## Support

For issues or questions, please refer to:
- CoT specification: Cursor on Target documentation
- TAK documentation: TAK.gov
- MIL-STD-2525D: Military symbology standards
