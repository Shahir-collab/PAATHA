import pytest

@pytest.fixture
def sample_telemetry_points():
    return [
        {'lat': 10.7749, 'lon': 76.6568, 'speed': 20, 'heading': 90, 'accuracy': 5, 'timestamp': 1600000000},
        {'lat': 10.7750, 'lon': 76.6569, 'speed': 21, 'heading': 91, 'accuracy': 6, 'timestamp': 1600000005},
        {'lat': 10.7751, 'lon': 76.6570, 'speed': 19, 'heading': 89, 'accuracy': 4, 'timestamp': 1600000010},
        {'lat': 10.7752, 'lon': 76.6571, 'speed': 22, 'heading': 92, 'accuracy': 5, 'timestamp': 1600000015},
        {'lat': 10.7753, 'lon': 76.6572, 'speed': 20, 'heading': 90, 'accuracy': 7, 'timestamp': 1600000020},
    ]

@pytest.fixture
def sample_stops():
    return [
        {'id': 'palakkad', 'name': 'Palakkad', 'lat': 10.7749, 'lon': 76.6568, 'radius_m': 100},
        {'id': 'ottapalam', 'name': 'Ottapalam', 'lat': 10.7686, 'lon': 76.3216, 'radius_m': 100},
        {'id': 'pattambi', 'name': 'Pattambi', 'lat': 10.8062, 'lon': 76.1915, 'radius_m': 100},
        {'id': 'shoranur', 'name': 'Shoranur', 'lat': 10.7634, 'lon': 76.2753, 'radius_m': 100},
    ]

@pytest.fixture
def sample_route_geometry():
    return [
        (10.7749, 76.6568),
        (10.7700, 76.5000),
        (10.7686, 76.3216),
        (10.7634, 76.2753)
    ]

@pytest.fixture
def db_session():
    # Mock db session
    pass

pytestmark = pytest.mark.asyncio
