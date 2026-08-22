import argparse
import asyncio
from simulator.config import SimConfig
from simulator.engine import SimulationEngine

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--scenario", default="normal")
    parser.add_argument("--buses", type=int, default=5)
    parser.add_argument("--passengers", type=int, default=5)
    args = parser.parse_args()
    
    config = SimConfig()
    config.scenario = args.scenario
    config.num_buses = args.buses
    config.passengers_per_bus = args.passengers
    
    engine = SimulationEngine(config)
    asyncio.run(engine.run())

if __name__ == "__main__":
    main()
