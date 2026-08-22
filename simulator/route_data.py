ROUTES = [
    {
        "name": "PALAKKAD_TO_SHORANUR",
        "origin": "Palakkad",
        "destination": "Shoranur",
        "stops": [
            {"name": "Palakkad", "lat": 10.7867, "lon": 76.6548},
            {"name": "Ottapalam", "lat": 10.7750, "lon": 76.3794},
            {"name": "Pattambi", "lat": 10.8035, "lon": 76.1912},
            {"name": "Shoranur", "lat": 10.7620, "lon": 76.2740}
        ],
        "waypoints": [
            [10.7867, 76.6548],
            [10.7800, 76.5000],
            [10.7750, 76.3794],
            [10.7900, 76.2500],
            [10.8035, 76.1912],
            [10.7800, 76.2300],
            [10.7620, 76.2740]
        ]
    },
    {
        "name": "PALAKKAD_TO_KOZHIKODE",
        "origin": "Palakkad",
        "destination": "Kozhikode",
        "stops": [
            {"name": "Palakkad", "lat": 10.7867, "lon": 76.6548},
            {"name": "Ottapalam", "lat": 10.7750, "lon": 76.3794},
            {"name": "Shoranur", "lat": 10.7620, "lon": 76.2740},
            {"name": "Tirur", "lat": 10.9120, "lon": 75.9225},
            {"name": "Malappuram", "lat": 11.0510, "lon": 76.0711},
            {"name": "Kozhikode", "lat": 11.2588, "lon": 75.7804}
        ],
        "waypoints": [
            [10.7867, 76.6548],
            [10.7750, 76.3794],
            [10.7620, 76.2740],
            [10.9120, 75.9225],
            [11.0510, 76.0711],
            [11.2588, 75.7804]
        ]
    }
]

def get_route(name: str) -> dict:
    for r in ROUTES:
        if r["name"] == name:
            return r
    return None

def get_all_routes() -> list:
    return ROUTES

def get_routes_for_city(city: str) -> list:
    return ROUTES
