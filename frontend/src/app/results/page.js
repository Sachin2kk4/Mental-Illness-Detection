"use client";
import { useEffect, useState } from "react";
import { motion } from "framer-motion";
import { useRouter } from "next/navigation";
import dynamic from "next/dynamic";
import Link from "next/link";
import Navbar from "@/components/Navbar";
import GlassCard from "@/components/GlassCard";
import CircularChart from "@/components/CircularChart";
import ProgressBar from "@/components/ProgressBar";

const ParticleField = dynamic(() => import("@/components/ParticleField"), { ssr: false });

const emotionEmojis = {
  Angry: "😠", Disgust: "🤢", Fear: "😨",
  Happy: "😊", Sad: "😢", Surprise: "😲", Neutral: "😐",
};

const riskColors = { "Low Risk": "#22c55e", "Medium Risk": "#eab308", "High Risk": "#ef4444" };
const predColors = { Normal: "#22c55e", Mild: "#06b6d4", Moderate: "#eab308", Severe: "#ef4444" };

export default function ResultsPage() {
  const [result, setResult] = useState(null);
  const router = useRouter();

  useEffect(() => {
    const data = sessionStorage.getItem("analysisResult");
    if (data) {
      setResult(JSON.parse(data));
    } else {
      router.push("/analyze");
    }
  }, [router]);

  if (!result) return null;

  const predColor = predColors[result.final_prediction] || "#a855f7";
  const riskColor = riskColors[result.mri_risk] || "#eab308";

  return (
    <div className="bg-gradient-radial" style={{ minHeight: "100vh" }}>
      <ParticleField />
      <Navbar />

      <div style={{ paddingTop: 90, padding: "90px 24px 60px", position: "relative", zIndex: 1 }}>
        <div style={{ maxWidth: 1000, margin: "0 auto" }}>
          {/* Header */}
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            style={{ textAlign: "center", marginBottom: 40 }}>
            <h1 style={{
              fontFamily: "'Outfit', sans-serif", fontSize: 40, fontWeight: 800,
              background: "linear-gradient(135deg, #c084fc, #06b6d4)",
              WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent", marginBottom: 8,
            }}>📊 Analysis Results</h1>
            <p style={{ color: "rgba(255,255,255,0.5)", fontSize: 15 }}>
              AI-powered multimodal assessment complete
            </p>
          </motion.div>

          {/* Top 3 Cards */}
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 20, marginBottom: 24 }}>
            {/* Emotion Card */}
            <GlassCard delay={0.1}>
              <div style={{ textAlign: "center" }}>
                <span style={{ fontSize: 48 }}>{emotionEmojis[result.emotion] || "🤔"}</span>
                <h3 style={{ fontFamily: "'Outfit'", fontSize: 18, fontWeight: 700, marginTop: 8, color: "#c084fc" }}>
                  Emotion Detected
                </h3>
                <p style={{ fontSize: 22, fontWeight: 800, marginTop: 4 }}>{result.emotion}</p>
                <CircularChart value={result.emotion_confidence} size={100} color="#a855f7" label="Confidence" delay={0.3} />
              </div>
            </GlassCard>

            {/* MRI Risk Card */}
            <GlassCard delay={0.2}>
              <div style={{ textAlign: "center" }}>
                <span style={{ fontSize: 48 }}>🧠</span>
                <h3 style={{ fontFamily: "'Outfit'", fontSize: 18, fontWeight: 700, marginTop: 8, color: riskColor }}>
                  MRI Risk Level
                </h3>
                <p style={{ fontSize: 22, fontWeight: 800, marginTop: 4, color: riskColor }}>{result.mri_risk}</p>
                <CircularChart value={result.mri_confidence} size={100} color={riskColor} label="Confidence" delay={0.5} />
              </div>
            </GlassCard>

            {/* Final Prediction Card */}
            <GlassCard delay={0.3} style={{ background: "rgba(168, 85, 247, 0.08)", borderColor: `${predColor}40` }}>
              <div style={{ textAlign: "center" }}>
                <span style={{ fontSize: 48 }}>🎯</span>
                <h3 style={{ fontFamily: "'Outfit'", fontSize: 18, fontWeight: 700, marginTop: 8, color: predColor }}>
                  Final Prediction
                </h3>
                <p style={{ fontSize: 26, fontWeight: 900, marginTop: 4, color: predColor }}>{result.final_prediction}</p>
                <CircularChart value={result.overall_confidence} size={110} strokeWidth={10} color={predColor} label="Overall Confidence" delay={0.7} />
              </div>
            </GlassCard>
          </div>

          {/* Detailed Breakdown */}
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20, marginBottom: 24 }}>
            {/* All Emotions */}
            <GlassCard delay={0.5}>
              <h3 style={{ fontFamily: "'Outfit'", fontSize: 17, fontWeight: 700, marginBottom: 16, color: "#c084fc" }}>
                😊 Emotion Breakdown
              </h3>
              <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
                {Object.entries(result.all_emotions || {}).map(([emotion, score], i) => (
                  <ProgressBar key={emotion} label={`${emotionEmojis[emotion] || ""} ${emotion}`}
                    value={score} delay={0.6 + i * 0.08} color="#a855f7" />
                ))}
              </div>
            </GlassCard>

            {/* All Predictions */}
            <GlassCard delay={0.6}>
              <h3 style={{ fontFamily: "'Outfit'", fontSize: 17, fontWeight: 700, marginBottom: 16, color: "#06b6d4" }}>
                🎯 Prediction Breakdown
              </h3>
              <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
                {Object.entries(result.all_predictions || {}).map(([level, score], i) => (
                  <ProgressBar key={level} label={level} value={score}
                    delay={0.7 + i * 0.1} color={predColors[level]} />
                ))}
              </div>

              <div style={{ marginTop: 20, paddingTop: 16, borderTop: "1px solid rgba(255,255,255,0.1)" }}>
                <h4 style={{ fontSize: 14, fontWeight: 600, marginBottom: 12, color: "rgba(255,255,255,0.7)" }}>
                  🧠 MRI Risk Scores
                </h4>
                {Object.entries(result.all_risks || {}).map(([risk, score], i) => (
                  <ProgressBar key={risk} label={risk} value={score}
                    delay={1 + i * 0.1} color={riskColors[risk]} height={8} />
                ))}
              </div>
            </GlassCard>
          </div>

          {/* Attention Weights */}
          {result.attention_weights && (
            <GlassCard delay={0.8} style={{ marginBottom: 24 }}>
              <h3 style={{ fontFamily: "'Outfit'", fontSize: 17, fontWeight: 700, marginBottom: 16, color: "#ec4899" }}>
                ⚖️ Fusion Attention Weights
              </h3>
              <p style={{ fontSize: 13, color: "rgba(255,255,255,0.5)", marginBottom: 12 }}>
                How much the model relied on each modality for the final prediction
              </p>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 16 }}>
                <div style={{ textAlign: "center" }}>
                  <CircularChart value={result.attention_weights.mri_weight * 100} size={90}
                    color="#a855f7" label="MRI Weight" delay={1} />
                </div>
                <div style={{ textAlign: "center" }}>
                  <CircularChart value={result.attention_weights.emotion_weight * 100} size={90}
                    color="#06b6d4" label="Emotion Weight" delay={1.1} />
                </div>
              </div>
            </GlassCard>
          )}

          {/* Actions */}
          <div style={{ display: "flex", gap: 16, justifyContent: "center" }}>
            <Link href="/analyze">
              <motion.button whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}
                className="btn-primary" style={{ padding: "12px 32px" }}>
                🔬 New Analysis
              </motion.button>
            </Link>
            <Link href="/dashboard">
              <motion.button whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}
                className="btn-outline" style={{ padding: "12px 32px" }}>
                📈 View Dashboard
              </motion.button>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}
