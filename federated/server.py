"""
Flower Federated Learning — Server
=====================================
FedAvg strategy se model aggregation karta hai.
Multiple clients ke weights ko average karke global model banata hai.
"""

import flwr as fl
from flwr.server.strategy import FedAvg
import json
import os


def get_strategy(min_clients=3, fraction_fit=1.0, fraction_evaluate=1.0, min_evaluate_clients=2):
    """
    Create FedAvg strategy for federated learning.
    
    Args:
        min_clients: minimum clients needed per round
        fraction_fit: fraction of clients for training
        fraction_evaluate: fraction of clients for evaluation
    """
    strategy = FedAvg(
        fraction_fit=fraction_fit,
        fraction_evaluate=fraction_evaluate,
        min_fit_clients=min_clients,
        min_evaluate_clients=min_evaluate_clients,
        min_available_clients=min_clients,
    )
    return strategy


def start_server(num_rounds=5, min_clients=3, server_address="[::]:8080"):
    """
    Start Flower federated learning server.
    
    Args:
        num_rounds: number of federated training rounds
        min_clients: minimum clients to start training
        server_address: server bind address
    """
    strategy = get_strategy(min_clients=min_clients)
    
    print(f"=" * 60)
    print(f"  FEDERATED LEARNING SERVER")
    print(f"  Rounds: {num_rounds} | Min Clients: {min_clients}")
    print(f"  Address: {server_address}")
    print(f"  Strategy: FedAvg")
    print(f"=" * 60)
    
    history = fl.server.start_server(
        server_address=server_address,
        config=fl.server.ServerConfig(num_rounds=num_rounds),
        strategy=strategy,
    )
    
    # Save training history
    results = {
        'rounds': num_rounds,
        'losses_distributed': [
            (r, float(l)) for r, l in (history.losses_distributed or [])
        ],
        'metrics_distributed': {
            k: [(r, float(v)) for r, v in vals]
            for k, vals in (history.metrics_distributed or {}).items()
        } if hasattr(history, 'metrics_distributed') and history.metrics_distributed else {},
    }
    
    results_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'checkpoints')
    os.makedirs(results_dir, exist_ok=True)
    with open(os.path.join(results_dir, 'federation_results.json'), 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\nFederation complete! Results saved to checkpoints/federation_results.json")
    return history


if __name__ == "__main__":
    start_server(num_rounds=3, min_clients=2)
