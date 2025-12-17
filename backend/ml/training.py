import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from .feature_engineering import FeatureEngineer
from .xgboost_model import XGBoostPredictor
from .lstm_model import LSTMModelWrapper
from typing import Tuple

def prepare_training_data(telemetry_df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    """
    Prepare training data from telemetry dataframe
    
    Args:
        telemetry_df: DataFrame with telemetry data
    
    Returns:
        Tuple of (X, y) where X is features and y is labels
    """
    feature_engineer = FeatureEngineer()
    
    # Convert DataFrame to list of dictionaries
    telemetry_list = telemetry_df.to_dict('records')
    
    # Create features
    X = feature_engineer.create_features_batch(telemetry_list)
    
    # Create labels (failure indicator)
    # If anomaly_detected is True or anomaly_score > 0.5, label as 1 (failure risk)
    y = ((telemetry_df['anomaly_detected'] == True) | 
         (telemetry_df['anomaly_score'] > 0.5)).astype(int).values
    
    return X, y

def train_xgboost_model(telemetry_df: pd.DataFrame):
    """
    Train XGBoost model on telemetry data
    
    Args:
        telemetry_df: DataFrame with telemetry data
    """
    print("Preparing training data...")
    X, y = prepare_training_data(telemetry_df)
    
    print(f"Training data shape: X={X.shape}, y={y.shape}")
    print(f"Failure cases: {y.sum()}/{len(y)} ({y.sum()/len(y)*100:.1f}%)")
    
    # Split data
    X_train, X_val, y_train, y_val = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print("Training XGBoost model...")
    xgb_model = XGBoostPredictor()
    xgb_model.train(X_train, y_train, X_val, y_val)
    
    print("XGBoost training complete!")
    return xgb_model

def prepare_sequence_data(telemetry_df: pd.DataFrame, sequence_length: int = 10) -> Tuple[np.ndarray, np.ndarray]:
    """
    Prepare sequence data for LSTM training
    
    Args:
        telemetry_df: DataFrame with telemetry data sorted by time
        sequence_length: Length of input sequences
    
    Returns:
        Tuple of (X_sequences, y) where X is 3D array (n_samples, seq_len, n_features)
    """
    feature_engineer = FeatureEngineer()
    
    # Group by vehicle_id
    sequences = []
    labels = []
    
    for vehicle_id in telemetry_df['vehicle_id'].unique():
        vehicle_data = telemetry_df[telemetry_df['vehicle_id'] == vehicle_id].sort_values('timestamp')
        
        # Create features for all records
        telemetry_list = vehicle_data.to_dict('records')
        features = feature_engineer.create_features_batch(telemetry_list)
        
        # Create sequences
        for i in range(len(features) - sequence_length):
            sequences.append(features[i:i+sequence_length])
            
            # Label is whether there's a failure in the next step
            next_record = vehicle_data.iloc[i+sequence_length]
            label = 1 if (next_record['anomaly_detected'] or next_record['anomaly_score'] > 0.5) else 0
            labels.append(label)
    
    X_sequences = np.array(sequences)
    y = np.array(labels)
    
    return X_sequences, y

def train_lstm_model(telemetry_df: pd.DataFrame, sequence_length: int = 10):
    """
    Train LSTM model on telemetry sequences
    
    Args:
        telemetry_df: DataFrame with telemetry data
        sequence_length: Length of input sequences
    """
    print("Preparing sequence data for LSTM...")
    X_sequences, y = prepare_sequence_data(telemetry_df, sequence_length)
    
    print(f"Sequence data shape: X={X_sequences.shape}, y={y.shape}")
    print(f"Failure cases: {y.sum()}/{len(y)} ({y.sum()/len(y)*100:.1f}%)")
    
    if len(X_sequences) == 0:
        print("Not enough data for sequence training. Skipping LSTM training.")
        return None
    
    # Split data
    X_train, X_val, y_train, y_val = train_test_split(
        X_sequences, y, test_size=0.2, random_state=42
    )
    
    print("Training LSTM model...")
    input_size = X_sequences.shape[2]  # number of features
    lstm_model = LSTMModelWrapper(input_size)
    lstm_model.train(X_train, y_train, X_val, y_val, epochs=30, batch_size=16)
    
    print("LSTM training complete!")
    return lstm_model

def train_all_models(telemetry_df: pd.DataFrame):
    """
    Train both XGBoost and LSTM models
    
    Args:
        telemetry_df: DataFrame with telemetry data
    """
    print("=" * 50)
    print("TRAINING PREDICTIVE MAINTENANCE MODELS")
    print("=" * 50)
    
    # Train XGBoost
    xgb_model = train_xgboost_model(telemetry_df)
    
    print("\n" + "=" * 50)
    
    # Train LSTM
    lstm_model = train_lstm_model(telemetry_df)
    
    print("\n" + "=" * 50)
    print("ALL MODELS TRAINED SUCCESSFULLY!")
    print("=" * 50)
    
    return xgb_model, lstm_model
