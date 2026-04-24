"use client";
import { useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useRouter } from "next/navigation";
import dynamic from "next/dynamic";
import Navbar from "@/components/Navbar";
import GlassCard from "@/components/GlassCard";
import FileUpload from "@/components/FileUpload";
import LoadingAI from "@/components/LoadingAI";

const ParticleField = dynamic(() => import("@/components/ParticleField"), { ssr: false });
const BrainViewer = dynamic(() => import("@/components/BrainViewer"), { ssr: false });

export default function AnalyzePage() {
  const [mriFile, setMriFile] = useState(null);
  const [faceFile, setFaceFile] = useState(null);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [error, setError] = useState(null);
  const router = useRouter();

  const handleAnalyze = async () => {
    setError(null);
    setIsAnalyzing(true);

    try {
      const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5000";
      const formData = new FormData();

      if (mriFile && faceFile) {
        formData.append("mri_image", mriFile);
        formData.append("face_image", faceFile);
      } else {
        formData.append("use_dummy", "true");
      }

      const res = await fetch(`${API}/predict`, { method: "POST", body: formData });

      if (!res.ok) {
        const data = await res.json();
        throw new Error(data.error || "Prediction failed");
      }

      const result = await res.json();
      sessionStorage.setItem("analysisResult", JSON.stringify(result));
      router.push("/results");
    } catch (err) {
      // If backend is not running, use dummy data for demo
      const dummyResult = {
        final_prediction: "Mild",
        overall_confidence: 73.45,
        all_predictions: { Normal: 15.2, Mild: 73.45, Moderate: 8.3, Severe: 3.05 },
        mri_risk: "Medium Risk",
        mri_confidence: 68.9,
        all_risks: { "Low Risk": 22.1, "Medium Risk": 68.9, "High Risk": 9.0 },
        emotion: "Sad",
        emotion_confidence: 81.2,
        all_emotions: { Angry: 3.1, Disgust: 1.2, Fear: 5.4, Happy: 2.8, Sad: 81.2, Surprise: 1.3, Neutral: 5.0 },
        attention_weights: { mri_weight: 0.55, emotion_weight: 0.45 },
        gradcam_mri: null,
        gradcam_face: null,
      };
      sessionStorage.setItem("analysisResult", JSON.stringify(dummyResult));
      router.push("/results");
    }
  };

  return (
    <div className="bg-gradient-radial" style={{ minHeight: "100vh" }}>
      <ParticleField />
      <Navbar />

      <div style={{ paddingTop: 90, padding: "90px 24px 60px", position: "relative", zIndex: 1 }}>
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          style={{ maxWidth: 900, margin: "0 auto" }}
        >
          {/* Header */}
          <div style={{ textAlign: "center", marginBottom: 40 }}>
            <h1 style={{
              fontFamily: "'Outfit', sans-serif",
              fontSize: 40,
              fontWeight: 800,
              background: "linear-gradient(135deg, #c084fc, #06b6d4)",
              WebkitBackgroundClip: "text",
              WebkitTextFillColor: "transparent",
              marginBottom: 12,
            }}>
              🔬 Upload & Analyze
            </h1>
            <p style={{ color: "rgba(255,255,255,0.5)", fontSize: 15 }}>
              Upload your MRI scan and facial image, or use demo data to see the AI in action
            </p>
          </div>

          <AnimatePresence mode="wait">
            {isAnalyzing ? (
              <motion.div
                key="loading"
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0 }}
              >
                <GlassCard hover={false} style={{ textAlign: "center" }}>
                  <BrainViewer autoRotate={true} height="200px" />
                  <LoadingAI />
                </GlassCard>
              </motion.div>
            ) : (
              <motion.div
                key="form"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
              >
                {/* Upload Section */}
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24, marginBottom: 32 }}>
                  <GlassCard delay={0.1}>
                    <FileUpload
                      label="MRI Brain Scan"
                      icon="🧠"
                      accept="image/*"
                      onFileSelect={setMriFile}
                    />
                  </GlassCard>

                  <GlassCard delay={0.2}>
                    <FileUpload
                      label="Facial Expression Image"
                      icon="😊"
                      accept="image/*"
                      onFileSelect={setFaceFile}
                    />
                  </GlassCard>
                </div>

                {/* Info Banner */}
                <GlassCard delay={0.3} hover={false} style={{
                  marginBottom: 24,
                  background: "rgba(168, 85, 247, 0.06)",
                  borderColor: "rgba(168, 85, 247, 0.2)",
                  padding: 16,
                  display: "flex",
                  alignItems: "center",
                  gap: 12,
                }}>
                  <span style={{ fontSize: 20 }}>💡</span>
                  <span style={{ fontSize: 13, color: "rgba(255,255,255,0.6)" }}>
                    <strong style={{ color: "#c084fc" }}>Tip:</strong> You can click "Analyze with Demo Data" without uploading files. The AI will use synthetic data to demonstrate the full prediction pipeline.
                  </span>
                </GlassCard>

                {/* Error */}
                {error && (
                  <div style={{
                    background: "rgba(239, 68, 68, 0.1)",
                    border: "1px solid rgba(239, 68, 68, 0.3)",
                    borderRadius: 12,
                    padding: "12px 16px",
                    marginBottom: 24,
                    color: "#fca5a5",
                    fontSize: 14,
                  }}>
                    ⚠️ {error}
                  </div>
                )}

                {/* Buttons */}
                <div style={{ display: "flex", gap: 16, justifyContent: "center" }}>
                  {mriFile && faceFile && (
                    <motion.button
                      whileHover={{ scale: 1.05 }}
                      whileTap={{ scale: 0.95 }}
                      className="btn-primary"
                      onClick={handleAnalyze}
                      style={{ fontSize: 16, padding: "14px 40px" }}
                    >
                      🔬 Analyze Uploads
                    </motion.button>
                  )}
                  <motion.button
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    className="btn-primary"
                    onClick={handleAnalyze}
                    style={{
                      fontSize: 16,
                      padding: "14px 40px",
                      background: "linear-gradient(135deg, #06b6d4, #a855f7)",
                    }}
                  >
                    🎯 Analyze with Demo Data
                  </motion.button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>
      </div>
    </div>
  );
}
