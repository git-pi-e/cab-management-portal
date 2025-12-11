#!/usr/bin/env python3
"""
Cab Management Portal - Demo Script

This script demonstrates all features of the cab management system including:
- City onboarding
- Cab registration
- Snapshot loading
- Cab booking with idle time strategy
- Trip completion
- State management
- City transfers
- Analytics (idle time, history, demand analysis)
"""

import sys
from datetime import datetime, timedelta
from src.services.city_service import CityService
from src.services.cab_service import CabService
from src.services.booking_service import BookingService
from src.services.analytics_service import AnalyticsService
from src.enums.cab_state import CabState


def print_section(title):
    """Just a formatted section header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print(f"{'='*70}\n")


def print_subsection(title):
    """Similarly a formatted subsection header."""
    print(f"\n--- {title} ---")


def main():
    """Run the complete demo."""
    print("\n" + "=" * 70)
    print("  CAB MANAGEMENT PORTAL - FULL DEMO")
    print("=" * 70)

    # SECTION 1: INITIALIZATION
    print_section("1. SYSTEM INITIALIZATION")

    print("Initializing services...")
    city_service = CityService()  # City Repository
    cab_service = CabService(city_service.city_repo)  # Cab Repository
    booking_service = BookingService(cab_service.cab_repo)  # Booking Repository
    analytics_service = AnalyticsService(
        cab_service.cab_repo, booking_service.booking_repo
    )  # Analytics Repository
    # These will be stored in DB in corresponding tables (cities, cabs, bookings) if DB is used, currently in-memory
    print("✓ All services initialized successfully")

    # SECTION 2: CITY ONBOARDING
    print_section("2. CITY ONBOARDING")

    cities = ["Delhi", "Mumbai", "Bangalore", "Pune", "Chennai"]
    city_map = {}

    for city_name in cities:
        city = city_service.onboard_city(city_name)
        city_map[city_name] = city
        print(f"✓ {city_name} onboarded (ID: {city.id[:8]}...)")

    print(f"\nTotal cities onboarded: {len(city_service.get_all_cities())}")

    # SECTION 3: CAB REGISTRATION
    print_section("3. CAB REGISTRATION")

    # Register cabs with different timestamps to simulate different idle times
    base_time = datetime.now()

    cab_data = [
        ("DL-01-AB-1234", "Toyota Innova", "Delhi", base_time - timedelta(hours=3)),
        ("DL-02-CD-5678", "Honda City", "Delhi", base_time - timedelta(hours=2)),
        ("DL-03-EF-9012", "Hyundai Creta", "Delhi", base_time - timedelta(hours=1)),
        ("MH-01-GH-3456", "Maruti Swift", "Mumbai", base_time - timedelta(hours=4)),
        ("MH-02-IJ-7890", "Toyota Fortuner", "Mumbai", base_time - timedelta(hours=2)),
        ("KA-01-KL-1234", "Honda Amaze", "Bangalore", base_time - timedelta(hours=5)),
        ("KA-02-MN-5678", "Hyundai Verna", "Bangalore", base_time - timedelta(hours=1)),
        ("MH-12-OP-9012", "Maruti Dzire", "Pune", base_time - timedelta(hours=2)),
        ("MH-26-QR-9012", "Tata Nexon", "Nanded", base_time - timedelta(hours=2)),
        ("TN-01-ST-3456", "Toyota Etios", "Chennai", base_time - timedelta(hours=3)),
        ("TN-02-UV-7890", "Honda Jazz", "Chennai", base_time - timedelta(hours=1)),
    ]

    registered_cabs = {}
    for reg_num, model, city_name, timestamp in cab_data:
        # Validate city exists before registration
        if city_name not in city_map:
            print(f"⚠ Skipping {reg_num}: City '{city_name}' not onboarded")
            continue

        cab = cab_service.register_cab(
            reg_num, model, city_map[city_name].id, timestamp
        )
        registered_cabs[reg_num] = cab
        idle_hours = (base_time - timestamp).total_seconds() / 3600
        print(
            f"✓ {reg_num} ({model}) registered in {city_name} - Idle for {idle_hours:.1f}h"
        )

    print(f"\nTotal cabs registered: {len(cab_service.get_all_cabs())}")

    # SECTION 4: SIMULATING REAL-WORLD SCENARIO
    print_section("4. SIMULATING REAL-WORLD SCENARIO")

    print("Setting up realistic cab states using proper state management...")

    # Some cabs are already on trips (use booking service properly)
    print("\nCreating ongoing trips:")
    trip1 = booking_service.book_cab(
        city_map["Delhi"].id, base_time - timedelta(minutes=15)
    )
    print(f"  ✓ Started trip in Delhi 15 min ago")

    trip2 = booking_service.book_cab(
        city_map["Mumbai"].id, base_time - timedelta(minutes=20)
    )
    print(f"  ✓ Started trip in Mumbai 20 min ago")

    # One cab needs maintenance (use business operation)
    print("\nSending cab for scheduled maintenance:")
    maintenance_cab = registered_cabs["KA-02-MN-5678"]
    cab_service.send_to_maintenance(maintenance_cab.id)
    print(f"  ✓ {maintenance_cab.registration_number} sent to MAINTENANCE")

    # Display current system state
    print("\nCurrent System State:")
    current_snapshot = cab_service.get_current_snapshot()
    for entry in current_snapshot:
        print(
            f"  {entry['registration_number']}: {entry['state'].upper()} in {entry['city_name']}"
        )

    # SECTION 5: CAB BOOKING (IDLE TIME STRATEGY)
    print_section("5. CAB BOOKING WITH IDLE TIME STRATEGY")

    print_subsection("Booking cabs in Delhi")

    # Show available cabs in Delhi before booking
    delhi_cabs = [
        c
        for c in cab_service.get_all_cabs()
        if c.current_city.id == city_map["Delhi"].id
    ]
    print("\nAvailable cabs in Delhi:")
    for cab in delhi_cabs:
        if cab.state == CabState.IDLE:
            idle_duration = cab.get_idle_duration(datetime.now())
            print(
                f"  {cab.registration_number}: IDLE for {idle_duration.total_seconds()/3600:.1f}h"
            )
        else:
            print(f"  {cab.registration_number}: {cab.state.value.upper()}")

    # Book first cab (should get longest idle)
    print("\nBooking cab in Delhi...")
    booking1 = booking_service.book_cab(city_map["Delhi"].id)
    assigned_cab1 = cab_service.get_cab(booking1.cab_id)
    print(f"✓ Booking {booking1.id[:8]}... created")
    print(f"  Assigned cab: {assigned_cab1.registration_number}")
    print(f"  (This was the longest idle cab in Delhi)")

    # Book second cab
    print("\nBooking another cab in Delhi...")
    booking2 = booking_service.book_cab(city_map["Delhi"].id)
    assigned_cab2 = cab_service.get_cab(booking2.cab_id)
    print(f"✓ Booking {booking2.id[:8]}... created")
    print(f"  Assigned cab: {assigned_cab2.registration_number}")

    # Try booking in Mumbai
    print_subsection("Booking cab in Mumbai")
    booking3 = booking_service.book_cab(city_map["Mumbai"].id)
    assigned_cab3 = cab_service.get_cab(booking3.cab_id)
    print(f"✓ Booking {booking3.id[:8]}... created")
    print(f"  Assigned cab: {assigned_cab3.registration_number}")

    # SECTION 6: TRIP COMPLETION
    print_section("6. TRIP COMPLETION")

    print(f"Completing trip for booking {booking1.id[:8]}...")
    completed_booking = booking_service.complete_trip(
        booking1.id, datetime.now() + timedelta(minutes=30)
    )
    trip_duration = completed_booking.get_trip_duration()
    print(f"✓ Trip completed")
    print(f"  Duration: {trip_duration.total_seconds()/60:.1f} minutes")
    print(f"  Cab {assigned_cab1.registration_number} is now IDLE again")

    # SECTION 7: STATE MANAGEMENT
    print_section("7. CAB STATE MANAGEMENT")

    # Send a cab to maintenance
    print_subsection("Sending cab to maintenance")
    test_cab = registered_cabs["TN-01-ST-3456"]
    print(f"Cab {test_cab.registration_number} current state: {test_cab.state.value}")

    cab_service.send_to_maintenance(test_cab.id)
    print(f"State changed to MAINTENANCE")

    # Return from maintenance
    print(f"\nReturning cab from maintenance...")
    cab_service.return_from_maintenance(test_cab.id)
    print(f"State changed to IDLE")

    # SECTION 8: CITY TRANSFER
    print_section("8. CITY TRANSFER")

    transfer_cab = registered_cabs["MH-12-OP-9012"]
    print(f"Transferring {transfer_cab.registration_number} from Pune to Mumbai...")
    print(f"  Current city: {transfer_cab.current_city.name}")

    cab_service.change_cab_city(transfer_cab.id, city_map["Mumbai"].id)
    updated_cab = cab_service.get_cab(transfer_cab.id)
    print(f"✓ Transfer complete")
    print(f"  New city: {updated_cab.current_city.name}")

    # SECTION 9: ANALYTICS - IDLE TIME
    print_section("9. ANALYTICS: IDLE TIME CALCULATION")

    analysis_cab = registered_cabs["MH-12-OP-9012"]
    print(f"Analyzing idle time for {analysis_cab.registration_number}...")

    # Calculate idle time for last 24 hours
    end_time = datetime.now()
    start_time = end_time - timedelta(hours=24)

    idle_minutes = analytics_service.get_idle_time(
        analysis_cab.id, start_time, end_time
    )

    print(
        f"✓ Idle time in last 24 hours: {idle_minutes:.1f} minutes ({idle_minutes/60:.1f} hours)"
    )

    # SECTION 10: ANALYTICS - CAB HISTORY
    print_section("10. ANALYTICS: CAB STATE HISTORY")

    history_cab = assigned_cab1  # This cab has been through multiple states
    print(f"State history for {history_cab.registration_number}:")

    history = analytics_service.get_cab_history(history_cab.id)
    for i, transition in enumerate(history, 1):
        from_state = transition.from_state.value if transition.from_state else "INITIAL"
        print(
            f"  {i}. {from_state.upper()} → {transition.to_state.value.upper()} "
            f"at {transition.timestamp.strftime('%H:%M:%S')}"
        )

    # SECTION 11: ANALYTICS - DEMAND BY CITY
    print_section("11. ANALYTICS: DEMAND BY CITY")

    print("Analyzing booking demand by city...")
    demand_by_city = analytics_service.get_demand_by_city(start_time, end_time)

    print("\nBooking demand by city:")
    for city_id, count in sorted(
        demand_by_city.items(), key=lambda x: x[1], reverse=True
    ):
        # Find city name
        city_name = next(
            (name for name, city in city_map.items() if city.id == city_id), "Unknown"
        )
        print(f"  {city_name}: {count} bookings")

    # SECTION 12: ANALYTICS - PEAK DEMAND TIMES
    print_section("12. ANALYTICS: PEAK DEMAND TIMES")

    print("Identifying peak demand hours...")
    peak_times = analytics_service.get_peak_demand_times()

    if peak_times:
        print("\nTop 5 peak demand hours:")
        for hour, count in peak_times[:5]:
            print(f"  {hour:02d}:00 - {count} bookings")
    else:
        print("No demand data available yet")

    # SECTION 13: DEMAND BY HOUR
    print_section("13. ANALYTICS: HOURLY DEMAND PATTERN")

    # Get hourly demand for Delhi
    delhi_hourly = analytics_service.get_demand_by_hour(city_id=city_map["Delhi"].id)

    if delhi_hourly:
        print(f"Hourly demand pattern for Delhi:")
        for hour in sorted(delhi_hourly.keys()):
            count = delhi_hourly[hour]
            bar = "█" * count
            print(f"  {hour:02d}:00 | {bar} ({count})")
    else:
        print("No hourly demand data for Delhi")

    # SECTION 14: COMPREHENSIVE SUMMARY
    print_section("14. SYSTEM SUMMARY")

    all_cabs = cab_service.get_all_cabs()
    state_counts = {
        CabState.IDLE: 0,
        CabState.ON_TRIP: 0,
        CabState.MAINTENANCE: 0,
        CabState.OUT_OF_SERVICE: 0,
    }

    for cab in all_cabs:
        state_counts[cab.state] += 1

    print("Current System Status:")
    print(f"  Total Cities: {len(city_service.get_all_cities())}")
    print(f"  Total Cabs: {len(all_cabs)}")
    print(f"    - IDLE: {state_counts[CabState.IDLE]}")
    print(f"    - ON_TRIP: {state_counts[CabState.ON_TRIP]}")
    print(f"    - MAINTENANCE: {state_counts[CabState.MAINTENANCE]}")
    print(f"    - OUT_OF_SERVICE: {state_counts[CabState.OUT_OF_SERVICE]}")
    print(f"  Total Bookings: {len(booking_service.get_booking_history())}")

    # FINAL MESSAGE
    print("\n" + "=" * 70)
    print("  DEMO COMPLETED SUCCESSFULLY!")
    print("  All features demonstrated:")
    print("    ✓ City onboarding")
    print("    ✓ Cab registration")
    print("    ✓ Snapshot loading")
    print("    ✓ Intelligent booking (idle time strategy)")
    print("    ✓ Trip completion")
    print("    ✓ State management")
    print("    ✓ City transfers")
    print("    ✓ Idle time analytics")
    print("    ✓ Cab history tracking")
    print("    ✓ Demand analysis by city")
    print("    ✓ Peak demand identification")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"\n❌ Error occurred: {e}", file=sys.stderr)
        import traceback

        traceback.print_exc()
        sys.exit(1)
