"""
Custom PyTorch Datasets
========================
OASIS MRI aur FER2013 ke liye custom Dataset classes.
Folder structure se load karte hain.
"""

import os
import torch
from torch.utils.data import Dataset
import numpy as np
from PIL import Image


class OASISDataset(Dataset):
    """
    Custom dataset for OASIS MRI brain scans.
    
    Expected folder structure:
        data/oasis/
            low_risk/
                img001.png
                img002.png
            medium_risk/
                img003.png
            high_risk/
                img004.png
    """
    
    CLASS_MAP = {'low_risk': 0, 'medium_risk': 1, 'high_risk': 2}
    
    def __init__(self, root_dir, transform=None):
        self.root_dir = root_dir
        self.transform = transform
        self.samples = []
        self.labels = []
        
        for class_name, label in self.CLASS_MAP.items():
            class_dir = os.path.join(root_dir, class_name)
            if os.path.exists(class_dir):
                for fname in os.listdir(class_dir):
                    if fname.lower().endswith(('.png', '.jpg', '.jpeg', '.nii', '.nii.gz')):
                        self.samples.append(os.path.join(class_dir, fname))
                        self.labels.append(label)
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        img_path = self.samples[idx]
        label = self.labels[idx]
        
        img = Image.open(img_path).convert('L')
        img = img.resize((224, 224), Image.BILINEAR)
        arr = np.array(img, dtype=np.float32) / 255.0
        arr = (arr - 0.5) / 0.5
        tensor = torch.from_numpy(arr).unsqueeze(0)  # (1, 224, 224)
        
        if self.transform:
            tensor = self.transform(tensor)
        
        return tensor, label


class FER2013Dataset(Dataset):
    """
    Custom dataset for FER2013 facial expressions.
    
    Expected folder structure:
        data/fer2013/
            angry/
            disgust/
            fear/
            happy/
            sad/
            surprise/
            neutral/
    """
    
    CLASS_MAP = {
        'angry': 0, 'disgust': 1, 'fear': 2, 'happy': 3,
        'sad': 4, 'surprise': 5, 'neutral': 6
    }
    
    def __init__(self, root_dir, transform=None):
        self.root_dir = root_dir
        self.transform = transform
        self.samples = []
        self.labels = []
        
        for class_name, label in self.CLASS_MAP.items():
            class_dir = os.path.join(root_dir, class_name)
            if os.path.exists(class_dir):
                for fname in os.listdir(class_dir):
                    if fname.lower().endswith(('.png', '.jpg', '.jpeg')):
                        self.samples.append(os.path.join(class_dir, fname))
                        self.labels.append(label)
    
    def __len__(self):
        return len(self.samples)
    
    def __getitem__(self, idx):
        img_path = self.samples[idx]
        label = self.labels[idx]
        
        img = Image.open(img_path).convert('L')
        img = img.resize((48, 48), Image.BILINEAR)
        arr = np.array(img, dtype=np.float32) / 255.0
        arr = (arr - 0.5) / 0.5
        tensor = torch.from_numpy(arr).unsqueeze(0)  # (1, 48, 48)
        
        if self.transform:
            tensor = self.transform(tensor)
        
        return tensor, label
