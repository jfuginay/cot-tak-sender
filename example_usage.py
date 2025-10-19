#!/usr/bin/env python3
"""
Example usage of CoT TAK Sender

This script demonstrates various ways to use the CoTSender class
for sending location data to a TAK server.
"""

from cot_sender import CoTSender
import time
import random


def example_1_simple_location():
    """Example 1: Send a simple location marker."""
    print("\n=== Example 1: Simple Location ===")

    sender = CoTSender(server_host='localhost', server_port=8087)

    # Send a friendly marker in San Francisco
    success = sender.send_location(
        latitude=37.7749,
        longitude=-122.4194,
        callsign="SF-UNIT-1",
        affiliation="friendly"
    )

    if success:
        print("✓ Sent friendly marker to San Francisco")
    else:
        print("✗ Failed to send marker")


def example_2_all_affiliations():
    """Example 2: Demonstrate all 7 affiliations."""
    print("\n=== Example 2: All Affiliations ===")

    sender = CoTSender(server_host='localhost', server_port=8087)

    # Base location (San Francisco area)
    base_lat = 37.7749
    base_lon = -122.4194

    affiliations = [
        ('pending', 'PENDING-1'),
        ('unknown', 'UNKNOWN-1'),
        ('assumed_friend', 'ASSUMED-1'),
        ('friendly', 'FRIENDLY-1'),
        ('neutral', 'NEUTRAL-1'),
        ('suspect', 'SUSPECT-1'),
        ('hostile', 'HOSTILE-1')
    ]

    for i, (affiliation, callsign) in enumerate(affiliations):
        # Spread markers around base location
        lat = base_lat + (i * 0.01)  # ~1km spacing
        lon = base_lon + (i * 0.01)

        success = sender.send_location(
            latitude=lat,
            longitude=lon,
            callsign=callsign,
            affiliation=affiliation
        )

        print(f"  {affiliation:15} - {callsign:12} - {'✓ Sent' if success else '✗ Failed'}")
        time.sleep(0.5)  # Small delay between sends


def example_3_moving_vehicle():
    """Example 3: Simulate a moving vehicle with updates."""
    print("\n=== Example 3: Moving Vehicle ===")

    sender = CoTSender(server_host='localhost', server_port=8087)

    # Starting location
    lat = 37.7749
    lon = -122.4194
    course = 45.0  # Northeast
    speed = 15.0   # 15 m/s (~34 mph)

    print("Sending 5 position updates for moving vehicle...")

    for i in range(5):
        # Update position (very simplified - moves ~0.001 deg per update)
        lat += 0.001
        lon += 0.001

        success = sender.send_location(
            latitude=lat,
            longitude=lon,
            callsign="TRUCK-1",
            affiliation="friendly",
            altitude=10.0,
            course=course,
            speed=speed
        )

        print(f"  Update {i+1}: lat={lat:.4f}, lon={lon:.4f} - {'✓ Sent' if success else '✗ Failed'}")
        time.sleep(2)  # Wait 2 seconds between updates


def example_4_team_markers():
    """Example 4: Send multiple team member markers."""
    print("\n=== Example 4: Team Markers ===")

    sender = CoTSender(server_host='localhost', server_port=8087)

    team = [
        {"callsign": "ALPHA-1", "lat": 37.7749, "lon": -122.4194, "alt": 0},
        {"callsign": "ALPHA-2", "lat": 37.7759, "lon": -122.4184, "alt": 5},
        {"callsign": "ALPHA-3", "lat": 37.7739, "lon": -122.4204, "alt": 3},
        {"callsign": "BRAVO-1", "lat": 37.7769, "lon": -122.4174, "alt": 7},
        {"callsign": "CHARLIE-1", "lat": 37.7729, "lon": -122.4214, "alt": 2},
    ]

    print(f"Sending {len(team)} team member locations...")

    for member in team:
        success = sender.send_location(
            latitude=member["lat"],
            longitude=member["lon"],
            callsign=member["callsign"],
            affiliation="friendly",
            altitude=member["alt"]
        )

        print(f"  {member['callsign']:12} - {'✓ Sent' if success else '✗ Failed'}")
        time.sleep(0.3)


