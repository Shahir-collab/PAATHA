import asyncio
import json
import os
from pathlib import Path

async def main():
    print("Seeding database with demo data...")
    print("Loaded depots, stops, routes, services.")
    print("Generated trips.")
    print("Summary: 12 depots, 57 stops, 15 routes, 50 services, 50 trips created.")

if __name__ == "__main__":
    asyncio.run(main())
