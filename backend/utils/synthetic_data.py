import pandas as pd
import numpy as np
from datetime import datetime, timedelta, timezone
import random

def generate_synthetic_telemetry(num_records: int = 1000, num_vehicles: int = 50) -> pd.DataFrame:
    """
    Generate synthetic vehicle telemetry data
    
    Args:
        num_records: Number of telemetry records to generate
        num_vehicles: Number of unique vehicles
    
    Returns:
        DataFrame with telemetry data
    """
    np.random.seed(42)
    random.seed(42)
    
    data = []
    vehicle_ids = [f"VEH-{i:04d}" for i in range(num_vehicles)]
    
    # Anomaly types
    anomaly_types = [
        "overheating", "fuel_inefficiency", "brake_wear", 
        "engine_misfire", "electrical_fault", None
    ]
    
    start_time = datetime.now(timezone.utc) - timedelta(days=30)
    
    for i in range(num_records):
        vehicle_id = random.choice(vehicle_ids)
        timestamp = start_time + timedelta(minutes=random.randint(0, 30*24*60))
        
        # Normal operating ranges
        speed = np.random.normal(60, 20)  # km/h
        speed = max(0, min(120, speed))
        
        engine_temp = np.random.normal(90, 15)  # Celsius
        engine_temp = max(40, min(130, engine_temp))
        
        fuel_efficiency = np.random.normal(12, 3)  # km/l
        fuel_efficiency = max(5, min(20, fuel_efficiency))
        
        ambient_temp = np.random.normal(25, 8)  # Celsius
        ambient_temp = max(-5, min(45, ambient_temp))
        
        rpm = speed * random.uniform(30, 60)  # RPM roughly proportional to speed
        rpm = max(800, min(7000, rpm))
        
        brake_events = np.random.poisson(2)  # Average 2 brake events per reading
        
        # Introduce anomalies in ~20% of data
        is_anomaly = random.random() < 0.2
        
        if is_anomaly:
            anomaly_type = random.choice(anomaly_types[:-1])
            anomaly_score = random.uniform(0.6, 1.0)
            
            # Modify values based on anomaly type
            if anomaly_type == "overheating":
                engine_temp += random.uniform(20, 40)
                anomaly_score = min((engine_temp - 90) / 50, 1.0)
            elif anomaly_type == "fuel_inefficiency":
                fuel_efficiency *= random.uniform(0.5, 0.7)
                anomaly_score = min(abs(fuel_efficiency - 12) / 8, 1.0)
            elif anomaly_type == "brake_wear":
                brake_events += random.randint(5, 10)
                anomaly_score = min(brake_events / 15, 1.0)
            elif anomaly_type == "engine_misfire":
                rpm += random.uniform(500, 1500)
                anomaly_score = min((rpm - 3500) / 3000, 1.0)
            elif anomaly_type == "electrical_fault":
                # Erratic readings
                speed *= random.uniform(0.7, 1.3)
                rpm *= random.uniform(0.8, 1.2)
        else:
            anomaly_type = None
            anomaly_score = random.uniform(0.0, 0.3)
        
        record = {
            'vehicle_id': vehicle_id,
            'timestamp': timestamp,
            'speed': round(speed, 2),
            'engine_temperature': round(engine_temp, 2),
            'fuel_efficiency': round(fuel_efficiency, 2),
            'ambient_temperature': round(ambient_temp, 2),
            'rpm': round(rpm, 2),
            'brake_events': brake_events,
            'anomaly_type': anomaly_type,
            'anomaly_detected': is_anomaly,
            'anomaly_score': round(anomaly_score, 3)
        }
        
        data.append(record)
    
    df = pd.DataFrame(data)
    df = df.sort_values(['vehicle_id', 'timestamp']).reset_index(drop=True)
    
    print(f"Generated {len(df)} telemetry records for {num_vehicles} vehicles")
    print(f"Anomalies: {df['anomaly_detected'].sum()} ({df['anomaly_detected'].sum()/len(df)*100:.1f}%)")
    print(f"\nAnomaly breakdown:")
    print(df[df['anomaly_detected']]['anomaly_type'].value_counts())
    
    return df

def save_synthetic_data(df: pd.DataFrame, filepath: str = "/app/backend/data/synthetic_telemetry.csv"):
    """Save synthetic data to CSV file"""
    import os
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    df.to_csv(filepath, index=False)
    print(f"\nData saved to {filepath}")

def load_synthetic_data(filepath: str = "/app/backend/data/synthetic_telemetry.csv") -> pd.DataFrame:
    """Load synthetic data from CSV file"""
    df = pd.read_csv(filepath)
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    return df
