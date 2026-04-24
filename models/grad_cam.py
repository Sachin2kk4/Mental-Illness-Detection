"""
Grad-CAM Visualization
=======================
Generates heatmap overlays showing which regions of the input image
the model focused on when making predictions.
"""

import torch
import torch.nn.functional as F
import numpy as np
import io
import base64


class GradCAM:
    """Grad-CAM implementation using PyTorch hooks."""
    
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        self._register_hooks()
    
    def _register_hooks(self):
        def forward_hook(module, input, output):
            self.activations = output.detach()
        
        def backward_hook(module, grad_input, grad_output):
            self.gradients = grad_output[0].detach()
        
        self.target_layer.register_forward_hook(forward_hook)
        self.target_layer.register_full_backward_hook(backward_hook)
    
    def generate(self, input_tensor, target_class=None):
        """
        Generate Grad-CAM heatmap.
        
        Args:
            input_tensor: model input
            target_class: class index to visualize (None = predicted class)
            
        Returns:
            heatmap: numpy array (H, W) normalized 0-1
        """
        self.model.eval()
        output = self.model(input_tensor)
        
        if isinstance(output, tuple):
            output = output[0]
        
        if target_class is None:
            target_class = output.argmax(dim=1).item()
        
        self.model.zero_grad()
        target_score = output[0, target_class]
        target_score.backward(retain_graph=True)
        
        if self.gradients is None or self.activations is None:
            return np.zeros((input_tensor.shape[-2], input_tensor.shape[-1]))
        
        weights = self.gradients.mean(dim=[2, 3], keepdim=True)
        cam = (weights * self.activations).sum(dim=1, keepdim=True)
        cam = F.relu(cam)
        cam = F.interpolate(cam, size=input_tensor.shape[-2:], mode='bilinear', align_corners=False)
        cam = cam.squeeze().cpu().numpy()
        
        if cam.max() > 0:
            cam = (cam - cam.min()) / (cam.max() - cam.min())
        
        return cam


def apply_colormap(heatmap, colormap='jet'):
    """Convert grayscale heatmap to colored RGB using simple mapping."""
    h, w = heatmap.shape
    colored = np.zeros((h, w, 3), dtype=np.uint8)
    
    for i in range(h):
        for j in range(w):
            val = heatmap[i, j]
            if val < 0.25:
                r, g, b = 0, int(val * 4 * 255), 255
            elif val < 0.5:
                r, g, b = 0, 255, int((0.5 - val) * 4 * 255)
            elif val < 0.75:
                r, g, b = int((val - 0.5) * 4 * 255), 255, 0
            else:
                r, g, b = 255, int((1.0 - val) * 4 * 255), 0
            colored[i, j] = [r, g, b]
    
    return colored


def heatmap_to_base64(heatmap):
    """Convert heatmap numpy array to base64 PNG string."""
    try:
        from PIL import Image
        colored = apply_colormap(heatmap)
        img = Image.fromarray(colored)
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        return base64.b64encode(buffer.read()).decode('utf-8')
    except ImportError:
        return None


def generate_gradcam(model, input_tensor, target_layer, target_class=None):
    """
    High-level function to generate Grad-CAM and return as base64.
    
    Args:
        model: PyTorch model
        input_tensor: input image tensor
        target_layer: layer to hook into
        target_class: class to visualize
        
    Returns:
        base64 encoded PNG string of heatmap
    """
    cam = GradCAM(model, target_layer)
    heatmap = cam.generate(input_tensor, target_class)
    return heatmap_to_base64(heatmap)


if __name__ == "__main__":
    from .mri_model import MRIResNet
    model = MRIResNet(pretrained=False)
    dummy = torch.randn(1, 1, 224, 224)
    target_layer = model.backbone.layer4[-1]
    cam = GradCAM(model, target_layer)
    heatmap = cam.generate(dummy)
    print(f"Heatmap shape: {heatmap.shape}, range: [{heatmap.min():.2f}, {heatmap.max():.2f}]")
