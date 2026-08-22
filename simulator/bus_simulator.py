class BusSimulator:
    def __init__(self, bus_id, route, speed_kmh=40, passengers=5, config=None):
        self.bus_id = bus_id
        self.route = route
        self.current_position = route["waypoints"][0]
        self.current_speed = speed_kmh
        self.current_heading = 0.0
        self.route_progress = 0.0
        self.current_waypoint_index = 0
        self.state = "MOVING"
        self.at_stop = None
        self.passengers = []

    def advance(self, dt_seconds: float):
        pass

    def apply_scenario(self, scenario_type, params):
        pass

    def get_state(self) -> dict:
        return {"state": self.state}

    def is_completed(self) -> bool:
        return False
