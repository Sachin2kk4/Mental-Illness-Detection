"""
Federation Simulation Runner
==============================
Ek hi machine pe 3 clients + 1 server simulate karta hai.
Low-end system ke liye optimized — sequential execution option bhi hai.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import subprocess
import time
import json
import signal
import numpy as np


def run_simulation_subprocess(num_clients=3, num_rounds=3):
    """
    Run federated learning simulation using subprocesses.
    Starts server, then launches client processes.
    """
    project_root = os.path.dirname(os.path.dirname(__file__))
    server_script = os.path.join(project_root, 'federated', 'server.py')
    client_script = os.path.join(project_root, 'federated', 'client.py')
    
    print("=" * 60)
    print("  FEDERATED LEARNING SIMULATION")
    print(f"  Clients: {num_clients} | Rounds: {num_rounds}")
    print("=" * 60)
    
    # Start server
    print("\n[1/2] Starting Flower server...")
    server_env = os.environ.copy()
    server_env['PYTHONPATH'] = project_root
    server_proc = subprocess.Popen(
        [sys.executable, server_script],
        cwd=project_root,
        env=server_env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    
    time.sleep(3)  # Wait for server to start
    
    # Start clients
    print(f"\n[2/2] Starting {num_clients} clients...")
    client_procs = []
    for i in range(num_clients):
        time.sleep(1)
        proc = subprocess.Popen(
            [sys.executable, client_script, "--id", str(i)],
            cwd=project_root,
            env=server_env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        client_procs.append(proc)
        print(f"  Client {i} started (PID: {proc.pid})")
    
    # Wait for completion
    print("\nWaiting for federation to complete...")
    for proc in client_procs:
        proc.wait()
    server_proc.wait()
    
    print("\n✅ Federation simulation complete!")


def run_simulation_inline(num_clients=3, num_rounds=3):
    """
    Run a simplified inline simulation without subprocesses.
    Better for low-end systems — runs everything in one process.
    """
    import torch
    import torch.nn as nn
    from collections import OrderedDict
    from models.emotion_model import EmotionCNN
    from federated.client import create_client_data
    
    print("=" * 60)
    print("  INLINE FEDERATED LEARNING SIMULATION")
    print(f"  Clients: {num_clients} | Rounds: {num_rounds}")
    print("  Strategy: FedAvg (manual implementation)")
    print("=" * 60)
    
    # Initialize global model
    global_model = EmotionCNN(use_lstm=False)
    criterion = nn.CrossEntropyLoss()
    
    # Create client data partitions
    client_data = []
    for i in range(num_clients):
        train_loader, val_loader = create_client_data(i, n_samples=50)
        client_data.append((train_loader, val_loader))
        print(f"  Client {i}: {len(train_loader.dataset)} train, {len(val_loader.dataset)} val samples")
    
    # Track metrics
    history = {
        'rounds': [],
        'global_loss': [],
        'global_accuracy': [],
        'client_metrics': [],
    }
    
    # Federated training loop
    for round_num in range(1, num_rounds + 1):
        print(f"\n{'─' * 50}")
        print(f"  ROUND {round_num}/{num_rounds}")
        print(f"{'─' * 50}")
        
        # Get global model parameters
        global_params = [val.clone() for val in global_model.state_dict().values()]
        global_keys = list(global_model.state_dict().keys())
        
        # Collect updated parameters from each client
        all_client_params = []
        all_client_sizes = []
        round_client_metrics = []
        
        for client_id, (train_loader, val_loader) in enumerate(client_data):
            # Create local model copy
            local_model = EmotionCNN(use_lstm=False)
            local_state = OrderedDict(
                {k: v.clone() for k, v in zip(global_keys, global_params)}
            )
            local_model.load_state_dict(local_state)
            local_model.train()
            
            # Local training (2 epochs)
            optimizer = torch.optim.Adam(local_model.parameters(), lr=0.001)
            total_loss = 0
            n_batches = 0
            
            for epoch in range(2):
                for batch_x, batch_y in train_loader:
                    optimizer.zero_grad()
                    output = local_model(batch_x)
                    loss = criterion(output, batch_y)
                    loss.backward()
                    optimizer.step()
                    total_loss += loss.item()
                    n_batches += 1
            
            avg_loss = total_loss / max(n_batches, 1)
            
            # Local evaluation
            local_model.eval()
            correct = 0
            total = 0
            with torch.no_grad():
                for batch_x, batch_y in val_loader:
                    output = local_model(batch_x)
                    _, pred = torch.max(output, 1)
                    correct += (pred == batch_y).sum().item()
                    total += batch_y.size(0)
            
            accuracy = correct / max(total, 1)
            print(f"  Client {client_id}: loss={avg_loss:.4f}, acc={accuracy:.4f}")
            
            # Collect parameters
            local_params = [val.clone() for val in local_model.state_dict().values()]
            all_client_params.append(local_params)
            all_client_sizes.append(len(train_loader.dataset))
            round_client_metrics.append({
                'client_id': client_id,
                'loss': round(avg_loss, 4),
                'accuracy': round(accuracy, 4)
            })
        
        # FedAvg aggregation — weighted average by dataset size
        total_size = sum(all_client_sizes)
        new_global_params = []
        for param_idx in range(len(global_params)):
            weighted_sum = torch.zeros_like(global_params[param_idx])
            for client_idx in range(num_clients):
                weight = all_client_sizes[client_idx] / total_size
                weighted_sum += weight * all_client_params[client_idx][param_idx]
            new_global_params.append(weighted_sum)
        
        # Update global model
        new_state_dict = OrderedDict(
            {k: v for k, v in zip(global_keys, new_global_params)}
        )
        global_model.load_state_dict(new_state_dict)
        
        # Evaluate global model
        global_model.eval()
        total_correct = 0
        total_samples = 0
        total_loss = 0
        
        with torch.no_grad():
            for _, val_loader in client_data:
                for batch_x, batch_y in val_loader:
                    output = global_model(batch_x)
                    loss = criterion(output, batch_y)
                    total_loss += loss.item() * batch_y.size(0)
                    _, pred = torch.max(output, 1)
                    total_correct += (pred == batch_y).sum().item()
                    total_samples += batch_y.size(0)
        
        global_acc = total_correct / max(total_samples, 1)
        global_loss = total_loss / max(total_samples, 1)
        
        print(f"\n  📊 Global Model: loss={global_loss:.4f}, acc={global_acc:.4f}")
        
        history['rounds'].append(round_num)
        history['global_loss'].append(round(global_loss, 4))
        history['global_accuracy'].append(round(global_acc, 4))
        history['client_metrics'].append(round_client_metrics)
    
    # Save results
    ckpt_dir = os.path.join(project_root, 'checkpoints')
    os.makedirs(ckpt_dir, exist_ok=True)
    
    # Save model
    torch.save(global_model.state_dict(), os.path.join(ckpt_dir, 'federated_model.pth'))
    
    # Save history
    with open(os.path.join(ckpt_dir, 'federation_results.json'), 'w') as f:
        json.dump(history, f, indent=2)
    
    print(f"\n{'=' * 60}")
    print(f"  ✅ FEDERATION COMPLETE")
    print(f"  Model saved: checkpoints/federated_model.pth")
    print(f"  Results saved: checkpoints/federation_results.json")
    print(f"{'=' * 60}")
    
    return history


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run Federated Learning Simulation")
    parser.add_argument("--clients", type=int, default=3, help="Number of clients")
    parser.add_argument("--rounds", type=int, default=3, help="Number of rounds")
    parser.add_argument("--mode", choices=["inline", "subprocess"], default="inline",
                        help="inline = single process (recommended for low-end)")
    args = parser.parse_args()
    
    if args.mode == "inline":
        run_simulation_inline(num_clients=args.clients, num_rounds=args.rounds)
    else:
        run_simulation_subprocess(num_clients=args.clients, num_rounds=args.rounds)
