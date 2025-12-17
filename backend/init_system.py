#!/usr/bin/env python3
"""
Initialization script for Predictive Maintenance System
Generates synthetic data and trains ML models
"""

import asyncio
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from utils.synthetic_data import generate_synthetic_telemetry, save_synthetic_data, load_synthetic_data
from ml.training import train_all_models
from db.database import init_db

async def main():
    print("="*60)
    print("PREDICTIVE MAINTENANCE SYSTEM - INITIALIZATION")
    print("="*60)
    
    # Initialize database
    print("\n[1/4] Initializing database...")
    await init_db()
    print("\u2713 Database initialized")
    
    # Generate synthetic data
    print("\n[2/4] Generating synthetic telemetry data...")
    df = generate_synthetic_telemetry(num_records=2000, num_vehicles=100)
    save_synthetic_data(df)
    print("\u2713 Synthetic data generated and saved")
    
    # Train ML models
    print("\n[3/4] Training ML models...")
    try:
        train_all_models(df)
        print("\u2713 ML models trained successfully")
    except Exception as e:
        print(f"\u2717 ML training failed: {e}")
        print("You can retry training later using the training script")
    
    print("\n[4/4] System initialization complete!")
    print("\n" + "="*60)
    print("You can now start the FastAPI server")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(main())
