class AccuracyMetrics:
    """Tracks accuracy metrics for PAATHA algorithms."""

    def __init__(self):
        self.location_errors = []
        self.matches = []
        self.stops = []
        self.etas = []

    def record_location_accuracy(self, predicted_lat: float, predicted_lon: float, actual_lat: float, actual_lon: float):
        from app.utils.geo import haversine_distance
        dist = haversine_distance(predicted_lat, predicted_lon, actual_lat, actual_lon) * 1000
        self.location_errors.append(dist)

    def record_bus_match(self, predicted_service: str, actual_service: str, correct: bool):
        self.matches.append(correct)

    def record_stop_detection(self, detected: bool, actual: bool, true_positive: bool, false_positive: bool, false_negative: bool):
        self.stops.append((true_positive, false_positive, false_negative))

    def record_eta_accuracy(self, predicted_minutes: float, actual_minutes: float):
        self.etas.append(abs(predicted_minutes - actual_minutes))

    def get_metrics(self) -> dict:
        return {
            'avg_location_error_m': sum(self.location_errors) / len(self.location_errors) if self.location_errors else 0,
            'match_accuracy': sum(self.matches) / len(self.matches) if self.matches else 0
        }
