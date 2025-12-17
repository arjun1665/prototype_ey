#!/usr/bin/env python3
"""Quick initialization - generates data and trains models"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from utils.synthetic_data import generate_synthetic_telemetry, save_synthetic_data
from ml.training import train_xgboost_model
import asyncio
from db.database import init_db

async def main():
    print("Quick Initialization Starting...")
    
    # Init DB
    print("1. Initializing database...")
    await init_db()
    
    # Generate smaller dataset
    print("2. Generating synthetic data (500 records)...")
    df = generate_synthetic_telemetry(num_records=500, num_vehicles=50)
    save_synthetic_data(df)
    
    # Train only XGBoost (faster)
    print("3. Training XGBoost model...")
    train_xgboost_model(df)
    
    print("\nInitialization complete! Server can now handle requests.")

if __name__ == "__main__":
    asyncio.run(main())
