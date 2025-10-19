#!/usr/bin/env python3
"""
Simple test script to verify TAK server connectivity.

This script attempts to send a test CoT message and reports success/failure.
Use this to verify your TAK server is reachable before running full examples.
"""

import sys
from cot_sender import CoTSender


def test_connection(host='localhost', port=8087, protocol='udp'):
    """
    Test connection to TAK server.

    Args:
        host: TAK server hostname
        port: TAK server port
        protocol: 'udp' or 'tcp'

    Returns:
        True if successful, False otherwise
    """
    print(f"Testing connection to TAK server...")
    print(f"  Host: {host}")
    print(f"  Port: {port}")
    print(f"  Protocol: {protocol.upper()}")
    print()

    try:
        sender = CoTSender(server_host=host, server_port=port, protocol=protocol)

        # Send test marker (San Francisco)
        success = sender.send_location(
            latitude=37.7749,
            longitude=-122.4194,
            callsign="CONNECTION-TEST",
            affiliation="friendly",
            stale_minutes=1  # Only show for 1 minute
        )

        if success:
            print("✓ SUCCESS: Test CoT message sent successfully!")
            print()
            print("Next steps:")
            print("  1. Check your TAK client/server for 'CONNECTION-TEST' marker")
            print("  2. Run example_usage.py for more examples")
            print("  3. Use cot_sender.py from command line or import in your scripts")
            return True
        else:
            print("✗ FAILED: Could not send test message")
            print()
            print("Troubleshooting:")
            print("  - Verify TAK server is running")
            print("  - Check host and port are correct")
            print("  - Ensure firewall allows traffic on port", port)
            print("  - Try running with --verbose flag for more details")
            return False

    except Exception as e:
        print(f"✗ ERROR: {e}")
        print()
        print("Common issues:")
        print("  - TAK server not running")
        print("  - Wrong host/port configuration")
        print("  - Network connectivity problems")
        return False


def main():
    """Run connection test with optional arguments."""
    import argparse

    parser = argparse.ArgumentParser(description='Test TAK server connection')
    parser.add_argument('--host', default='localhost', help='TAK server host')
    parser.add_argument('--port', type=int, default=8087, help='TAK server port')
    parser.add_argument('--protocol', choices=['udp', 'tcp'], default='udp',
                       help='Protocol to use')

    args = parser.parse_args()

    print("=" * 70)
    print("CoT TAK Sender - Connection Test")
    print("=" * 70)
    print()

    success = test_connection(args.host, args.port, args.protocol)

    print()
    print("=" * 70)

    return 0 if success else 1


if __name__ == '__main__':
    sys.exit(main())
