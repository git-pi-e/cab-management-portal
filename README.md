# Cab Management Portal

A Python-based cab management system with intelligent allocation, state tracking, and analytics.

## Installation

```bash
# Install dependencies
pip install -r requirements.txt
```

## Usage

### Run Demo
```bash
python main.py
```

### Run Tests
```bash
python -m pytest tests/ -v

# With coverage
python -m pytest tests/ --cov=src --cov-report=html
```

### Interactive Testbench
```bash
python testbench.py
```

## Quick Start

```python
from src.services import CityService, CabService, BookingService

# Initialize services
city_service = CityService()
cab_service = CabService(city_service.city_repo)
booking_service = BookingService(cab_service.cab_repo)

# Onboard city
city = city_service.onboard_city("Delhi")

# Register cab
cab = cab_service.register_cab("DL-01-AB-1234", "Toyota Innova", city.id)

# Book cab
booking = booking_service.book_cab(city.id)

# Complete trip
booking_service.complete_trip(booking.id)
```
