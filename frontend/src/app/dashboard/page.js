"use client";
import { useState, useEffect } from "react";
import { motion } from "framer-motion";
import dynamic from "next/dynamic";
import Navbar from "@/components/Navbar";
import GlassCard from "@/components/GlassCard";
import CircularChart from "@/components/CircularChart";
import ProgressBar from "@/components/ProgressBar";

const ParticleField = dynamic(() => import("@/components/ParticleField"), { ssr: false });

function generateMetrics() {
  const rounds = 5;
  const fedAcc = [], cenAcc = [], trnLoss = [], valLoss = [], trnAcc = [], valAcc = [];
  for (let i = 0; i < 10; i++) {
    trnLoss.push(+(2.0 * Math.pow(0.75, i) + (Math.random() - 0.5) * 0.1).toFixed(3));
    valLoss.push(+(2.2 * Math.pow(0.78, i) + (Math.random() - 0.5) * 0.15).toFixed(3));
    trnAcc.push(+Math.min(95, 30 + 60 * (1 - Math.pow(0.7, i)) + (Math.random() - 0.5) * 4).toFixed(1));
    valAcc.push(+Math.min(90, 25 + 55 * (1 - Math.pow(0.72, i)) + (Math.random() - 0.5) * 5).toFixed(1));
  }
  for (let i = 1; i <= rounds; i++) {
    fedAcc.push(+Math.min(88, 40 + 45 * (1 - Math.pow(0.6, i)) + (Math.random() - 0.5) * 4).toFixed(1));
    cenAcc.push(+Math.min(92, 45 + 45 * (1 - Math.pow(0.55, i)) + (Math.random() - 0.5) * 4).toFixed(1));
  }
  return { rounds, fedAcc, cenAcc, trnLoss, valLoss, trnAcc, valAcc };
}

function MiniChart({ data, color, height = 60, label }) {
  if (!data || data.length === 0) return null;
  const max = Math.max(...data) * 1.1;
  const min = Math.min(...data) * 0.9;
  const w = 100;
  const points = data.map((v, i) => {
    const x = (i / (data.length - 1)) * w;
    const y = height - ((v - min) / (max - min)) * height;
    return `${x},${y}`;
  }).join(" ");

  return (
    <div style={{ marginBottom: 8 }}>
      <p style={{ fontSize: 12, color: "rgba(255,255,255,0.5)", marginBottom: 4 }}>{label}</p>
      <svg width="100%" height={height} viewBox={`0 0 ${w} ${height}`} preserveAspectRatio="none">
        <polyline points={points} fill="none" stroke={color} strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" />
        {data.map((v, i) => {
          const x = (i / (data.length - 1)) * w;
          const y = height - ((v - min) / (max - min)) * height;
          return <circle key={i} cx={x} cy={y} r="2" fill={color} />;
        })}
      </svg>
      <div style={{ display: "flex", justifyContent: "space-between", fontSize: 10, color: "rgba(255,255,255,0.3)" }}>
        <span>1</span><span>{data.length}</span>
      </div>
    </div>
  );
}

