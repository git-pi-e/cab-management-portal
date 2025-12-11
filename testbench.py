#!/usr/bin/env python3
"""
Interactive Testbench for Cab Management System

This testbench allows you to experiment with the cab management system
by adding custom scenarios and testing different operations interactively.
"""

import sys
from datetime import datetime, timedelta
from src.services import CityService, CabService, BookingService, AnalyticsService
from src.enums.cab_state import CabState


class CabManagementTestbench:
    """Interactive testbench for experimenting with the cab management system."""

    def __init__(self):
        """Initialize the testbench with all services."""
        print("\n" + "=" * 70)
        print("  CAB MANAGEMENT SYSTEM - INTERACTIVE TESTBENCH")
        print("=" * 70)
        print("\nInitializing system...")

        self.city_service = CityService()
        self.cab_service = CabService(self.city_service.city_repo)
        self.booking_service = BookingService(self.cab_service.cab_repo)
        self.analytics_service = AnalyticsService(
            self.cab_service.cab_repo, self.booking_service.booking_repo
        )

        self.cities = {}
        self.cabs = {}
        self.bookings = {}

        print("System initialized successfully!\n")

    def show_menu(self):
        """Display the main menu."""
        print("\n" + "-" * 70)
        print("MAIN MENU")
        print("-" * 70)
        print("1. Add City")
        print("2. Add Cab")
        print("3. Book Cab")
        print("4. Complete Trip")
        print("5. Maintenance Operations (Send/Return)")
        print("6. Transfer Cab to Different City")
        print("7. View System Status")
        print("8. View Analytics")
        print("9. Run Custom Scenario")
        print("0. Exit")
        print("-" * 70)

    def add_city(self):
        """Add a new city to the system."""
        print("\n--- Add City ---")
        city_name = input("Enter city name: ").strip()

        if not city_name:
            print("Error: City name cannot be empty")
            return

        try:
            city = self.city_service.onboard_city(city_name)
            self.cities[city_name] = city
            print(f"Success: {city_name} added (ID: {city.id[:8]}...)")
        except ValueError as e:
            print(f"Error: {e}")

    def add_cab(self):
        """Add a new cab to the system."""
        print("\n--- Add Cab ---")

        if not self.cities:
            print("Error: No cities available. Please add a city first.")
            return

        print("Available cities:", ", ".join(self.cities.keys()))

        reg_num = input("Enter registration number (e.g., DL-01-AB-1234): ").strip()
        model = input("Enter model (e.g., Toyota Innova): ").strip()
        city_name = input("Enter city name: ").strip()

        try:
            city_id = (
                self.cities[city_name].id if city_name in self.cities else city_name
            )
            cab = self.cab_service.register_cab(reg_num, model, city_id)
            self.cabs[reg_num] = cab
            print(f"Success: {reg_num} ({model}) registered in {city_name}")
        except ValueError as e:
            print(f"Error: {e}")

    def book_cab(self):
        """Book a cab in a city."""
        print("\n--- Book Cab ---")

        if not self.cities:
            print("Error: No cities available. Please add a city first.")
            return

        print("Available cities:", ", ".join(self.cities.keys()))
        city_name = input("Enter city name: ").strip()

        try:
            city_id = (
                self.cities[city_name].id if city_name in self.cities else city_name
            )
            booking = self.booking_service.book_cab(city_id)
            self.bookings[booking.id] = booking
            cab = self.cab_service.get_cab(booking.cab_id)
            print(f"Success: Booking created (ID: {booking.id[:8]}...)")
            print(f"  Assigned cab: {cab.registration_number}")
        except ValueError as e:
            print(f"Error: {e}")

    def _get_active_bookings(self):
        """Get list of active (incomplete) bookings."""
        active_bookings = self.booking_service.booking_repo.get_active_bookings()
        # Return as (id, booking) tuples for compatibility with existing code
        return [(booking.id, booking) for booking in active_bookings]

    def _show_active_bookings(self):
        """Display all active bookings."""
        active = self._get_active_bookings()
        if not active:
            return False

        print("Active bookings:")
        for booking_id, booking in active:
            cab = self.cab_service.get_cab(booking.cab_id)
            print(f"  {booking_id[:8]}... - Cab: {cab.registration_number}")
        return True

    def _find_booking_by_prefix(self, prefix):
        """Find booking by ID prefix."""
        for booking_id, booking in self.bookings.items():
            if booking_id.startswith(prefix):
                return booking
        return None

    def complete_trip(self):
        """Complete a trip."""
        print("\n--- Complete Trip ---")

        if not self.bookings:
            print("Error: No active bookings")
            return

        if not self._show_active_bookings():
            print("Error: No active bookings")
            return

        booking_id_short = input("Enter booking ID (first 8 chars): ").strip()

        matching_booking = self._find_booking_by_prefix(booking_id_short)
        if not matching_booking:
            print(f"Error: Booking not found")
            return

        try:
            self.booking_service.complete_trip(matching_booking.id)
            print(f"Success: Trip completed")
        except ValueError as e:
            print(f"Error: {e}")

    def change_cab_state(self):
        """Send a cab to/from maintenance."""
        print("\n--- Cab Maintenance Operations ---")

        if not self.cabs:
            print("Error: No cabs available")
            return

        print("Available cabs:")
        for reg_num, cab in self.cabs.items():
            print(f"  {reg_num}: {cab.state.value.upper()}")

        reg_num = input("Enter registration number: ").strip()

        if reg_num not in self.cabs:
            print(f"Error: Cab '{reg_num}' not found")
            return

        cab = self.cabs[reg_num]

        print("\nAvailable operations:")
        print("  1. Send to MAINTENANCE")
        print("  2. Return from MAINTENANCE")

        choice = input("Select operation (1-2): ").strip()

        try:
            if choice == "1":
                self.cab_service.send_to_maintenance(cab.id)
                print(f"Success: Cab sent to MAINTENANCE")
            elif choice == "2":
                self.cab_service.return_from_maintenance(cab.id)
                print(f"Success: Cab returned to IDLE")
            else:
                print("Error: Invalid choice")
        except ValueError as e:
            print(f"Error: {e}")

    def transfer_cab(self):
        """Transfer a cab to a different city."""
        print("\n--- Transfer Cab ---")

        if not self.cabs:
            print("Error: No cabs available")
            return

        print("Available cabs:")
        for reg_num, cab in self.cabs.items():
            print(f"  {reg_num}: Currently in {cab.current_city.name}")

        reg_num = input("Enter registration number: ").strip()

        if reg_num not in self.cabs:
            print(f"Error: Cab '{reg_num}' not found")
            return

        print("Available cities:", ", ".join(self.cities.keys()))
        city_name = input("Enter destination city: ").strip()

        # Let the service handle validation
        try:
            city_id = (
                self.cities[city_name].id if city_name in self.cities else city_name
            )
            self.cab_service.change_cab_city(self.cabs[reg_num].id, city_id)
            print(f"Success: Cab transferred to {city_name}")
        except ValueError as e:
            print(f"Error: {e}")

    def view_status(self):
        """View current system status."""
        print("\n--- System Status ---")
        print(f"Total Cities: {len(self.cities)}")
        print(f"Total Cabs: {len(self.cabs)}")
        print(f"Total Bookings: {len(self.bookings)}")

        if self.cabs:
            print("\nCab Status:")
            state_counts = {state: 0 for state in CabState}
            for cab in self.cabs.values():
                state_counts[cab.state] += 1

            for state, count in state_counts.items():
                if count > 0:
                    print(f"  {state.value.upper()}: {count}")

    def view_analytics(self):
        """View analytics."""
        print("\n--- Analytics ---")

        if not self.cabs:
            print("No cabs available for analytics")
            return

        print("\n1. Cab Idle Time")
        print("2. Cab History")
        print("3. Demand by City")
        print("4. Peak Demand Times")

        choice = input("Select option (1-4): ").strip()

        if choice == "1":
            self._show_idle_time()
        elif choice == "2":
            self._show_cab_history()
        elif choice == "3":
            self._show_demand_by_city()
        elif choice == "4":
            self._show_peak_times()
        else:
            print("Invalid choice")

    def _show_idle_time(self):
        """Show idle time for a cab."""
        print("\nAvailable cabs:", ", ".join(self.cabs.keys()))
        reg_num = input("Enter registration number: ").strip()

        if reg_num not in self.cabs:
            print(f"Error: Cab '{reg_num}' not found")
            return

        hours = int(input("Enter hours to analyze (e.g., 24): ").strip())

        end_time = datetime.now()
        start_time = end_time - timedelta(hours=hours)

        idle_minutes = self.analytics_service.get_idle_time(
            self.cabs[reg_num].id, start_time, end_time
        )

        print(
            f"\nIdle time in last {hours} hours: {idle_minutes:.1f} minutes ({idle_minutes/60:.1f} hours)"
        )

    def _show_cab_history(self):
        """Show state history for a cab."""
        print("\nAvailable cabs:", ", ".join(self.cabs.keys()))
        reg_num = input("Enter registration number: ").strip()

        if reg_num not in self.cabs:
            print(f"Error: Cab '{reg_num}' not found")
            return

        history = self.analytics_service.get_cab_history(self.cabs[reg_num].id)

        print(f"\nState history for {reg_num}:")
        for i, transition in enumerate(history, 1):
            from_state = (
                transition.from_state.value if transition.from_state else "INITIAL"
            )
            print(
                f"  {i}. {from_state.upper()} -> {transition.to_state.value.upper()} "
                f"at {transition.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"
            )

    def _show_demand_by_city(self):
        """Show demand by city."""
        hours = int(input("Enter hours to analyze (e.g., 24): ").strip())

        end_time = datetime.now()
        start_time = end_time - timedelta(hours=hours)

        demand = self.analytics_service.get_demand_by_city(start_time, end_time)

        print(f"\nDemand in last {hours} hours:")
        for city_id, count in sorted(demand.items(), key=lambda x: x[1], reverse=True):
            city_name = next(
                (name for name, city in self.cities.items() if city.id == city_id),
                "Unknown",
            )
            print(f"  {city_name}: {count} bookings")

    def _show_peak_times(self):
        """Show peak demand times."""
        peak_times = self.analytics_service.get_peak_demand_times()

        if not peak_times:
            print("\nNo booking data available")
            return

        print("\nPeak demand hours:")
        for hour, count in peak_times[:5]:
            print(f"  {hour:02d}:00 - {count} bookings")

    def run_custom_scenario(self):
        """Run a predefined custom scenario."""
        print("\n--- Custom Scenario ---")
        print("This will set up a sample scenario with cities, cabs, and bookings.")

        confirm = input("Continue? (y/n): ").strip().lower()
        if confirm != "y":
            return

        # Add cities
        for city_name in ["Delhi", "Mumbai", "Bangalore"]:
            try:
                city = self.city_service.onboard_city(city_name)
                self.cities[city_name] = city
                print(f"Added city: {city_name}")
            except ValueError:
                pass

        # Add cabs
        cab_data = [
            ("DL-01-AB-1234", "Toyota Innova", "Delhi"),
            ("DL-02-CD-5678", "Honda City", "Delhi"),
            ("MH-01-GH-3456", "Maruti Swift", "Mumbai"),
        ]

        for reg_num, model, city_name in cab_data:
            try:
                cab = self.cab_service.register_cab(
                    reg_num, model, self.cities[city_name].id
                )
                self.cabs[reg_num] = cab
                print(f"Added cab: {reg_num} in {city_name}")
            except ValueError:
                pass

        # Create some bookings
        for city_name in ["Delhi", "Mumbai"]:
            try:
                booking = self.booking_service.book_cab(self.cities[city_name].id)
                self.bookings[booking.id] = booking
                print(f"Created booking in {city_name}")
            except ValueError:
                pass

        print("\nCustom scenario setup complete!")

    def run(self):
        """Run the interactive testbench."""
        while True:
            self.show_menu()
            choice = input("\nEnter your choice: ").strip()

            if choice == "1":
                self.add_city()
            elif choice == "2":
                self.add_cab()
            elif choice == "3":
                self.book_cab()
            elif choice == "4":
                self.complete_trip()
            elif choice == "5":
                self.change_cab_state()
            elif choice == "6":
                self.transfer_cab()
            elif choice == "7":
                self.view_status()
            elif choice == "8":
                self.view_analytics()
            elif choice == "9":
                self.run_custom_scenario()
            elif choice == "0":
                print("\nExiting testbench. Goodbye!")
                break
            else:
                print("Invalid choice. Please try again.")


if __name__ == "__main__":
    try:
        testbench = CabManagementTestbench()
        testbench.run()
    except KeyboardInterrupt:
        print("\n\nTestbench interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nError: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
