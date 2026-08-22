import time
from app.utils.geo import haversine_distance
from app.models.enums import MotionStateEnum

class ExitDetector:
    """Detects when a passenger exits a bus using GPS, motion, and cluster divergence."""

    def __init__(self, grace_period_seconds: int = 180):
        self.state = 'ON_BUS'
        self.grace_period_seconds = grace_period_seconds
        self.grace_start = None
        self.last_bus_position = None
        self.exit_position = None

    def update(self, passenger_lat: float, passenger_lon: float, passenger_speed: float, 
               passenger_motion: str, bus_lat: float, bus_lon: float, 
               bus_speed: float, bus_state: str) -> str:
               
        dist = haversine_distance(passenger_lat, passenger_lon, bus_lat, bus_lon) * 1000 # m
        now = time.time()

        if self.state == 'ON_BUS':
            if bus_state in ('STOPPED', 'ARRIVED'):
                self.state = 'BUS_STOPPED'
            elif dist > 100:
                self.state = 'CHECKING'

        elif self.state == 'BUS_STOPPED':
            if passenger_motion == 'WALKING' or (1 < passenger_speed < 6):
                self.state = 'CHECKING'
            elif dist > 50:
                self.state = 'POSSIBLE_EXIT'
            elif bus_state in ('MOVING', 'DEPARTED') and dist <= 50:
                self.state = 'ON_BUS'

        elif self.state == 'CHECKING':
            if dist > 100:
                self.state = 'POSSIBLE_EXIT'
            elif dist < 30:
                self.state = 'ON_BUS'
            # Timeout logic could go here

        elif self.state == 'POSSIBLE_EXIT':
            self.grace_start = now
            self.state = 'GRACE_PERIOD'

        elif self.state == 'GRACE_PERIOD':
            if dist < 30:
                self.state = 'ON_BUS'
            elif bus_speed > 5 and passenger_motion in ('STATIC', 'WALKING'):
                self.state = 'DIVERGED'
            elif now - (self.grace_start or now) > self.grace_period_seconds:
                self.state = 'DIVERGED'

        return self.state

    def should_end_journey(self) -> bool:
        return self.state == 'DIVERGED'

    def get_state(self) -> str:
        return self.state

    def reset(self):
        self.state = 'ON_BUS'
        self.grace_start = None
        self.last_bus_position = None
        self.exit_position = None
