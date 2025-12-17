import xgboost as xgb
import numpy as np
import pickle
import os
from typing import Dict, Tuple
from pathlib import Path

class XGBoostPredictor:
    """XGBoost model for failure prediction"""
    
    def __init__(self, model_path: str = None):
        self.model = None
        self.model_path = model_path or "/app/backend/ml/models/xgboost_model.pkl"
        Path(self.model_path).parent.mkdir(parents=True, exist_ok=True)
        
    def train(self, X_train: np.ndarray, y_train: np.ndarray, 
              X_val: np.ndarray = None, y_val: np.ndarray = None):
        """
        Train XGBoost model
        
        Args:
            X_train: Training features (n_samples, n_features)
            y_train: Training labels (failure probability 0-1)
            X_val: Validation features
            y_val: Validation labels
        """
        # XGBoost parameters optimized for failure prediction
        params = {
            'objective': 'binary:logistic',
            'max_depth': 6,
            'learning_rate': 0.1,
            'n_estimators': 100,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'gamma': 0.1,
            'min_child_weight': 1,
            'random_state': 42
        }
        
        self.model = xgb.XGBClassifier(**params)
        
        # Train with early stopping if validation set provided
        if X_val is not None and y_val is not None:
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                verbose=False
            )
        else:
            self.model.fit(X_train, y_train)
        
        # Save model
        self.save_model()
        print(f"XGBoost model trained and saved to {self.model_path}")
        
    def predict(self, X: np.ndarray) -> Tuple[float, str, str]:
        """
        Predict failure probability and component
        
        Args:
            X: Feature vector (n_features,) or matrix (n_samples, n_features)
        
        Returns:
            Tuple of (risk_score, risk_level, predicted_component)
        """
        if self.model is None:
            self.load_model()
        
        # Ensure 2D array
        if X.ndim == 1:
            X = X.reshape(1, -1)
        
        # Get probability of failure
        risk_score = float(self.model.predict_proba(X)[0][1])
        
        # Determine risk level
        if risk_score >= 0.8:
            risk_level = "critical"
        elif risk_score >= 0.6:
            risk_level = "high"
        elif risk_score >= 0.4:
            risk_level = "medium"
        else:
            risk_level = "low"
        
        # Predict component (simplified - based on feature importance)
        predicted_component = self._predict_component(X[0], risk_score)
        
        return risk_score, risk_level, predicted_component
    
    def _predict_component(self, features: np.ndarray, risk_score: float) -> str:
        """
        Predict which component is likely to fail
        Based on feature analysis
        """
        # Feature indices: 0-speed, 1-engine_temp, 2-fuel_eff, 3-ambient_temp, 
        # 4-rpm, 5-brake_events, 6-anomaly_score, etc.
        
        if len(features) < 7:
            return "general"
        
        # Temperature-related issues
        if features[1] > 0.8 or features[7] > 0.6:  # engine_temp_norm or temp_stress
            return "cooling_system"
        
        # Fuel efficiency issues
        if features[2] < 0.4 or features[10] > 0.5:  # fuel_eff_norm or fuel_anomaly
            return "fuel_system"
        
        # Brake-related issues
        if features[5] > 0.6 or features[9] > 0.5:  # brake_events_norm or brake_intensity
            return "brake_system"
        
        # RPM/Engine issues
        if features[4] > 0.8 or features[8] > 0.7:  # rpm_norm or rpm_speed_ratio
            return "engine"
        
        # High anomaly score
        if features[6] > 0.7:
            return "electrical_system"
        
        return "general"
    
    def save_model(self):
        """Save model to disk"""
        with open(self.model_path, 'wb') as f:
            pickle.dump(self.model, f)
    
    def load_model(self):
        """Load model from disk"""
        if os.path.exists(self.model_path):
            with open(self.model_path, 'rb') as f:
                self.model = pickle.load(f)
        else:
            raise FileNotFoundError(f"Model not found at {self.model_path}. Please train the model first.")
    
    def get_feature_importance(self) -> Dict[str, float]:
        """Get feature importance scores"""
        if self.model is None:
            self.load_model()
        
        return dict(zip(
            [f"feature_{i}" for i in range(len(self.model.feature_importances_))],
            self.model.feature_importances_
        ))