def example_5_threat_tracking():
    """Example 5: Track multiple threats with different affiliations."""
    print("\n=== Example 5: Threat Tracking ===")

    sender = CoTSender(server_host='localhost', server_port=8087)

    threats = [
        {
            "callsign": "HOSTILE-1",
            "lat": 37.7800,
            "lon": -122.4100,
            "affiliation": "hostile",
            "speed": 20.0,
            "course": 180.0
        },
        {
            "callsign": "SUSPECT-1",
            "lat": 37.7850,
            "lon": -122.4050,
            "affiliation": "suspect",
            "speed": 10.0,
            "course": 270.0
        },
        {
            "callsign": "UNKNOWN-1",
            "lat": 37.7900,
            "lon": -122.4000,
            "affiliation": "unknown",
            "speed": 5.0,
            "course": 90.0
        }
    ]

    print("Tracking threat contacts...")

    for threat in threats:
        success = sender.send_location(
            latitude=threat["lat"],
            longitude=threat["lon"],
            callsign=threat["callsign"],
            affiliation=threat["affiliation"],
            speed=threat["speed"],
            course=threat["course"]
        )

        status = "✓ Sent" if success else "✗ Failed"
        print(f"  {threat['callsign']:12} ({threat['affiliation']:12}) - {status}")
        time.sleep(0.5)


def example_6_custom_cot_message():
    """Example 6: Create and inspect CoT message before sending."""
    print("\n=== Example 6: Custom CoT Message ===")

    sender = CoTSender(server_host='localhost', server_port=8087)

    # Create CoT message without sending
    cot_xml = sender.create_cot_message(
        latitude=37.7749,
        longitude=-122.4194,
        callsign="CUSTOM-1",
        affiliation="friendly",
        uid="my-custom-uid-123",
        altitude=100.0,
        speed=25.0,
        course=315.0,
        stale_minutes=10
    )

    print("Generated CoT XML:")
    print("-" * 70)
    print(cot_xml)
    print("-" * 70)

    # Now send it
    success = sender.send_cot(cot_xml)
    print(f"\nSend result: {'✓ Success' if success else '✗ Failed'}")


def example_7_different_protocols():
    """Example 7: Demonstrate UDP and TCP protocols."""
    print("\n=== Example 7: Different Protocols ===")

    location = {
        "lat": 37.7749,
        "lon": -122.4194,
        "callsign": "PROTOCOL-TEST"
    }

    # Send via UDP
    print("Sending via UDP...")
    udp_sender = CoTSender(protocol='udp')
    udp_success = udp_sender.send_location(**location)
    print(f"  UDP: {'✓ Success' if udp_success else '✗ Failed'}")

    time.sleep(1)

    # Send via TCP
    print("Sending via TCP...")
    tcp_sender = CoTSender(protocol='tcp')
    tcp_success = tcp_sender.send_location(**location)
    print(f"  TCP: {'✓ Success' if tcp_success else '✗ Failed'}")


def example_8_random_patrol():
    """Example 8: Simulate random patrol route."""
    print("\n=== Example 8: Random Patrol Route ===")

    sender = CoTSender(server_host='localhost', server_port=8087)

    # Starting location
    lat = 37.7749
    lon = -122.4194

    print("Simulating 10-point patrol route...")

    for i in range(10):
        # Random movement
        lat += random.uniform(-0.005, 0.005)
        lon += random.uniform(-0.005, 0.005)
        course = random.uniform(0, 360)
        speed = random.uniform(2, 15)

        success = sender.send_location(
            latitude=lat,
            longitude=lon,
            callsign="PATROL-1",
            affiliation="friendly",
            course=course,
            speed=speed
        )

        status = "✓" if success else "✗"
        print(f"  Point {i+1:2d}: {lat:.5f}, {lon:.5f}, hdg={course:3.0f}° spd={speed:4.1f}m/s {status}")
        time.sleep(1.5)


def main():
    """Run all examples."""
    print("=" * 70)
    print("CoT TAK Sender - Example Usage")
    print("=" * 70)
    print("\nNOTE: Make sure your TAK server is running on localhost:8087")
    print("Press Ctrl+C to stop at any time")

    try:
        # Run examples
        example_1_simple_location()
        time.sleep(2)

        example_2_all_affiliations()
        time.sleep(2)

        example_3_moving_vehicle()
        time.sleep(2)

        example_4_team_markers()
        time.sleep(2)

        example_5_threat_tracking()
        time.sleep(2)

        example_6_custom_cot_message()
        time.sleep(2)

        example_7_different_protocols()
        time.sleep(2)

        example_8_random_patrol()

        print("\n" + "=" * 70)
        print("All examples completed!")
        print("=" * 70)

    except KeyboardInterrupt:
        print("\n\nExamples interrupted by user")
    except Exception as e:
        print(f"\n\nError: {e}")
        import traceback
        traceback.print_exc()


if __name__ == '__main__':
    main()
