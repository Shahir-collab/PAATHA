import math
from app.utils.geo import bearing, haversine_distance, point_in_geofence, point_to_line_distance


def test_haversine_distance_known_points():
    # Palakkad to Thrissur approx 54-62 km straight line
    dist = haversine_distance(10.7867, 76.6548, 10.5276, 76.2144)
    assert 50.0 < dist < 65.0


def test_haversine_distance_zero():
    assert haversine_distance(9.9816, 76.2999, 9.9816, 76.2999) == 0.0


def test_bearing_north_and_east():
    b_north = bearing(10.0, 76.0, 11.0, 76.0)
    assert math.isclose(b_north, 0.0, abs_tol=0.5)
    b_east = bearing(10.0, 76.0, 10.0, 77.0)
    assert 89.0 < b_east < 91.0


def test_point_in_geofence():
    assert point_in_geofence(10.0, 76.0, 10.0, 76.0, 100.0) is True
    assert point_in_geofence(10.5, 76.5, 10.0, 76.0, 100.0) is False


def test_point_to_line_distance():
    d = point_to_line_distance(10.0, 76.0, [(10.0, 75.9), (10.0, 76.1)])
    assert d < 0.05
