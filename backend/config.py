"""Backend Configuration."""

import os
import torch


class Config:
    # Paths
    PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
    UPLOAD_DIR = os.path.join(PROJECT_ROOT, 'backend', 'uploads')
    CHECKPOINT_DIR = os.path.join(PROJECT_ROOT, 'checkpoints')
    DATA_DIR = os.path.join(PROJECT_ROOT, 'data')
    
    # Server
    PORT = 5000
    DEBUG = False
    
    # Device — CPU only for low-end systems
    DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'
    
    # Model
    MRI_INPUT_SIZE = (224, 224)
    FACE_INPUT_SIZE = (48, 48)
    FUSION_METHOD = 'attention'
