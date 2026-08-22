class CrowdEstimator:
    """Estimates crowd level based on PAATHA contributor count. NOT an exact seat count."""

    def estimate(self, contributor_count: int, bus_type: str = 'ORDINARY') -> dict:
        level = 'UNKNOWN'
        if contributor_count <= 2:
            level = 'UNKNOWN'
        elif contributor_count <= 5:
            level = 'LOW'
        elif contributor_count <= 10:
            level = 'MODERATE'
        else:
            level = 'HIGH'
            
        return {
            'level': level,
            'contributor_count': contributor_count,
            'disclaimer': "Estimated from participating PAATHA users. May not represent total passengers."
        }
