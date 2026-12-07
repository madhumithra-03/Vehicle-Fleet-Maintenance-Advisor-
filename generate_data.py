
import pandas as pd
import random
from datetime import date, timedelta

random.seed(42)

vehicles = []

vehicle_types = ["Bus", "Van", "Car"]
service_types = ["Oil change", "Brake", "Tyre", "General"]

for i in range(1, 101):

    service_date = date.today() - timedelta(
        days=random.randint(30, 240)
    )

    odometer_km = random.randint(10000, 150000)

    current_km = odometer_km + random.randint(500, 15000)

    vehicle = {
        "vehicle_id": f"V{i:03d}",
        "vehicle_type": random.choice(vehicle_types),
        "service_date": service_date,
        "odometer_km": odometer_km,
        "current_km": current_km,
        "service_type": random.choice(service_types),
        "cost": random.randint(1000, 15000)
    }

    vehicles.append(vehicle)

df = pd.DataFrame(vehicles)

df.to_csv("data/fleet_service.csv", index=False)

print("Dataset created successfully!")
print("Total vehicles:", len(df))
print(df.head())
