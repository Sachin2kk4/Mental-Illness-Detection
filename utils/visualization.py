"""
Visualization Utilities
========================
Training curves, confusion matrices, and federated vs centralized comparisons.
Returns matplotlib figures as base64 for API.
"""

import numpy as np
import io
import base64


def _fig_to_base64(fig):
    """Convert matplotlib figure to base64 PNG."""
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight', dpi=100, facecolor='#1a1a2e')
    buf.seek(0)
    b64 = base64.b64encode(buf.read()).decode('utf-8')
    buf.close()
    return b64


def plot_training_curves(train_losses, val_losses, train_accs, val_accs):
    """
    Plot training loss and accuracy curves.
    Returns base64 encoded PNG.
    """
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    fig.patch.set_facecolor('#1a1a2e')
    
    epochs = range(1, len(train_losses) + 1)
    
    # Loss plot
    ax1.set_facecolor('#16213e')
    ax1.plot(epochs, train_losses, '#e94560', linewidth=2, label='Train Loss')
    ax1.plot(epochs, val_losses, '#0f3460', linewidth=2, label='Val Loss')
    ax1.set_title('Training & Validation Loss', color='white', fontsize=14)
    ax1.set_xlabel('Epoch', color='white')
    ax1.set_ylabel('Loss', color='white')
    ax1.legend(facecolor='#16213e', edgecolor='white', labelcolor='white')
    ax1.tick_params(colors='white')
    
    # Accuracy plot
    ax2.set_facecolor('#16213e')
    ax2.plot(epochs, train_accs, '#e94560', linewidth=2, label='Train Acc')
    ax2.plot(epochs, val_accs, '#0f3460', linewidth=2, label='Val Acc')
    ax2.set_title('Training & Validation Accuracy', color='white', fontsize=14)
    ax2.set_xlabel('Epoch', color='white')
    ax2.set_ylabel('Accuracy (%)', color='white')
    ax2.legend(facecolor='#16213e', edgecolor='white', labelcolor='white')
    ax2.tick_params(colors='white')
    
    plt.tight_layout()
    b64 = _fig_to_base64(fig)
    plt.close(fig)
    return b64


def plot_federated_vs_centralized(fed_accs, central_accs, rounds):
    """
    Compare federated vs centralized training accuracy.
    Returns base64 encoded PNG.
    """
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    
    fig, ax = plt.subplots(figsize=(8, 5))
    fig.patch.set_facecolor('#1a1a2e')
    ax.set_facecolor('#16213e')
    
    x = range(1, rounds + 1)
    ax.plot(x, fed_accs, '#e94560', linewidth=2.5, marker='o', label='Federated (FedAvg)')
    ax.plot(x, central_accs, '#00d2ff', linewidth=2.5, marker='s', label='Centralized')
    
    ax.set_title('Federated vs Centralized Training', color='white', fontsize=14)
    ax.set_xlabel('Round / Epoch', color='white')
    ax.set_ylabel('Accuracy (%)', color='white')
    ax.legend(facecolor='#16213e', edgecolor='white', labelcolor='white')
    ax.tick_params(colors='white')
    ax.grid(True, alpha=0.2, color='white')
    
    plt.tight_layout()
    b64 = _fig_to_base64(fig)
    plt.close(fig)
    return b64


def plot_confusion_matrix(cm, class_names):
    """
    Plot confusion matrix. Returns base64 encoded PNG.
    cm: numpy array (n_classes, n_classes)
    """
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    
    fig, ax = plt.subplots(figsize=(8, 6))
    fig.patch.set_facecolor('#1a1a2e')
    ax.set_facecolor('#16213e')
    
    im = ax.imshow(cm, interpolation='nearest', cmap='magma')
    fig.colorbar(im, ax=ax)
    
    n = len(class_names)
    ax.set(xticks=range(n), yticks=range(n),
           xticklabels=class_names, yticklabels=class_names)
    ax.set_title('Confusion Matrix', color='white', fontsize=14)
    ax.set_xlabel('Predicted', color='white')
    ax.set_ylabel('True', color='white')
    ax.tick_params(colors='white')
    
    plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
    
    # Add text annotations
    for i in range(n):
        for j in range(n):
            ax.text(j, i, str(cm[i, j]),
                    ha='center', va='center',
                    color='white' if cm[i, j] < cm.max()/2 else 'black',
                    fontsize=10)
    
    plt.tight_layout()
    b64 = _fig_to_base64(fig)
    plt.close(fig)
    return b64


def generate_dummy_training_data(epochs=10):
    """Generate realistic-looking dummy training metrics."""
    train_losses = [2.0 * (0.75 ** i) + np.random.normal(0, 0.05) for i in range(epochs)]
    val_losses = [2.2 * (0.78 ** i) + np.random.normal(0, 0.08) for i in range(epochs)]
    train_accs = [min(95, 30 + 60 * (1 - 0.7 ** i) + np.random.normal(0, 2)) for i in range(epochs)]
    val_accs = [min(90, 25 + 55 * (1 - 0.72 ** i) + np.random.normal(0, 3)) for i in range(epochs)]
    return train_losses, val_losses, train_accs, val_accs


def generate_dummy_fed_comparison(rounds=5):
    """Generate dummy federated vs centralized comparison data."""
    fed_accs = [min(88, 40 + 45 * (1 - 0.6 ** i) + np.random.normal(0, 2)) for i in range(1, rounds + 1)]
    central_accs = [min(92, 45 + 45 * (1 - 0.55 ** i) + np.random.normal(0, 2)) for i in range(1, rounds + 1)]
    return fed_accs, central_accs
