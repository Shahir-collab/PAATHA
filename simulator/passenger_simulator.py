import random

class PassengerSimulator:
    def __init__(self, passenger_id, session_id, bus_simulator):
        self.passenger_id = passenger_id
        self.session_id = session_id
        self.bus_simulator = bus_simulator
        self.on_bus = True
        self.journey_id = None
        self.gps_noise_meters = 15.0
        self.accuracy = 10.0

    def get_telemetry(self, bus_lat, bus_lon, bus_speed, bus_heading) -> dict:
        return {
            "latitude": bus_lat,
            "longitude": bus_lon,
            "speed": bus_speed,
            "heading": bus_heading,
            "accuracy": self.accuracy,
            "timestamp": ""
        }

    def exit_bus(self, bus_lat, bus_lon):
        self.on_bus = False

    def get_exit_telemetry(self) -> dict:
        return {}
