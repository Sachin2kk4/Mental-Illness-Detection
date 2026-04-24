"use client";
import { motion } from "framer-motion";
import dynamic from "next/dynamic";
import Link from "next/link";
import Navbar from "@/components/Navbar";
import GlassCard from "@/components/GlassCard";

const BrainViewer = dynamic(() => import("@/components/BrainViewer"), { ssr: false });
const ParticleField = dynamic(() => import("@/components/ParticleField"), { ssr: false });

const features = [
  { icon: "🧠", title: "MRI Analysis", desc: "ResNet-18 CNN analyzes brain scans for structural anomalies and risk patterns" },
  { icon: "😊", title: "Emotion Detection", desc: "CNN + LSTM model detects 7 facial emotions from images and video frames" },
  { icon: "🔗", title: "Multimodal Fusion", desc: "Attention-based fusion combines both modalities for accurate prediction" },
  { icon: "🔐", title: "Federated Learning", desc: "Privacy-preserving training using Flower — data never leaves the client" },
  { icon: "📊", title: "Grad-CAM", desc: "Visual explanations showing which brain regions the AI focuses on" },
  { icon: "🎨", title: "3D Visualization", desc: "Interactive 3D brain model with real-time rendering and orbit controls" },
];

export default function HomePage() {
  return (
    <div className="bg-gradient-radial" style={{ minHeight: "100vh" }}>
      <ParticleField />
      <Navbar />

      {/* Hero Section */}
      <section style={{
        minHeight: "100vh",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        padding: "80px 24px 40px",
        position: "relative",
        zIndex: 1,
      }}>
        <div style={{
          maxWidth: 1200,
          width: "100%",
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          gap: 40,
          alignItems: "center",
        }}>
          {/* Left: Text */}
          <div>
            <motion.div
              initial={{ opacity: 0, x: -40 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.8 }}
            >
              <span style={{
                display: "inline-block",
                padding: "6px 16px",
                borderRadius: 20,
                background: "rgba(168, 85, 247, 0.15)",
                border: "1px solid rgba(168, 85, 247, 0.3)",
                fontSize: 13,
                fontWeight: 500,
                color: "#c084fc",
                marginBottom: 20,
              }}>
                🧠 AI-Powered Mental Health Analysis
              </span>

              <h1 style={{
                fontFamily: "'Outfit', sans-serif",
                fontSize: "clamp(32px, 4vw, 56px)",
                fontWeight: 800,
                lineHeight: 1.15,
                marginBottom: 20,
              }}>
                <span style={{
                  background: "linear-gradient(135deg, #f0f0ff 0%, #c084fc 50%, #06b6d4 100%)",
                  WebkitBackgroundClip: "text",
                  WebkitTextFillColor: "transparent",
                }}>
                  NeuroScan AI
                </span>
                <br />
                <span style={{ color: "rgba(255,255,255,0.7)", fontSize: "0.55em" }}>
                  Federated Multimodal Deep Learning for Mental Illness Detection
                </span>
              </h1>

              <p style={{
                color: "rgba(255,255,255,0.5)",
                fontSize: 16,
                lineHeight: 1.7,
                marginBottom: 32,
                maxWidth: 480,
              }}>
                Upload MRI brain scans and facial images. Our AI analyzes both modalities
                using privacy-preserving federated learning to detect mental health conditions
                with explainable predictions.
              </p>

              <div style={{ display: "flex", gap: 16, flexWrap: "wrap" }}>
                <Link href="/analyze">
                  <motion.button
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    className="btn-primary animate-pulse-glow"
                    style={{ fontSize: 16, padding: "14px 36px" }}
                  >
                    🔬 Start Analysis
                  </motion.button>
                </Link>
                <Link href="/dashboard">
                  <motion.button
                    whileHover={{ scale: 1.05 }}
                    whileTap={{ scale: 0.95 }}
                    className="btn-outline"
                    style={{ fontSize: 16, padding: "14px 36px" }}
                  >
                    📈 View Dashboard
                  </motion.button>
                </Link>
              </div>
            </motion.div>
          </div>

          {/* Right: 3D Brain */}
          <motion.div
            initial={{ opacity: 0, scale: 0.8 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 1, delay: 0.3 }}
          >
            <BrainViewer autoRotate={true} height="450px" />
          </motion.div>
        </div>
      </section>

      {/* Features Section */}
      <section style={{
        padding: "60px 24px 100px",
        position: "relative",
        zIndex: 1,
      }}>
        <motion.h2
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          style={{
            fontFamily: "'Outfit', sans-serif",
            textAlign: "center",
            fontSize: 36,
            fontWeight: 700,
            marginBottom: 48,
            background: "linear-gradient(135deg, #c084fc, #06b6d4)",
            WebkitBackgroundClip: "text",
            WebkitTextFillColor: "transparent",
          }}
        >
          Powered by Cutting-Edge AI
        </motion.h2>

        <div style={{
          maxWidth: 1100,
          margin: "0 auto",
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(300px, 1fr))",
          gap: 20,
        }}>
          {features.map((f, i) => (
            <GlassCard key={i} delay={i * 0.1}>
              <div style={{ fontSize: 36, marginBottom: 12 }}>{f.icon}</div>
              <h3 style={{
                fontFamily: "'Outfit', sans-serif",
                fontSize: 20,
                fontWeight: 700,
                marginBottom: 8,
                color: "#f0f0ff",
              }}>
                {f.title}
              </h3>
              <p style={{ color: "rgba(255,255,255,0.5)", fontSize: 14, lineHeight: 1.6 }}>
                {f.desc}
              </p>
            </GlassCard>
          ))}
        </div>
      </section>
    </div>
  );
}
