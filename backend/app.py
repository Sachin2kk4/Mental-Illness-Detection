"""
Flask Backend API
==================
Mental Illness Detection ke liye REST API.
Endpoints: /predict, /train, /health, /model-info
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from flask import Flask, request, jsonify
from flask_cors import CORS
import torch
import traceback

from backend.config import Config
from models.mri_model import MRIResNet
from models.emotion_model import EmotionCNN
from models.fusion_model import MultimodalFusionModel
from models.grad_cam import GradCAM, heatmap_to_base64
from utils.preprocessing import preprocess_mri, preprocess_face
from utils.dummy_data import generate_dummy_mri, generate_dummy_face
from utils.visualization import (
    plot_training_curves, plot_federated_vs_centralized,
    generate_dummy_training_data, generate_dummy_fed_comparison
)

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# ===== Load Models =====
print("Loading models...")
device = Config.DEVICE
fusion_model = MultimodalFusionModel(fusion_method='attention', pretrained_mri=True)
fusion_model = fusion_model.to(device)
fusion_model.eval()

# Load saved weights if available
weights_path = os.path.join(Config.CHECKPOINT_DIR, 'fusion_model.pth')
if os.path.exists(weights_path):
    fusion_model.load_state_dict(torch.load(weights_path, map_location=device))
    print(f"  Loaded weights from {weights_path}")
else:
    print("  Using randomly initialized weights (no checkpoint found)")

print("Models loaded successfully!")


# ===== ENDPOINTS =====

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'device': str(device),
        'models_loaded': True,
    })


@app.route('/model-info', methods=['GET'])
def model_info():
    """Return model architecture details."""
    mri_params = sum(p.numel() for p in fusion_model.mri_model.parameters())
    emo_params = sum(p.numel() for p in fusion_model.emotion_model.parameters())
    total_params = sum(p.numel() for p in fusion_model.parameters())
    
    return jsonify({
        'architecture': {
            'mri_model': 'ResNet-18 (modified for grayscale)',
            'emotion_model': 'Custom CNN (4 blocks: 32→64→128→256)',
            'fusion': 'Attention-based weighted fusion',
            'final_classifier': '256 → 128 → 64 → 4',
        },
        'parameters': {
            'mri_model': f'{mri_params:,}',
            'emotion_model': f'{emo_params:,}',
            'total': f'{total_params:,}',
        },
        'input_specs': {
            'mri': '1×224×224 grayscale',
            'face': '1×48×48 grayscale',
        },
        'output_classes': {
            'mri_risk': ['Low Risk', 'Medium Risk', 'High Risk'],
            'emotion': ['Angry', 'Disgust', 'Fear', 'Happy', 'Sad', 'Surprise', 'Neutral'],
            'final': ['Normal', 'Mild', 'Moderate', 'Severe'],
        },
    })


@app.route('/predict', methods=['POST'])
def predict():
    """
    Run prediction on uploaded MRI + face images.
    
    Accepts multipart form-data with:
    - mri_image: MRI brain scan image
    - face_image: facial expression image
    - use_dummy: 'true' to use dummy data (for testing)
    """
    try:
        use_dummy = request.form.get('use_dummy', 'false').lower() == 'true'
        
        if use_dummy:
            mri_tensor = generate_dummy_mri(1).to(device)
            face_tensor = generate_dummy_face(1).to(device)
        else:
            # Process uploaded files
            if 'mri_image' not in request.files or 'face_image' not in request.files:
                return jsonify({'error': 'Both mri_image and face_image files are required'}), 400
            
            mri_file = request.files['mri_image']
            face_file = request.files['face_image']
            
            mri_bytes = mri_file.read()
            face_bytes = face_file.read()
            
            mri_tensor = preprocess_mri(mri_bytes).to(device)
            face_tensor = preprocess_face(face_bytes).to(device)
        
        # Run prediction
        result = fusion_model.predict(mri_tensor, face_tensor)
        
        # Generate Grad-CAM heatmaps
        try:
            mri_target_layer = fusion_model.mri_model.backbone.layer4[-1]
            mri_cam = GradCAM(fusion_model.mri_model, mri_target_layer)
            mri_heatmap = mri_cam.generate(mri_tensor)
            result['gradcam_mri'] = heatmap_to_base64(mri_heatmap)
        except Exception:
            result['gradcam_mri'] = None
        
        try:
            face_target_layer = fusion_model.emotion_model.conv_block4[0]
            face_cam = GradCAM(fusion_model.emotion_model, face_target_layer)
            face_heatmap = face_cam.generate(face_tensor)
            result['gradcam_face'] = heatmap_to_base64(face_heatmap)
        except Exception:
            result['gradcam_face'] = None
        
        return jsonify(result)
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/predict/dummy', methods=['GET'])
def predict_dummy():
    """Quick test endpoint using dummy data."""
    try:
        mri_tensor = generate_dummy_mri(1).to(device)
        face_tensor = generate_dummy_face(1).to(device)
        result = fusion_model.predict(mri_tensor, face_tensor)
        result['gradcam_mri'] = None
        result['gradcam_face'] = None
        return jsonify(result)
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


@app.route('/train', methods=['POST'])
def train():
    """
    Return training metrics (dummy for demo).
    Real training should use federated/run_federation.py
    """
    try:
        epochs = int(request.form.get('epochs', 10))
        
        train_losses, val_losses, train_accs, val_accs = generate_dummy_training_data(epochs)
        
        training_chart = plot_training_curves(train_losses, val_losses, train_accs, val_accs)
        
        fed_accs, central_accs = generate_dummy_fed_comparison(5)
        comparison_chart = plot_federated_vs_centralized(fed_accs, central_accs, 5)
        
        return jsonify({
            'epochs': epochs,
            'final_train_loss': round(train_losses[-1], 4),
            'final_val_loss': round(val_losses[-1], 4),
            'final_train_acc': round(train_accs[-1], 2),
            'final_val_acc': round(val_accs[-1], 2),
            'training_chart': training_chart,
            'comparison_chart': comparison_chart,
            'train_losses': [round(l, 4) for l in train_losses],
            'val_losses': [round(l, 4) for l in val_losses],
            'train_accs': [round(a, 2) for a in train_accs],
            'val_accs': [round(a, 2) for a in val_accs],
            'federated_accs': [round(a, 2) for a in fed_accs],
            'centralized_accs': [round(a, 2) for a in central_accs],
        })
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


# ===== Run =====
if __name__ == '__main__':
    os.makedirs(Config.UPLOAD_DIR, exist_ok=True)
    print(f"\n🚀 Starting server on http://localhost:{Config.PORT}")
    print(f"   Device: {device}")
    print(f"   Try: http://localhost:{Config.PORT}/predict/dummy\n")
    app.run(host='0.0.0.0', port=Config.PORT, debug=False)
