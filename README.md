# 🧠 NeuroScan AI — Federated Multimodal Deep Learning for Mental Illness Detection

A complete end-to-end production-level system that uses MRI brain scans and facial expressions to detect mental illness using federated learning for privacy-preserving AI.

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- pip

### 1. Install Python Dependencies
```bash
pip install -r backend/requirements.txt
```

### 2. Start Backend (Flask API)
```bash
cd backend
python app.py
```
Server starts at `http://localhost:5000`

### 3. Start Frontend (Next.js)
```bash
cd frontend
npm run dev
```
Frontend starts at `http://localhost:3000`

### 4. Run Federated Learning (Optional)
```bash
python federated/run_federation.py --mode inline --clients 3 --rounds 3
```

## 📂 Project Structure
```
Mental Illness Detection/
├── backend/          # Flask API server
├── models/           # PyTorch ML models (MRI, Emotion, Fusion)
├── federated/        # Flower federated learning
├── utils/            # Preprocessing, datasets, dummy data
├── frontend/         # Next.js 3D UI
├── data/             # Datasets (auto-generated dummy data)
└── checkpoints/      # Saved model weights
```

## 🧠 Models
| Model | Architecture | Input | Output |
|-------|-------------|-------|--------|
| MRI Analysis | ResNet-18 | 1×224×224 grayscale | Low/Medium/High Risk |
| Emotion Detection | Custom CNN (4 blocks) | 1×48×48 grayscale | 7 emotions |
| Fusion | Attention-based | Both features | Normal/Mild/Moderate/Severe |

## 🔌 API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /health | Health check |
| GET | /model-info | Model architecture details |
| GET | /predict/dummy | Quick test with dummy data |
| POST | /predict | Analyze MRI + face images |
| POST | /train | Get training metrics |

## 🎨 UI Features
- 3D interactive brain model (Three.js)
- Glassmorphism design with dark theme
- Animated charts and progress bars
- AI processing loading animation
- Drag-and-drop file upload
- Framer Motion page transitions
