"""
Data Preprocessing Pipelines
==============================
MRI aur Face images ke liye preprocessing + augmentation.
Low-end system ke liye optimized — minimal memory usage.
"""

import torch
import numpy as np
from PIL import Image
import io


# ===== MRI Preprocessing =====

def preprocess_mri(image_input, target_size=(224, 224)):
    """
    Preprocess MRI image for model input.
    
    Args:
        image_input: file path (str), PIL Image, numpy array, or bytes
        target_size: (height, width) tuple
        
    Returns:
        tensor: (1, 1, 224, 224) ready for model
    """
    # Load image from various input types
    if isinstance(image_input, str):
        img = Image.open(image_input).convert('L')
    elif isinstance(image_input, bytes):
        img = Image.open(io.BytesIO(image_input)).convert('L')
    elif isinstance(image_input, np.ndarray):
        img = Image.fromarray(image_input).convert('L')
    elif isinstance(image_input, Image.Image):
        img = image_input.convert('L')
    else:
        raise ValueError(f"Unsupported input type: {type(image_input)}")
    
    # Resize
    img = img.resize(target_size, Image.BILINEAR)
    
    # Convert to numpy and normalize to [0, 1]
    arr = np.array(img, dtype=np.float32) / 255.0
    
    # Normalize: mean=0.5, std=0.5 → range [-1, 1]
    arr = (arr - 0.5) / 0.5
    
    # Convert to tensor: (1, 1, H, W)
    tensor = torch.from_numpy(arr).unsqueeze(0).unsqueeze(0)
    
    return tensor


def augment_mri(tensor):
    """Simple data augmentation for MRI training (CPU-friendly)."""
    augmented = tensor.clone()
    
    # Random horizontal flip
    if torch.rand(1).item() > 0.5:
        augmented = torch.flip(augmented, dims=[3])
    
    # Random brightness adjustment
    brightness = 0.9 + torch.rand(1).item() * 0.2  # 0.9 to 1.1
    augmented = augmented * brightness
    
    # Random noise
    if torch.rand(1).item() > 0.7:
        noise = torch.randn_like(augmented) * 0.02
        augmented = augmented + noise
    
    return augmented.clamp(-1, 1)


# ===== Face Preprocessing =====

def preprocess_face(image_input, target_size=(48, 48)):
    """
    Preprocess face image for emotion model input.
    
    Args:
        image_input: file path (str), PIL Image, numpy array, or bytes
        target_size: (height, width) tuple
        
    Returns:
        tensor: (1, 1, 48, 48) ready for model
    """
    if isinstance(image_input, str):
        img = Image.open(image_input).convert('L')
    elif isinstance(image_input, bytes):
        img = Image.open(io.BytesIO(image_input)).convert('L')
    elif isinstance(image_input, np.ndarray):
        img = Image.fromarray(image_input).convert('L')
    elif isinstance(image_input, Image.Image):
        img = image_input.convert('L')
    else:
        raise ValueError(f"Unsupported input type: {type(image_input)}")
    
    img = img.resize(target_size, Image.BILINEAR)
    arr = np.array(img, dtype=np.float32) / 255.0
    arr = (arr - 0.5) / 0.5
    tensor = torch.from_numpy(arr).unsqueeze(0).unsqueeze(0)
    
    return tensor


def augment_face(tensor):
    """Simple data augmentation for face images (CPU-friendly)."""
    augmented = tensor.clone()
    
    if torch.rand(1).item() > 0.5:
        augmented = torch.flip(augmented, dims=[3])
    
    brightness = 0.85 + torch.rand(1).item() * 0.3
    augmented = augmented * brightness
    
    if torch.rand(1).item() > 0.6:
        noise = torch.randn_like(augmented) * 0.03
        augmented = augmented + noise
    
    return augmented.clamp(-1, 1)
