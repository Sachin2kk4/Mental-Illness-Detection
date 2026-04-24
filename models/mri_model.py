"""
MRI Brain Scan Analysis Model — ResNet-18 Based CNN
=====================================================
Yeh model MRI brain scans ko analyze karta hai aur mental illness
ka risk level predict karta hai (Low / Medium / High).

Architecture:
- Pretrained ResNet-18 backbone (ImageNet weights)
- Modified first conv layer (1-channel grayscale input)
- Custom classifier head: 512 → 256 → 3
- Optimized for CPU inference on low-end systems
"""

import torch
import torch.nn as nn
import torchvision.models as models


class MRIResNet(nn.Module):
    """
    ResNet-18 based model for MRI brain scan classification.
    
    Input:  (batch, 1, 224, 224) — grayscale MRI slice
    Output: (batch, 3) — risk levels [Low, Medium, High]
    
    Feature extractor also returns 256-dim embedding for fusion.
    """
    
    RISK_LABELS = ['Low Risk', 'Medium Risk', 'High Risk']
    
    def __init__(self, num_classes=3, pretrained=True):
        super(MRIResNet, self).__init__()
        
        # Load pretrained ResNet-18 (lightweight for low-end systems)
        if pretrained:
            weights = models.ResNet18_Weights.DEFAULT
        else:
            weights = None
        self.backbone = models.resnet18(weights=weights)
        
        # Modify first conv layer: 3 channels → 1 channel (grayscale MRI)
        original_conv = self.backbone.conv1
        self.backbone.conv1 = nn.Conv2d(
            in_channels=1,
            out_channels=64,
            kernel_size=7,
            stride=2,
            padding=3,
            bias=False
        )
        
        # Initialize new conv layer with mean of pretrained weights
        if pretrained:
            with torch.no_grad():
                self.backbone.conv1.weight = nn.Parameter(
                    original_conv.weight.mean(dim=1, keepdim=True)
                )
        
        # Get the feature dimension from ResNet-18
        in_features = self.backbone.fc.in_features  # 512
        
        # Remove original FC layer
        self.backbone.fc = nn.Identity()
        
        # Custom classifier head
        self.classifier = nn.Sequential(
            nn.Linear(in_features, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(256, num_classes)
        )
        
        # Feature extractor (for fusion) — returns 256-dim vector
        self.feature_extractor = nn.Sequential(
            nn.Linear(in_features, 256),
            nn.ReLU(inplace=True),
        )
    
    def forward(self, x, return_features=False):
        """
        Forward pass.
        
        Args:
            x: (batch, 1, 224, 224) grayscale MRI image
            return_features: if True, also return 256-dim feature vector for fusion
            
        Returns:
            logits: (batch, 3) raw scores for risk levels
            features: (batch, 256) — only if return_features=True
        """
        # Extract backbone features
        backbone_features = self.backbone(x)  # (batch, 512)
        
        # Classification
        logits = self.classifier(backbone_features)
        
        if return_features:
            features = self.feature_extractor(backbone_features)
            return logits, features
        
        return logits
    
    def predict(self, x):
        """
        Get prediction with confidence scores.
        
        Returns:
            dict with 'risk_level', 'confidence', 'all_scores'
        """
        self.eval()
        with torch.no_grad():
            logits = self.forward(x)
            probabilities = torch.softmax(logits, dim=1)
            confidence, predicted = torch.max(probabilities, dim=1)
            
            result = {
                'risk_level': self.RISK_LABELS[predicted.item()],
                'confidence': round(confidence.item() * 100, 2),
                'all_scores': {
                    label: round(prob.item() * 100, 2)
                    for label, prob in zip(self.RISK_LABELS, probabilities[0])
                }
            }
        return result


def get_mri_model(pretrained=True, device='cpu'):
    """Factory function to create and load MRI model."""
    model = MRIResNet(pretrained=pretrained)
    model = model.to(device)
    return model


# ===== Quick Test =====
if __name__ == "__main__":
    model = get_mri_model(pretrained=False)
    dummy_input = torch.randn(1, 1, 224, 224)
    
    # Test forward pass
    output = model(dummy_input)
    print(f"Output shape: {output.shape}")  # (1, 3)
    
    # Test with features
    output, features = model(dummy_input, return_features=True)
    print(f"Features shape: {features.shape}")  # (1, 256)
    
    # Test prediction
    result = model.predict(dummy_input)
    print(f"Prediction: {result}")
    
    # Model size
    params = sum(p.numel() for p in model.parameters())
    print(f"Total parameters: {params:,}")
