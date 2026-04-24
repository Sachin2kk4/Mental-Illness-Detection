"""
Flower Federated Learning — Client
=====================================
Har client apna local data use karke model train karta hai,
phir weights server ko bhejta hai. Privacy preserved!
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import flwr as fl
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from collections import OrderedDict
import numpy as np

from models.emotion_model import EmotionCNN
from utils.dummy_data import generate_dummy_face


class MentalHealthClient(fl.client.NumPyClient):
    """
    Flower client for federated training of the Emotion model.
    Each client has its own local data partition.
    """
    
    def __init__(self, model, train_loader, val_loader, client_id=0, epochs=2, lr=0.001):
        self.model = model
        self.train_loader = train_loader
        self.val_loader = val_loader
        self.client_id = client_id
        self.epochs = epochs
        self.lr = lr
        self.device = 'cpu'
        self.criterion = nn.CrossEntropyLoss()
    
    def get_parameters(self, config):
        """Return model parameters as numpy arrays."""
        return [val.cpu().numpy() for _, val in self.model.state_dict().items()]
    
    def set_parameters(self, parameters):
        """Set model parameters from numpy arrays."""
        params_dict = zip(self.model.state_dict().keys(), parameters)
        state_dict = OrderedDict(
            {k: torch.tensor(v) for k, v in params_dict}
        )
        self.model.load_state_dict(state_dict, strict=True)
    
    def fit(self, parameters, config):
        """Train model on local data and return updated parameters."""
        self.set_parameters(parameters)
        self.model.train()
        
        optimizer = torch.optim.Adam(self.model.parameters(), lr=self.lr)
        
        total_loss = 0
        n_batches = 0
        
        for epoch in range(self.epochs):
            for batch_x, batch_y in self.train_loader:
                batch_x = batch_x.to(self.device)
                batch_y = batch_y.to(self.device)
                
                optimizer.zero_grad()
                output = self.model(batch_x)
                loss = self.criterion(output, batch_y)
                loss.backward()
                optimizer.step()
                
                total_loss += loss.item()
                n_batches += 1
        
        avg_loss = total_loss / max(n_batches, 1)
        print(f"  [Client {self.client_id}] Training loss: {avg_loss:.4f}")
        
        return self.get_parameters(config={}), len(self.train_loader.dataset), {"loss": avg_loss}
    
    def evaluate(self, parameters, config):
        """Evaluate model on local validation data."""
        self.set_parameters(parameters)
        self.model.eval()
        
        total_loss = 0
        correct = 0
        total = 0
        
        with torch.no_grad():
            for batch_x, batch_y in self.val_loader:
                batch_x = batch_x.to(self.device)
                batch_y = batch_y.to(self.device)
                
                output = self.model(batch_x)
                loss = self.criterion(output, batch_y)
                
                total_loss += loss.item() * batch_y.size(0)
                _, predicted = torch.max(output, 1)
                correct += (predicted == batch_y).sum().item()
                total += batch_y.size(0)
        
        avg_loss = total_loss / max(total, 1)
        accuracy = correct / max(total, 1)
        
        print(f"  [Client {self.client_id}] Eval loss: {avg_loss:.4f}, Acc: {accuracy:.4f}")
        
        return float(avg_loss), total, {"accuracy": float(accuracy)}


def create_client_data(client_id, n_samples=50, n_classes=7):
    """
    Create dummy local data for a client.
    Each client gets a slightly different data distribution.
    """
    np.random.seed(client_id * 42)
    
    all_x = generate_dummy_face(n_samples)
    # Add client-specific noise to simulate non-IID data
    noise = torch.randn_like(all_x) * (0.1 + 0.05 * client_id)
    all_x = (all_x + noise).clamp(-1, 1)
    
    all_y = torch.randint(0, n_classes, (n_samples,))
    
    # Split 80/20
    split = int(0.8 * n_samples)
    train_dataset = TensorDataset(all_x[:split], all_y[:split])
    val_dataset = TensorDataset(all_x[split:], all_y[split:])
    
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=16, shuffle=False)
    
    return train_loader, val_loader


def start_client(client_id=0, server_address="[::]:8080"):
    """Start a single Flower client."""
    model = EmotionCNN(use_lstm=False)
    train_loader, val_loader = create_client_data(client_id, n_samples=50)
    
    client = MentalHealthClient(
        model=model,
        train_loader=train_loader,
        val_loader=val_loader,
        client_id=client_id,
        epochs=2,
        lr=0.001
    )
    
    print(f"Starting Client {client_id}...")
    fl.client.start_client(
        server_address=server_address,
        client=client.to_client()
    )


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", type=int, default=0)
    parser.add_argument("--server", type=str, default="[::]:8080")
    args = parser.parse_args()
    start_client(client_id=args.id, server_address=args.server)
