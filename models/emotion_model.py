"""
Facial Emotion Detection Model — CNN + Optional LSTM
======================================================
Yeh model facial expressions se emotions detect karta hai.
CNN image features extract karta hai, aur optional LSTM
video sequences ke liye temporal patterns capture karta hai.

Architecture:
- 4 Conv blocks: 32 → 64 → 128 → 256 filters
- BatchNorm + ReLU + MaxPool in each block
- Optional LSTM for video frame sequences
- Output: 7 emotion classes

Emotions: Angry, Disgust, Fear, Happy, Sad, Surprise, Neutral
"""

import torch
import torch.nn as nn


class EmotionCNN(nn.Module):
    """
    CNN model for facial emotion recognition from 48x48 grayscale images.
    
    Input:  (batch, 1, 48, 48) — grayscale face image
    Output: (batch, 7) — emotion class scores
    
    Optional LSTM mode for video sequences:
    Input:  (batch, seq_len, 1, 48, 48) — sequence of face frames
    Output: (batch, 7) — emotion class scores
    """
    
    EMOTION_LABELS = ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral']
    
    def __init__(self, num_classes=7, use_lstm=False, lstm_hidden=128):
        super(EmotionCNN, self).__init__()
        
        self.use_lstm = use_lstm
        
        # ===== CNN Feature Extractor =====
        
        # Conv Block 1: 1 → 32 channels
        self.conv_block1 = nn.Sequential(
            nn.Conv2d(1, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.Conv2d(32, 32, kernel_size=3, padding=1),
            nn.BatchNorm2d(32),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            nn.Dropout2d(0.25)
        )
        
        # Conv Block 2: 32 → 64 channels
        self.conv_block2 = nn.Sequential(
            nn.Conv2d(32, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.Conv2d(64, 64, kernel_size=3, padding=1),
            nn.BatchNorm2d(64),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            nn.Dropout2d(0.25)
        )
        
        # Conv Block 3: 64 → 128 channels
        self.conv_block3 = nn.Sequential(
            nn.Conv2d(64, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.Conv2d(128, 128, kernel_size=3, padding=1),
            nn.BatchNorm2d(128),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            nn.Dropout2d(0.25)
        )
        
        # Conv Block 4: 128 → 256 channels
        self.conv_block4 = nn.Sequential(
            nn.Conv2d(128, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.Conv2d(256, 256, kernel_size=3, padding=1),
            nn.BatchNorm2d(256),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2, 2),
            nn.Dropout2d(0.25)
        )
        
        # After 4 MaxPool(2,2) on 48x48 → 3x3 feature map
        # 256 * 3 * 3 = 2304
        self.cnn_feature_dim = 256 * 3 * 3
        
        # ===== LSTM (Optional — for video sequences) =====
        if self.use_lstm:
            self.lstm_embed = nn.Linear(self.cnn_feature_dim, 256)
            self.lstm = nn.LSTM(
                input_size=256,
                hidden_size=lstm_hidden,
                num_layers=1,
                batch_first=True,
                dropout=0.0
            )
            classifier_input_dim = lstm_hidden
        else:
            classifier_input_dim = self.cnn_feature_dim
        
        # ===== Classifier Head =====
        self.classifier = nn.Sequential(
            nn.Linear(classifier_input_dim, 256),
            nn.ReLU(inplace=True),
            nn.Dropout(0.5),
            nn.Linear(256, 128),
            nn.ReLU(inplace=True),
            nn.Dropout(0.3),
            nn.Linear(128, num_classes)
        )
        
        # Feature extractor for fusion (256-dim)
        self.feature_extractor = nn.Sequential(
            nn.Linear(classifier_input_dim, 256),
            nn.ReLU(inplace=True),
        )
    
    def extract_cnn_features(self, x):
        """Extract CNN features from a single image."""
        x = self.conv_block1(x)
        x = self.conv_block2(x)
        x = self.conv_block3(x)
        x = self.conv_block4(x)
        x = x.view(x.size(0), -1)  # Flatten
        return x
    
    def forward(self, x, return_features=False):
        """
        Forward pass.
        
        Args:
            x: (batch, 1, 48, 48) for single image mode
               (batch, seq_len, 1, 48, 48) for LSTM video mode
            return_features: if True, also return 256-dim feature vector
            
        Returns:
            logits: (batch, 7) emotion scores
            features: (batch, 256) — only if return_features=True
        """
        if self.use_lstm and x.dim() == 5:
            # Video mode: process each frame through CNN
            batch_size, seq_len = x.shape[0], x.shape[1]
            
            # Reshape: (batch * seq_len, 1, 48, 48)
            x_reshaped = x.view(batch_size * seq_len, *x.shape[2:])
            cnn_features = self.extract_cnn_features(x_reshaped)
            
            # Embed and reshape for LSTM
            embedded = self.lstm_embed(cnn_features)
            embedded = embedded.view(batch_size, seq_len, -1)
            
            # LSTM forward
            lstm_out, (h_n, _) = self.lstm(embedded)
            features_raw = h_n[-1]  # Last hidden state
        else:
            # Single image mode
            features_raw = self.extract_cnn_features(x)
        
        # Classify
        logits = self.classifier(features_raw)
        
        if return_features:
            features = self.feature_extractor(features_raw)
            return logits, features
        
        return logits
    
    def predict(self, x):
        """
        Get prediction with confidence scores.
        
        Returns:
            dict with 'emotion', 'confidence', 'all_emotions'
        """
        self.eval()
        with torch.no_grad():
            logits = self.forward(x)
            probabilities = torch.softmax(logits, dim=1)
            confidence, predicted = torch.max(probabilities, dim=1)
            
            result = {
                'emotion': self.EMOTION_LABELS[predicted.item()],
                'confidence': round(confidence.item() * 100, 2),
                'all_emotions': {
                    label: round(prob.item() * 100, 2)
                    for label, prob in zip(self.EMOTION_LABELS, probabilities[0])
                }
            }
        return result


def get_emotion_model(use_lstm=False, device='cpu'):
    """Factory function to create Emotion model."""
    model = EmotionCNN(use_lstm=use_lstm)
    model = model.to(device)
    return model


# ===== Quick Test =====
if __name__ == "__main__":
    # Test single image mode
    model = EmotionCNN(use_lstm=False)
    dummy_input = torch.randn(1, 1, 48, 48)
    
    output = model(dummy_input)
    print(f"[Single Image] Output shape: {output.shape}")  # (1, 7)
    
    output, features = model(dummy_input, return_features=True)
    print(f"[Single Image] Features shape: {features.shape}")  # (1, 256)
    
    result = model.predict(dummy_input)
    print(f"[Single Image] Prediction: {result}")
    
    # Test LSTM video mode
    model_lstm = EmotionCNN(use_lstm=True)
    dummy_video = torch.randn(1, 10, 1, 48, 48)  # 10 frames
    
    output = model_lstm(dummy_video)
    print(f"\n[Video LSTM] Output shape: {output.shape}")  # (1, 7)
    
    # Model sizes
    params_cnn = sum(p.numel() for p in model.parameters())
    params_lstm = sum(p.numel() for p in model_lstm.parameters())
    print(f"\nCNN params: {params_cnn:,}")
    print(f"CNN+LSTM params: {params_lstm:,}")
