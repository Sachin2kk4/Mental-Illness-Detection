"""
Dummy Data Generator
=====================
Real datasets ke bina project test karne ke liye synthetic data banata hai.
Realistic-looking dummy MRI aur face images generate karta hai.
"""

import os
import torch
import numpy as np
from PIL import Image


def generate_dummy_mri(batch_size=1):
    """
    Generate synthetic MRI-like brain scan tensors.
    Creates brain-shaped patterns with noise.
    
    Returns: (batch_size, 1, 224, 224) tensor
    """
    images = []
    for _ in range(batch_size):
        img = np.zeros((224, 224), dtype=np.float32)
        
        # Create elliptical brain shape
        cy, cx = 112, 112
        for y in range(224):
            for x in range(224):
                dist = ((x - cx) / 80) ** 2 + ((y - cy) / 95) ** 2
                if dist < 1.0:
                    img[y, x] = 0.6 + 0.3 * (1 - dist)
        
        # Add some internal structures (ventricles-like)
        for y in range(224):
            for x in range(224):
                d1 = ((x - 95) / 15) ** 2 + ((y - 100) / 25) ** 2
                d2 = ((x - 129) / 15) ** 2 + ((y - 100) / 25) ** 2
                if d1 < 1.0 or d2 < 1.0:
                    img[y, x] = 0.2
        
        # Add gaussian noise
        noise = np.random.normal(0, 0.05, img.shape).astype(np.float32)
        img = np.clip(img + noise, 0, 1)
        
        # Normalize to [-1, 1]
        img = (img - 0.5) / 0.5
        images.append(img)
    
    tensor = torch.from_numpy(np.array(images)).unsqueeze(1)
    return tensor


def generate_dummy_face(batch_size=1):
    """
    Generate synthetic face-like tensors for emotion detection.
    
    Returns: (batch_size, 1, 48, 48) tensor
    """
    images = []
    for _ in range(batch_size):
        img = np.ones((48, 48), dtype=np.float32) * 0.3
        
        # Face oval
        cy, cx = 24, 24
        for y in range(48):
            for x in range(48):
                dist = ((x - cx) / 16) ** 2 + ((y - cy) / 20) ** 2
                if dist < 1.0:
                    img[y, x] = 0.7 + 0.2 * (1 - dist)
        
        # Eyes
        for ey in [18, 18]:
            for ex in [17, 31]:
                for y in range(48):
                    for x in range(48):
                        d = ((x - ex) / 3) ** 2 + ((y - ey) / 2) ** 2
                        if d < 1.0:
                            img[y, x] = 0.2
        
        # Mouth
        for y in range(48):
            for x in range(48):
                d = ((x - 24) / 8) ** 2 + ((y - 33) / 2) ** 2
                if d < 1.0:
                    img[y, x] = 0.3
        
        noise = np.random.normal(0, 0.04, img.shape).astype(np.float32)
        img = np.clip(img + noise, 0, 1)
        img = (img - 0.5) / 0.5
        images.append(img)
    
    tensor = torch.from_numpy(np.array(images)).unsqueeze(1)
    return tensor


def create_dummy_dataset(output_dir, n_samples=30):
    """
    Create a complete dummy dataset on disk.
    Generates MRI and face images organized in folders.
    
    Args:
        output_dir: base directory (e.g., 'data/dummy')
        n_samples: total samples per class (kept small for low-end)
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # MRI dataset
    mri_classes = ['low_risk', 'medium_risk', 'high_risk']
    for cls in mri_classes:
        cls_dir = os.path.join(output_dir, 'oasis', cls)
        os.makedirs(cls_dir, exist_ok=True)
        
        for i in range(n_samples):
            tensor = generate_dummy_mri(1)
            arr = ((tensor[0, 0].numpy() * 0.5 + 0.5) * 255).astype(np.uint8)
            img = Image.fromarray(arr, mode='L')
            img.save(os.path.join(cls_dir, f'mri_{i:04d}.png'))
    
    # Face dataset
    face_classes = ['angry', 'disgust', 'fear', 'happy', 'sad', 'surprise', 'neutral']
    for cls in face_classes:
        cls_dir = os.path.join(output_dir, 'fer2013', cls)
        os.makedirs(cls_dir, exist_ok=True)
        
        for i in range(n_samples):
            tensor = generate_dummy_face(1)
            arr = ((tensor[0, 0].numpy() * 0.5 + 0.5) * 255).astype(np.uint8)
            img = Image.fromarray(arr, mode='L')
            img.save(os.path.join(cls_dir, f'face_{i:04d}.png'))
    
    print(f"Dummy dataset created at {output_dir}")
    print(f"  MRI: {len(mri_classes)} classes × {n_samples} samples")
    print(f"  Face: {len(face_classes)} classes × {n_samples} samples")


if __name__ == "__main__":
    base = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'dummy')
    create_dummy_dataset(base, n_samples=10)
