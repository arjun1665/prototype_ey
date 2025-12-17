import torch
import torch.nn as nn
import numpy as np
import os
from typing import Tuple
from pathlib import Path

class LSTMPredictor(nn.Module):
    """LSTM/GRU model for time-series prediction"""
    
    def __init__(self, input_size: int, hidden_size: int = 64, num_layers: int = 2, dropout: float = 0.2):
        super(LSTMPredictor, self).__init__()
        
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        
        # GRU layers for temporal pattern learning
        self.gru = nn.GRU(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True
        )
        
        # Fully connected layers
        self.fc1 = nn.Linear(hidden_size, 32)
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(dropout)
        self.fc2 = nn.Linear(32, 1)
        self.sigmoid = nn.Sigmoid()
        
    def forward(self, x):
        """
        Forward pass
        
        Args:
            x: Input tensor of shape (batch_size, sequence_length, input_size)
        
        Returns:
            Output tensor of shape (batch_size, 1) - failure probability
        """
        # GRU forward pass
        gru_out, hidden = self.gru(x)
        
        # Take the last output
        last_output = gru_out[:, -1, :]
        
        # Fully connected layers
        out = self.fc1(last_output)
        out = self.relu(out)
        out = self.dropout(out)
        out = self.fc2(out)
        out = self.sigmoid(out)
        
        return out

class LSTMModelWrapper:
    """Wrapper for LSTM model training and inference"""
    
    def __init__(self, input_size: int, model_path: str = None):
        self.input_size = input_size
        self.model = LSTMPredictor(input_size)
        self.model_path = model_path or "/app/backend/ml/models/lstm_model.pth"
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(self.device)
        
        Path(self.model_path).parent.mkdir(parents=True, exist_ok=True)
        
    def train(self, X_train: np.ndarray, y_train: np.ndarray, 
              X_val: np.ndarray = None, y_val: np.ndarray = None,
              epochs: int = 50, batch_size: int = 32, lr: float = 0.001):
        """
        Train LSTM model
        
        Args:
            X_train: Training sequences (n_samples, sequence_length, n_features)
            y_train: Training labels (n_samples,)
            X_val: Validation sequences
            y_val: Validation labels
            epochs: Number of training epochs
            batch_size: Batch size
            lr: Learning rate
        """
        # Convert to tensors
        X_train_tensor = torch.FloatTensor(X_train).to(self.device)
        y_train_tensor = torch.FloatTensor(y_train).unsqueeze(1).to(self.device)
        
        # Loss and optimizer
        criterion = nn.BCELoss()
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        
        # Training loop
        self.model.train()
        for epoch in range(epochs):
            total_loss = 0
            num_batches = len(X_train_tensor) // batch_size
            
            for i in range(num_batches):
                start_idx = i * batch_size
                end_idx = start_idx + batch_size
                
                batch_X = X_train_tensor[start_idx:end_idx]
                batch_y = y_train_tensor[start_idx:end_idx]
                
                # Forward pass
                outputs = self.model(batch_X)
                loss = criterion(outputs, batch_y)
                
                # Backward pass
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()
                
                total_loss += loss.item()
            
            avg_loss = total_loss / num_batches if num_batches > 0 else 0
            
            # Validation
            if X_val is not None and y_val is not None and epoch % 10 == 0:
                val_loss = self._validate(X_val, y_val, criterion)
                print(f"Epoch [{epoch+1}/{epochs}], Train Loss: {avg_loss:.4f}, Val Loss: {val_loss:.4f}")
            elif epoch % 10 == 0:
                print(f"Epoch [{epoch+1}/{epochs}], Train Loss: {avg_loss:.4f}")
        
        # Save model
        self.save_model()
        print(f"LSTM model trained and saved to {self.model_path}")
    
    def _validate(self, X_val: np.ndarray, y_val: np.ndarray, criterion) -> float:
        """Validate model on validation set"""
        self.model.eval()
        with torch.no_grad():
            X_val_tensor = torch.FloatTensor(X_val).to(self.device)
            y_val_tensor = torch.FloatTensor(y_val).unsqueeze(1).to(self.device)
            
            outputs = self.model(X_val_tensor)
            val_loss = criterion(outputs, y_val_tensor).item()
        
        self.model.train()
        return val_loss
    
    def predict(self, X: np.ndarray) -> float:
        """
        Predict failure probability
        
        Args:
            X: Input sequence (sequence_length, n_features) or (1, sequence_length, n_features)
        
        Returns:
            Failure probability (0-1)
        """
        self.model.eval()
        with torch.no_grad():
            # Ensure 3D array
            if X.ndim == 2:
                X = X.reshape(1, X.shape[0], X.shape[1])
            
            X_tensor = torch.FloatTensor(X).to(self.device)
            output = self.model(X_tensor)
            
            return float(output.cpu().numpy()[0][0])
    
    def save_model(self):
        """Save model to disk"""
        torch.save({
            'model_state_dict': self.model.state_dict(),
            'input_size': self.input_size
        }, self.model_path)
    
    def load_model(self):
        """Load model from disk"""
        if os.path.exists(self.model_path):
            checkpoint = torch.load(self.model_path, map_location=self.device)
            self.model.load_state_dict(checkpoint['model_state_dict'])
            self.model.eval()
        else:
            raise FileNotFoundError(f"Model not found at {self.model_path}. Please train the model first.")
