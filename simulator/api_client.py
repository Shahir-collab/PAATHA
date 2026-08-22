class SimulatorAPIClient:
    def __init__(self, base_url: str):
        self.base_url = base_url

    async def register_passenger(self, session_id: str) -> str:
        return "token"

    async def start_journey(self, token: str, session_id: str) -> str:
        return "journey_id"

    async def send_telemetry(self, token: str, journey_id: str, telemetry: dict):
        pass

    async def send_telemetry_batch(self, token: str, journey_id: str, points: list):
        pass

    async def end_journey(self, token: str, journey_id: str, reason: str):
        pass

    async def get_live_buses(self) -> list:
        return []

    async def submit_report(self, token: str, report: dict):
        pass
