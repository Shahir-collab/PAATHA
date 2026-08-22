from app.models.enums import ConfidenceLevelEnum

class ConfidenceScorer:
    """Computes confidence scores for virtual buses based on multiple evidence factors."""

    def compute_confidence(self, contributors: int, avg_accuracy: float, position_std_dev: float,
                           route_distance_km: float, speed_std_dev: float, heading_std_dev: float,
                           freshness_seconds: float, timetable_match: float = 0.5) -> dict:
        
        # 1. Contributor score
        c_score = 0.3
        if contributors >= 6: c_score = 0.95
        elif contributors >= 4: c_score = 0.8
        elif contributors >= 2: c_score = 0.6

        # 2. Accuracy score
        a_score = 0.3
        if avg_accuracy < 10: a_score = 1.0
        elif avg_accuracy <= 30: a_score = 0.7
        elif avg_accuracy <= 50: a_score = 0.5

        # 3. Agreement score (position_std_dev)
        ag_score = max(0.0, 1.0 - (position_std_dev / 100.0))

        # 4. Route match score
        r_score = 0.1
        if route_distance_km < 0.1: r_score = 1.0
        elif route_distance_km <= 0.3: r_score = 0.7
        elif route_distance_km <= 1.0: r_score = 0.4

        # 5. Freshness score
        f_score = 0.2
        if freshness_seconds < 30: f_score = 1.0
        elif freshness_seconds <= 60: f_score = 0.8
        elif freshness_seconds <= 120: f_score = 0.5

        # 6. Speed agreement
        s_score = max(0.0, 1.0 - (speed_std_dev / 20.0))

        # 7. Heading agreement
        h_score = max(0.0, 1.0 - (heading_std_dev / 90.0))

        # Weights
        score = (c_score * 0.25) + (a_score * 0.15) + (ag_score * 0.15) + \
                (r_score * 0.15) + (f_score * 0.10) + (s_score * 0.05) + \
                (h_score * 0.05) + (timetable_match * 0.10)

        level = ConfidenceLevelEnum.UNKNOWN
        if score > 0.75:
            level = ConfidenceLevelEnum.HIGH
        elif score > 0.45:
            level = ConfidenceLevelEnum.MEDIUM
        elif score > 0.2:
            level = ConfidenceLevelEnum.LOW

        return {
            'score': score,
            'level': level,
            'factors': {
                'contributor_score': c_score,
                'accuracy_score': a_score,
                'agreement_score': ag_score,
                'route_match_score': r_score,
                'freshness_score': f_score,
                'speed_agreement': s_score,
                'heading_agreement': h_score,
                'timetable_match': timetable_match
            }
        }

    def compute_eta_confidence(self, data_freshness: float, traffic_certainty: float, remaining_distance: float) -> dict:
        score = (data_freshness + traffic_certainty) / 2.0
        return {'score': score, 'level': 'MEDIUM'}