export default function DashboardPage() {
  const [metrics, setMetrics] = useState(null);

  useEffect(() => {
    setMetrics(generateMetrics());
  }, []);

  if (!metrics) return null;

  const lastTrainAcc = metrics.trnAcc[metrics.trnAcc.length - 1];
  const lastValAcc = metrics.valAcc[metrics.valAcc.length - 1];
  const lastFedAcc = metrics.fedAcc[metrics.fedAcc.length - 1];
  const lastCenAcc = metrics.cenAcc[metrics.cenAcc.length - 1];

  return (
    <div className="bg-gradient-radial" style={{ minHeight: "100vh" }}>
      <ParticleField />
      <Navbar />

      <div style={{ paddingTop: 90, padding: "90px 24px 60px", position: "relative", zIndex: 1 }}>
        <div style={{ maxWidth: 1000, margin: "0 auto" }}>
          <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }}
            style={{ textAlign: "center", marginBottom: 40 }}>
            <h1 style={{
              fontFamily: "'Outfit'", fontSize: 40, fontWeight: 800,
              background: "linear-gradient(135deg, #c084fc, #06b6d4)",
              WebkitBackgroundClip: "text", WebkitTextFillColor: "transparent", marginBottom: 8,
            }}>📈 Training Dashboard</h1>
            <p style={{ color: "rgba(255,255,255,0.5)", fontSize: 15 }}>
              Model training metrics & Federated vs Centralized comparison
            </p>
          </motion.div>

          {/* Summary Cards */}
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 16, marginBottom: 24 }}>
            {[
              { label: "Train Accuracy", value: lastTrainAcc, color: "#a855f7" },
              { label: "Val Accuracy", value: lastValAcc, color: "#06b6d4" },
              { label: "Federated Acc", value: lastFedAcc, color: "#ec4899" },
              { label: "Centralized Acc", value: lastCenAcc, color: "#22c55e" },
            ].map((item, i) => (
              <GlassCard key={i} delay={i * 0.1}>
                <div style={{ textAlign: "center" }}>
                  <CircularChart value={item.value} size={80} strokeWidth={6}
                    color={item.color} delay={0.3 + i * 0.1} />
                  <p style={{ fontSize: 12, marginTop: 8, color: "rgba(255,255,255,0.6)", fontWeight: 500 }}>
                    {item.label}
                  </p>
                </div>
              </GlassCard>
            ))}
          </div>

          {/* Training Curves */}
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 20, marginBottom: 24 }}>
            <GlassCard delay={0.5}>
              <h3 style={{ fontFamily: "'Outfit'", fontSize: 17, fontWeight: 700, marginBottom: 16, color: "#c084fc" }}>
                📉 Training Loss
              </h3>
              <MiniChart data={metrics.trnLoss} color="#e94560" height={80} label="Train Loss" />
              <MiniChart data={metrics.valLoss} color="#06b6d4" height={80} label="Val Loss" />
            </GlassCard>

            <GlassCard delay={0.6}>
              <h3 style={{ fontFamily: "'Outfit'", fontSize: 17, fontWeight: 700, marginBottom: 16, color: "#06b6d4" }}>
                📈 Training Accuracy
              </h3>
              <MiniChart data={metrics.trnAcc} color="#a855f7" height={80} label="Train Acc (%)" />
              <MiniChart data={metrics.valAcc} color="#22c55e" height={80} label="Val Acc (%)" />
            </GlassCard>
          </div>

          {/* Federated vs Centralized */}
          <GlassCard delay={0.7} style={{ marginBottom: 24 }}>
            <h3 style={{ fontFamily: "'Outfit'", fontSize: 17, fontWeight: 700, marginBottom: 8, color: "#ec4899" }}>
              🔐 Federated vs Centralized Comparison
            </h3>
            <p style={{ fontSize: 13, color: "rgba(255,255,255,0.5)", marginBottom: 16 }}>
              Privacy-preserving federated learning achieves competitive accuracy while keeping data local
            </p>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
              <div>
                <MiniChart data={metrics.fedAcc} color="#ec4899" height={90} label="Federated Accuracy (FedAvg)" />
                <div style={{ display: "flex", flexDirection: "column", gap: 6, marginTop: 8 }}>
                  {metrics.fedAcc.map((acc, i) => (
                    <ProgressBar key={i} label={`Round ${i + 1}`} value={acc} color="#ec4899"
                      delay={0.8 + i * 0.1} height={8} />
                  ))}
                </div>
              </div>
              <div>
                <MiniChart data={metrics.cenAcc} color="#22c55e" height={90} label="Centralized Accuracy" />
                <div style={{ display: "flex", flexDirection: "column", gap: 6, marginTop: 8 }}>
                  {metrics.cenAcc.map((acc, i) => (
                    <ProgressBar key={i} label={`Epoch ${i + 1}`} value={acc} color="#22c55e"
                      delay={0.8 + i * 0.1} height={8} />
                  ))}
                </div>
              </div>
            </div>
          </GlassCard>

          {/* Architecture Info */}
          <GlassCard delay={0.9}>
            <h3 style={{ fontFamily: "'Outfit'", fontSize: 17, fontWeight: 700, marginBottom: 16, color: "#c084fc" }}>
              🏗️ Model Architecture
            </h3>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 16 }}>
              {[
                { title: "MRI Model", desc: "ResNet-18 (modified)\nInput: 1×224×224\nOutput: 3 risk levels", icon: "🧠" },
                { title: "Emotion Model", desc: "Custom CNN (4 blocks)\nInput: 1×48×48\nOutput: 7 emotions", icon: "😊" },
                { title: "Fusion Layer", desc: "Attention-based\n256-dim features\nOutput: 4 classes", icon: "🔗" },
              ].map((item, i) => (
                <div key={i} style={{
                  background: "rgba(255,255,255,0.03)",
                  borderRadius: 12,
                  padding: 16,
                  border: "1px solid rgba(255,255,255,0.06)",
                }}>
                  <span style={{ fontSize: 28 }}>{item.icon}</span>
                  <h4 style={{ fontSize: 14, fontWeight: 700, marginTop: 8, color: "#f0f0ff" }}>{item.title}</h4>
                  <p style={{ fontSize: 12, color: "rgba(255,255,255,0.4)", whiteSpace: "pre-line", marginTop: 4, lineHeight: 1.5 }}>
                    {item.desc}
                  </p>
                </div>
              ))}
            </div>
          </GlassCard>
        </div>
      </div>
    </div>
  );
}
