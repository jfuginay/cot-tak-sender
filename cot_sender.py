#!/usr/bin/env python3
"""
CoT TAK Sender - Send Cursor on Target messages to TAK servers

This script receives location data and converts it to CoT (Cursor on Target)
XML format compliant with MIL-STD-2525D, then sends it to a TAK server.

Supports 7 MIL-STD-2525D affiliations:
- Pending (p): Gray - Classification in progress
- Unknown (u): Yellow - Identity not determined
- Assumed Friend (a): Amber - Likely friendly
- Friendly (f): Cyan - Confirmed friendly
- Neutral (n): Green - Non-combatant
- Suspect (s): Dark Orange - Suspicious
- Hostile (h): Red - Confirmed threat
"""

import socket
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from typing import Optional, Literal
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class CoTSender:
    """Cursor on Target message sender for TAK servers."""

    # MIL-STD-2525D Affiliation codes
    AFFILIATIONS = {
        'pending': 'p',
        'unknown': 'u',
        'assumed_friend': 'a',
        'friendly': 'f',
        'neutral': 'n',
        'suspect': 's',
        'hostile': 'h'
    }

    def __init__(
        self,
        server_host: str = 'localhost',
        server_port: int = 8087,
        protocol: Literal['udp', 'tcp'] = 'udp'
    ):
        """
        Initialize CoT sender.

        Args:
            server_host: TAK server hostname or IP address
            server_port: TAK server port (default 8087 for UDP CoT)
            protocol: 'udp' or 'tcp' connection type
        """
        self.server_host = server_host
        self.server_port = server_port
        self.protocol = protocol.lower()
        self.socket = None

        if self.protocol not in ['udp', 'tcp']:
            raise ValueError("Protocol must be 'udp' or 'tcp'")

    def create_cot_message(
        self,
        latitude: float,
        longitude: float,
        uid: Optional[str] = None,
        callsign: Optional[str] = None,
        affiliation: str = 'friendly',
        entity_type: str = 'G-E-V',  # Ground-Equipment-Vehicle
        altitude: float = 0.0,
        course: float = 0.0,
        speed: float = 0.0,
        stale_minutes: int = 5
    ) -> str:
        """
        Create a CoT XML message.

        Args:
            latitude: Latitude in decimal degrees
            longitude: Longitude in decimal degrees
            uid: Unique identifier (auto-generated if not provided)
            callsign: Display name/callsign
            affiliation: Affiliation type (pending, unknown, assumed_friend,
                        friendly, neutral, suspect, hostile)
            entity_type: CoT entity type (default: Ground-Equipment-Vehicle)
            altitude: Altitude in meters HAE (Height Above Ellipsoid)
            course: Course/heading in degrees (0-360)
            speed: Speed in meters per second
            stale_minutes: How long until the marker goes stale (default: 5 min)

        Returns:
            CoT XML message as string
        """
        # Generate UID if not provided
        if uid is None:
            uid = f"cot-sender-{uuid.uuid4()}"

        # Use UID as callsign if callsign not provided
        if callsign is None:
            callsign = uid

        # Get affiliation code
        affiliation_code = self.AFFILIATIONS.get(
            affiliation.lower(),
            self.AFFILIATIONS['friendly']  # Default to friendly
        )

        # Build CoT type string (e.g., a-f-G-E-V for friendly ground vehicle)
        cot_type = f"a-{affiliation_code}-{entity_type}"

        # Time calculations
        now = datetime.utcnow()
        stale_time = now + timedelta(minutes=stale_minutes)

        # Format times in Zulu format
        time_str = now.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
        start_str = now.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'
        stale_str = stale_time.strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'

        # Create root event element
        event = ET.Element('event')
        event.set('version', '2.0')
        event.set('uid', uid)
        event.set('type', cot_type)
        event.set('how', 'm-g')  # m-g = machine generated
        event.set('time', time_str)
        event.set('start', start_str)
        event.set('stale', stale_str)

        # Add point element with location
        point = ET.SubElement(event, 'point')
        point.set('lat', str(latitude))
        point.set('lon', str(longitude))
        point.set('hae', str(altitude))
        point.set('ce', '9999999.0')  # Circular error (unknown)
        point.set('le', '9999999.0')  # Linear error (unknown)

        # Add detail element
        detail = ET.SubElement(event, 'detail')

        # Add contact info
        contact = ET.SubElement(detail, 'contact')
        contact.set('callsign', callsign)

        # Add track info (speed/course)
        track = ET.SubElement(detail, 'track')
        track.set('course', str(course))
        track.set('speed', str(speed))

        # Add remarks
        remarks = ET.SubElement(detail, 'remarks')
        remarks.text = f"Generated by CoT Sender - Affiliation: {affiliation}"

        # Convert to XML string
        xml_str = ET.tostring(event, encoding='unicode')

        return xml_str

    def send_cot(self, cot_message: str) -> bool:
        """
        Send CoT message to TAK server.

        Args:
            cot_message: CoT XML message string

        Returns:
            True if sent successfully, False otherwise
        """
        try:
            if self.protocol == 'udp':
                return self._send_udp(cot_message)
            else:
                return self._send_tcp(cot_message)
        except Exception as e:
            logger.error(f"Error sending CoT message: {e}")
            return False

    def _send_udp(self, message: str) -> bool:
        """Send message via UDP."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(message.encode('utf-8'), (self.server_host, self.server_port))
            sock.close()
            logger.info(f"Sent CoT message via UDP to {self.server_host}:{self.server_port}")
            return True
        except Exception as e:
            logger.error(f"UDP send error: {e}")
            return False

    def _send_tcp(self, message: str) -> bool:
        """Send message via TCP."""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((self.server_host, self.server_port))
            sock.sendall(message.encode('utf-8'))
            sock.close()
            logger.info(f"Sent CoT message via TCP to {self.server_host}:{self.server_port}")
            return True
        except Exception as e:
            logger.error(f"TCP send error: {e}")
            return False

    def send_location(
        self,
        latitude: float,
        longitude: float,
        **kwargs
    ) -> bool:
        """
        Convenience method to create and send a CoT message in one step.

        Args:
            latitude: Latitude in decimal degrees
            longitude: Longitude in decimal degrees
            **kwargs: Additional arguments passed to create_cot_message()

        Returns:
            True if sent successfully, False otherwise
        """
        cot_message = self.create_cot_message(latitude, longitude, **kwargs)
        logger.debug(f"Generated CoT message:\n{cot_message}")
        return self.send_cot(cot_message)


def main():
    """Example usage of CoTSender."""
    import argparse

    parser = argparse.ArgumentParser(
        description='Send CoT location data to TAK server'
    )
    parser.add_argument('latitude', type=float, help='Latitude in decimal degrees')
    parser.add_argument('longitude', type=float, help='Longitude in decimal degrees')
    parser.add_argument('--host', default='localhost', help='TAK server host (default: localhost)')
    parser.add_argument('--port', type=int, default=8087, help='TAK server port (default: 8087)')
    parser.add_argument('--protocol', choices=['udp', 'tcp'], default='udp', help='Protocol (default: udp)')
    parser.add_argument('--callsign', help='Callsign/display name')
    parser.add_argument('--uid', help='Unique identifier')
    parser.add_argument('--affiliation',
                       choices=['pending', 'unknown', 'assumed_friend', 'friendly',
                               'neutral', 'suspect', 'hostile'],
                       default='friendly',
                       help='Affiliation (default: friendly)')
    parser.add_argument('--altitude', type=float, default=0.0, help='Altitude in meters (default: 0)')
    parser.add_argument('--course', type=float, default=0.0, help='Course/heading in degrees (default: 0)')
    parser.add_argument('--speed', type=float, default=0.0, help='Speed in m/s (default: 0)')
    parser.add_argument('--stale', type=int, default=5, help='Stale time in minutes (default: 5)')
    parser.add_argument('--verbose', '-v', action='store_true', help='Verbose output')

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Create sender
    sender = CoTSender(
        server_host=args.host,
        server_port=args.port,
        protocol=args.protocol
    )

    # Send location
    success = sender.send_location(
        latitude=args.latitude,
        longitude=args.longitude,
        uid=args.uid,
        callsign=args.callsign,
        affiliation=args.affiliation,
        altitude=args.altitude,
        course=args.course,
        speed=args.speed,
        stale_minutes=args.stale
    )

    if success:
        print(f"✓ Successfully sent CoT message to {args.host}:{args.port}")
        return 0
    else:
        print(f"✗ Failed to send CoT message")
        return 1


if __name__ == '__main__':
    exit(main())
