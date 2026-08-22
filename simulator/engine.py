import asyncio

class SimulationEngine:
    def __init__(self, config):
        self.config = config

    async def run(self):
        print("Simulation running...")

    def _setup_buses(self) -> list:
        return []

    def _setup_passengers(self, buses: list) -> dict:
        return {}

    def _print_status(self, buses, tick):
        pass
