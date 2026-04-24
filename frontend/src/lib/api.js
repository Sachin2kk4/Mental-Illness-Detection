const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:5000';

export async function analyzeScan(mriFile, faceFile) {
  const formData = new FormData();

  if (mriFile && faceFile) {
    formData.append('mri_image', mriFile);
    formData.append('face_image', faceFile);
  } else {
    formData.append('use_dummy', 'true');
  }

  const res = await fetch(`${API_BASE}/predict`, {
    method: 'POST',
    body: formData,
  });

  if (!res.ok) {
    const err = await res.json();
    throw new Error(err.error || 'Prediction failed');
  }

  return res.json();
}

export async function getDummyPrediction() {
  const res = await fetch(`${API_BASE}/predict/dummy`);
  if (!res.ok) throw new Error('Failed to get dummy prediction');
  return res.json();
}

export async function getTrainingData(epochs = 10) {
  const formData = new FormData();
  formData.append('epochs', epochs.toString());

  const res = await fetch(`${API_BASE}/train`, {
    method: 'POST',
    body: formData,
  });

  if (!res.ok) throw new Error('Failed to get training data');
  return res.json();
}

export async function getModelInfo() {
  const res = await fetch(`${API_BASE}/model-info`);
  if (!res.ok) throw new Error('Failed to get model info');
  return res.json();
}

export async function healthCheck() {
  try {
    const res = await fetch(`${API_BASE}/health`);
    return res.ok;
  } catch {
    return false;
  }
}
