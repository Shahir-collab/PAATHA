class SimulationScenario:
    def __init__(self, name, description, duration_seconds):
        self.name = name
        self.description = description
        self.duration_seconds = duration_seconds
        self.events = []

    def get_events(self):
        return self.events
