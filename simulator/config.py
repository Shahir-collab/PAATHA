class SimConfig:
    num_buses: int = 5
    passengers_per_bus: int = 5
    update_interval: float = 5.0
    gps_noise_meters: float = 15.0
    speed_noise_kmh: float = 5.0
    heading_noise_degrees: float = 10.0
    api_base_url: str = "http://localhost:8000"
    scenario: str = "normal"
    demo_city: str = "palakkad"
    simulation_speed: float = 1.0
    include_outlier_probability: float = 0.02
    passenger_exit_probability: float = 0.01
