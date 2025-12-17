from typing import Dict, Tuple
import numpy as np
from ..ml.feature_engineering import FeatureEngineer
from ..ml.xgboost_model import XGBoostPredictor
from ..ml.lstm_model import LSTMModelWrapper
import logging

logger = logging.getLogger(__name__)

class PredictionAgent:
    """
    Agent responsible for predicting vehicle failures using ML models
    """
    
    def __init__(self):
        self.feature_engineer = FeatureEngineer()
        self.xgboost_model = XGBoostPredictor()
        self.lstm_model = None
        
        # Try to load models
        try:
            self.xgboost_model.load_model()
            logger.info("XGBoost model loaded successfully")
        except FileNotFoundError:
            logger.warning("XGBoost model not found. Train the model first.")
        
        # LSTM is optional for now
        try:
            input_size = len(self.feature_engineer.create_features({}))  
            self.lstm_model = LSTMModelWrapper(input_size)
            self.lstm_model.load_model()
            logger.info("LSTM model loaded successfully")
        except:
            logger.warning("LSTM model not available. Using XGBoost only.")
    
    async def predict(self, telemetry_data: Dict, metadata: Dict = None) -> Dict:
        """
        Predict failure probability from telemetry data
        
        Args:
            telemetry_data: Dict with keys:
                - vehicle_id, speed, engine_temperature, fuel_efficiency,
                - ambient_temperature, rpm, brake_events, anomaly_score
            metadata: Optional metadata (customer_id, location, etc.)
        
        Returns:
            Dict with prediction results:
                - risk_score: float (0-1)
                - risk_level: str (low/medium/high/critical)
                - predicted_component: str
                - confidence: float
                - model_used: str
        """
        try:
            # Feature engineering
            features = self.feature_engineer.create_features(telemetry_data)
            feature_array = np.array([features[key] for key in self.feature_engineer.feature_names])
            
            # Predict using XGBoost
            risk_score, risk_level, predicted_component = self.xgboost_model.predict(feature_array)
            
            # Calculate confidence based on risk score distribution
            confidence = self._calculate_confidence(risk_score)
            
            result = {
                "risk_score": round(risk_score, 4),
                "risk_level": risk_level,
                "predicted_component": predicted_component,
                "confidence": round(confidence, 4),
                "model_used": "xgboost",
                "vehicle_id": telemetry_data.get('vehicle_id'),
                "features": {k: round(v, 4) for k, v in features.items()}
            }
            
            logger.info(f"Prediction for vehicle {telemetry_data.get('vehicle_id')}: "
                       f"Risk={risk_score:.3f}, Level={risk_level}, Component={predicted_component}")
            
            return result
            
        except Exception as e:
            logger.error(f"Prediction failed: {str(e)}")
            raise
    
    def _calculate_confidence(self, risk_score: float) -> float:
        """
        Calculate prediction confidence
        Higher confidence when risk score is very high or very low
        """
        # U-shaped confidence curve
        confidence = 1.0 - (4 * (risk_score - 0.5) ** 2)
        return max(0.5, confidence)
