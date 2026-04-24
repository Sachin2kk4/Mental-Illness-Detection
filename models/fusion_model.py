"""
Multimodal Fusion Model
========================
Combines MRI and Emotion model features for final mental health prediction.
Supports attention-based and concatenation fusion strategies.
"""

import torch
import torch.nn as nn
from .mri_model import MRIResNet
from .emotion_model import EmotionCNN


class AttentionFusion(nn.Module):
    """Learnable attention-based fusion for two modalities."""
    def __init__(self, feature_dim=256):
        super().__init__()
        self.attention = nn.Sequential(
            nn.Linear(feature_dim * 2, 128),
            nn.ReLU(inplace=True),
            nn.Linear(128, 2),
            nn.Softmax(dim=1)
        )
    
    def forward(self, mri_feat, emo_feat):
        combined = torch.cat([mri_feat, emo_feat], dim=1)
        weights = self.attention(combined)
        fused = weights[:, 0:1] * mri_feat + weights[:, 1:2] * emo_feat
        return fused, weights


class MultimodalFusionModel(nn.Module):
    """
    MRI + Face → Fusion → Final prediction.
    Output: 4 classes — Normal, Mild, Moderate, Severe.
    """
    PREDICTION_LABELS = ['Normal', 'Mild', 'Moderate', 'Severe']
    
    def __init__(self, fusion_method='attention', pretrained_mri=True):
        super().__init__()
        self.fusion_method = fusion_method
        self.mri_model = MRIResNet(pretrained=pretrained_mri)
        self.emotion_model = EmotionCNN(use_lstm=False)
        
        if fusion_method == 'attention':
            self.fusion = AttentionFusion(feature_dim=256)
            fdim = 256
        else:
            self.fusion = None
            fdim = 512
        
        self.final_classifier = nn.Sequential(
            nn.Linear(fdim, 128), nn.ReLU(inplace=True), nn.Dropout(0.3),
            nn.Linear(128, 64), nn.ReLU(inplace=True), nn.Dropout(0.2),
            nn.Linear(64, 4)
        )
    
    def forward(self, mri_input, face_input):
        mri_logits, mri_feat = self.mri_model(mri_input, return_features=True)
        emo_logits, emo_feat = self.emotion_model(face_input, return_features=True)
        
        attn_w = None
        if self.fusion_method == 'attention':
            fused, attn_w = self.fusion(mri_feat, emo_feat)
        else:
            fused = torch.cat([mri_feat, emo_feat], dim=1)
        
        final = self.final_classifier(fused)
        return final, mri_logits, emo_logits, attn_w
    
    def predict(self, mri_input, face_input):
        self.eval()
        with torch.no_grad():
            final_l, mri_l, emo_l, attn_w = self.forward(mri_input, face_input)
            
            fp = torch.softmax(final_l, dim=1)
            fc, fi = torch.max(fp, dim=1)
            mp = torch.softmax(mri_l, dim=1)
            mc, mi = torch.max(mp, dim=1)
            ep = torch.softmax(emo_l, dim=1)
            ec, ei = torch.max(ep, dim=1)
            
            result = {
                'final_prediction': self.PREDICTION_LABELS[fi.item()],
                'overall_confidence': round(fc.item() * 100, 2),
                'all_predictions': {l: round(p.item()*100, 2) for l, p in zip(self.PREDICTION_LABELS, fp[0])},
                'mri_risk': self.mri_model.RISK_LABELS[mi.item()],
                'mri_confidence': round(mc.item() * 100, 2),
                'all_risks': {l: round(p.item()*100, 2) for l, p in zip(self.mri_model.RISK_LABELS, mp[0])},
                'emotion': self.emotion_model.EMOTION_LABELS[ei.item()],
                'emotion_confidence': round(ec.item() * 100, 2),
                'all_emotions': {l: round(p.item()*100, 2) for l, p in zip(self.emotion_model.EMOTION_LABELS, ep[0])},
            }
            if attn_w is not None:
                result['attention_weights'] = {
                    'mri_weight': round(attn_w[0, 0].item(), 4),
                    'emotion_weight': round(attn_w[0, 1].item(), 4),
                }
        return result


def get_fusion_model(fusion_method='attention', pretrained_mri=True, device='cpu'):
    model = MultimodalFusionModel(fusion_method=fusion_method, pretrained_mri=pretrained_mri)
    return model.to(device)


if __name__ == "__main__":
    model = MultimodalFusionModel(fusion_method='attention', pretrained_mri=False)
    result = model.predict(torch.randn(1, 1, 224, 224), torch.randn(1, 1, 48, 48))
    for k, v in result.items():
        print(f"  {k}: {v}")
    print(f"Total params: {sum(p.numel() for p in model.parameters()):,}")
