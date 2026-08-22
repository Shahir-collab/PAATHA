from datetime import datetime, timezone

def format_eta(minutes: float) -> str:
    """Format ETA in minutes to a human-readable string."""
    if minutes < 1:
        return "Due"
    if minutes < 60:
        return f"{int(minutes)} min"
    
    hours = int(minutes // 60)
    mins = int(minutes % 60)
    if mins == 0:
        return f"{hours} hr"
    return f"{hours} hr {mins} min"

def format_distance(km: float) -> str:
    """Format distance in km to a human-readable string."""
    if km < 1:
        return f"{int(km * 1000)} m"
    return f"{km:.1f} km"

def format_time_ago(dt: datetime) -> str:
    """Format a datetime to a relative time ago string."""
    if not dt.tzinfo:
        dt = dt.replace(tzinfo=timezone.utc)
        
    now = datetime.now(timezone.utc)
    diff = now - dt
    
    seconds = diff.total_seconds()
    if seconds < 0:
        return "just now"
        
    if seconds < 60:
        return f"{int(seconds)} sec ago"
    
    minutes = seconds / 60
    if minutes < 60:
        return f"{int(minutes)} min ago"
        
    hours = minutes / 60
    if hours < 24:
        return f"{int(hours)} hr ago"
        
    days = hours / 24
    return f"{int(days)} days ago"

def format_confidence(score: float) -> str:
    """Format confidence score to a string label."""
    if score >= 0.8:
        return "HIGH"
    elif score >= 0.5:
        return "MEDIUM"
    return "LOW"

def bus_type_display(bus_type: str) -> str:
    """Format bus type to a human-readable display string."""
    mapping = {
        "FAST_PASSENGER": "Fast Passenger",
        "SUPER_FAST": "Super Fast",
        "SUPER_EXPRESS": "Super Express",
        "SUPER_DELUXE": "Super Deluxe",
        "ORDINARY": "Ordinary",
        "TOWN_TO_TOWN": "Town to Town",
        "SWIFT_DELUXE": "Swift Deluxe",
        "SWIFT_GARUDA": "Swift Garuda (AC)",
        "MINNAL": "Minnal",
        "LOW_FLOOR_AC": "Low Floor AC",
        "LOW_FLOOR_NON_AC": "Low Floor Non-AC"
    }
    return mapping.get(bus_type, bus_type.replace("_", " ").title())
