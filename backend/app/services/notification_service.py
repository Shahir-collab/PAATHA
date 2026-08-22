from app.core.websocket_manager import ws_manager

class NotificationService:
    """Creates and delivers notifications to users."""

    async def notify_bus_approaching(self, user_id, bus, stop, eta_minutes, db_session):
        msg = f"Your {bus.get('bus_type', 'bus')} bus is approximately {eta_minutes} mins away."
        await self._create_notification(user_id, 'APPROACHING', 'Bus Approaching', msg, {}, db_session)

    async def notify_bus_arriving(self, user_id, bus, stop, db_session):
        msg = f"Your {bus.get('bus_type', 'bus')} bus is arriving at {stop.get('name', 'your stop')}."
        await self._create_notification(user_id, 'ARRIVING', 'Bus Arriving', msg, {}, db_session)

    async def notify_delay(self, user_id, bus, delay_minutes, db_session):
        msg = f"Your bus is running approximately {delay_minutes} minutes late."
        await self._create_notification(user_id, 'DELAY', 'Service Delay', msg, {}, db_session)

    async def notify_journey_end(self, user_id, journey, db_session):
        msg = "Your journey has ended. Thank you for contributing to PAATHA."
        await self._create_notification(user_id, 'JOURNEY_END', 'Journey Ended', msg, {}, db_session)

    async def notify_possible_incident(self, user_id, bus, db_session):
        msg = "Possible service disruption detected on your route."
        await self._create_notification(user_id, 'INCIDENT', 'Service Alert', msg, {}, db_session)

    async def _create_notification(self, user_id, type_, title, body, data, db_session):
        # Persist to DB logic here
        # Broadcast
        await ws_manager.send_personal_message(f"{title}: {body}", str(user_id))
