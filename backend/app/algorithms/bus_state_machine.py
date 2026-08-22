from datetime import datetime, timezone
from typing import Tuple, Optional
from app.models.enums import BusStateEnum, EventTypeEnum

class BusStateMachine:
    """Manages bus state transitions based on speed, location, and context."""

    def __init__(self):
        self.current_state = BusStateEnum.UNKNOWN
        self.state_entered_at = datetime.now(timezone.utc)
        self.consecutive_stopped_readings = 0
        self.last_update = datetime.now(timezone.utc)

    def update(self, speed: float, lat: float, lon: float, nearby_stop: bool,
               is_on_route: bool, other_buses_speed: Optional[float],
               duration_in_state: float) -> Tuple[BusStateEnum, Optional[EventTypeEnum]]:
        
        now = datetime.now(timezone.utc)
        time_since_last_update = (now - self.last_update).total_seconds()
        self.last_update = now

        if time_since_last_update > 300:
            self._transition(BusStateEnum.OFFLINE)
            return self.current_state, None

        event = None
        new_state = self.current_state

        if self.current_state in (BusStateEnum.UNKNOWN, BusStateEnum.OFFLINE):
            new_state = BusStateEnum.MOVING if speed > 5 else BusStateEnum.STOPPED

        elif self.current_state == BusStateEnum.MOVING:
            if speed < 10 and nearby_stop:
                new_state = BusStateEnum.APPROACHING_STOP
            elif speed < 3 and not nearby_stop:
                new_state = BusStateEnum.STOPPED

        elif self.current_state == BusStateEnum.APPROACHING_STOP:
            if speed < 2:
                new_state = BusStateEnum.ARRIVED
                event = EventTypeEnum.ARRIVED_STOP
            elif speed > 15:
                new_state = BusStateEnum.MOVING

        elif self.current_state == BusStateEnum.ARRIVED:
            if speed > 5 and not nearby_stop:
                new_state = BusStateEnum.DEPARTED
                event = EventTypeEnum.DEPARTED_STOP
            elif duration_in_state > 300:
                new_state = BusStateEnum.STOPPED

        elif self.current_state == BusStateEnum.DEPARTED:
            if speed > 10:
                new_state = BusStateEnum.MOVING

        elif self.current_state == BusStateEnum.STOPPED:
            if speed > 5:
                new_state = BusStateEnum.MOVING
            elif other_buses_speed is not None and other_buses_speed < 10:
                new_state = BusStateEnum.TRAFFIC_DELAY
            elif duration_in_state > 900 and (other_buses_speed is None or other_buses_speed > 10):
                new_state = BusStateEnum.POSSIBLE_INCIDENT
            elif duration_in_state > 300:
                new_state = BusStateEnum.UNEXPECTED_STOP

        elif self.current_state == BusStateEnum.TRAFFIC_DELAY:
            if speed > 15:
                new_state = BusStateEnum.MOVING
            elif duration_in_state > 1200:
                pass # Reassess later

        elif self.current_state == BusStateEnum.UNEXPECTED_STOP:
            if speed > 5:
                new_state = BusStateEnum.MOVING
            elif duration_in_state > 900:
                new_state = BusStateEnum.POSSIBLE_INCIDENT

        elif self.current_state == BusStateEnum.POSSIBLE_INCIDENT:
            if speed > 5:
                new_state = BusStateEnum.MOVING
                
        if new_state != self.current_state:
            self._transition(new_state)

        return self.current_state, event

    def _transition(self, new_state: BusStateEnum):
        self.current_state = new_state
        self.state_entered_at = datetime.now(timezone.utc)

    def get_state(self) -> BusStateEnum:
        return self.current_state

    def get_duration_in_state(self) -> float:
        return (datetime.now(timezone.utc) - self.state_entered_at).total_seconds()

    def reset(self):
        self.current_state = BusStateEnum.UNKNOWN
        self.state_entered_at = datetime.now(timezone.utc)
        self.consecutive_stopped_readings = 0
