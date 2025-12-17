import pandas as pd
import numpy as np
from typing import Dict, List

class FeatureEngineer:
    """Feature engineering pipeline for predictive maintenance"""
    
    def __init__(self):
        self.feature_names = []
    
    def create_features(self, telemetry_data: Dict) -> Dict[str, float]:
        """
        Create engineered features from raw telemetry data
        
        Args:
            telemetry_data: Raw telemetry with keys:
                - speed, engine_temperature, fuel_efficiency, ambient_temperature
                - rpm, brake_events, anomaly_score
        
        Returns:
            Dictionary of engineered features
        """
        features = {}
        
        # Basic features (normalized)
        features['speed_norm'] = telemetry_data.get('speed', 0) / 120.0
        features['engine_temp_norm'] = telemetry_data.get('engine_temperature', 0) / 150.0
        features['fuel_eff_norm'] = telemetry_data.get('fuel_efficiency', 0) / 20.0
        features['ambient_temp_norm'] = telemetry_data.get('ambient_temperature', 0) / 50.0
        features['rpm_norm'] = telemetry_data.get('rpm', 0) / 8000.0
        features['brake_events_norm'] = min(telemetry_data.get('brake_events', 0) / 10.0, 1.0)
        features['anomaly_score'] = telemetry_data.get('anomaly_score', 0)
        
        # Derived features
        # Temperature stress: high engine temp relative to ambient
        engine_temp = telemetry_data.get('engine_temperature', 0)
        ambient_temp = telemetry_data.get('ambient_temperature', 0)
        features['temp_stress'] = max(0, (engine_temp - ambient_temp - 50) / 50.0)
        
        # Performance efficiency: RPM vs Speed ratio
        speed = telemetry_data.get('speed', 0)
        rpm = telemetry_data.get('rpm', 0)
        features['rpm_speed_ratio'] = (rpm / (speed + 1)) / 100.0
        
        # Braking intensity
        brake_events = telemetry_data.get('brake_events', 0)
        features['brake_intensity'] = brake_events * features['speed_norm']
        
        # Fuel efficiency anomaly
        fuel_eff = telemetry_data.get('fuel_efficiency', 0)
        expected_fuel_eff = 15.0  # baseline
        features['fuel_anomaly'] = abs(fuel_eff - expected_fuel_eff) / expected_fuel_eff
        
        # Composite stress score
        features['composite_stress'] = (
            features['temp_stress'] * 0.3 +
            features['brake_intensity'] * 0.2 +
            features['fuel_anomaly'] * 0.2 +
            features['rpm_speed_ratio'] * 0.15 +
            features['anomaly_score'] * 0.15
        )
        
        self.feature_names = list(features.keys())
        return features
    
    def create_features_batch(self, telemetry_list: List[Dict]) -> np.ndarray:
        """
        Create features for a batch of telemetry data
        
        Returns:
            Numpy array of shape (n_samples, n_features)
        """
        feature_dicts = [self.create_features(t) for t in telemetry_list]
        if not feature_dicts:
            return np.array([])
        
        # Convert to numpy array
        feature_matrix = np.array([[f[key] for key in self.feature_names] 
                                   for f in feature_dicts])
        return feature_matrix
    
    def get_feature_names(self) -> List[str]:
        return self.feature_names
