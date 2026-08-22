from typing import List, Dict, Any, Optional

class TrafficClassifier:
    """Classifies stopped/slow bus situations as traffic, normal stop, or incident."""

    def classify(self, bus_speed: float, bus_lat: float, bus_lon: float, bus_state: str, 
                 duration_stopped_seconds: float, nearby_stop: bool, 
                 other_buses_nearby: List[Dict[str, Any]], 
                 recent_reports: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        
        classification = 'UNKNOWN'
        confidence = 0.5
        evidence = []
        message = ""

        if nearby_stop:
            classification = 'NORMAL_STOP'
            confidence = 0.9
            evidence.append("Near known bus stop")
            message = "Bus is at a stop."
        else:
            other_buses_slow = False
            if other_buses_nearby:
                avg_speed = sum(b.get('speed', 0) for b in other_buses_nearby) / len(other_buses_nearby)
                if avg_speed < 10:
                    other_buses_slow = True

            if other_buses_slow:
                classification = 'TRAFFIC_DELAY'
                confidence = 0.8
                evidence.append("Other buses slow in same area")
                message = "Bus is experiencing traffic delays."
            elif duration_stopped_seconds < 120:
                classification = 'TEMPORARY_STOP'
                confidence = 0.6
                evidence.append("Short duration stop")
                message = "Bus is momentarily stopped."
            elif 120 <= duration_stopped_seconds <= 600:
                classification = 'UNEXPECTED_STOP'
                confidence = 0.5
                evidence.append("Unexpected stop > 2 mins")
                message = "Bus is stopped unexpectedly."
            else:
                classification = 'POSSIBLE_INCIDENT'
                confidence = 0.7
                evidence.append("Prolonged stop > 10 mins")
                message = "Bus may be experiencing a breakdown or incident."

        return {
            'classification': classification,
            'confidence': confidence,
            'evidence': evidence,
            'recommended_message': message
        }
