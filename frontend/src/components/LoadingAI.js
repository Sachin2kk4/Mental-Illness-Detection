"use client";
import { motion } from "framer-motion";
import { useState, useEffect } from "react";

const stages = [
  { text: "Preprocessing MRI scan...", icon: "🧠" },
  { text: "Analyzing brain structures...", icon: "🔬" },
  { text: "Detecting facial emotions...", icon: "😊" },
  { text: "Multimodal fusion processing...", icon: "🔗" },
  { text: "Generating predictions...", icon: "📊" },
];

function NeuralNode({ x, y, delay }) {
  return (
    <motion.circle
      cx={x} cy={y} r={4}
      fill="#a855f7"
      initial={{ opacity: 0.3, r: 3 }}
      animate={{ opacity: [0.3, 1, 0.3], r: [3, 5, 3] }}
      transition={{ duration: 1.5, repeat: Infinity, delay }}
    />
  );
}

function NeuralConnection({ x1, y1, x2, y2, delay }) {
  return (
    <motion.line
      x1={x1} y1={y1} x2={x2} y2={y2}
      stroke="#a855f7"
      strokeWidth={1}
      initial={{ opacity: 0.1 }}
      animate={{ opacity: [0.1, 0.5, 0.1] }}
      transition={{ duration: 2, repeat: Infinity, delay }}
    />
  );
}

export default function LoadingAI() {
  const [currentStage, setCurrentStage] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setCurrentStage((prev) => (prev + 1) % stages.length);
    }, 2000);
    return () => clearInterval(interval);
  }, []);

  // Neural network layout
  const layers = [
    [{ x: 60, y: 30 }, { x: 60, y: 70 }, { x: 60, y: 110 }],
    [{ x: 130, y: 20 }, { x: 130, y: 55 }, { x: 130, y: 90 }, { x: 130, y: 125 }],
    [{ x: 200, y: 30 }, { x: 200, y: 70 }, { x: 200, y: 110 }],
    [{ x: 270, y: 50 }, { x: 270, y: 90 }],
  ];

  const connections = [];
  for (let l = 0; l < layers.length - 1; l++) {
    for (const from of layers[l]) {
      for (const to of layers[l + 1]) {
        connections.push({ ...from, x2: to.x, y2: to.y });
      }
    }
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        gap: 24,
        padding: 40,
      }}
    >
      {/* Neural Network Animation */}
      <svg width={330} height={140} viewBox="0 0 330 140">
        {connections.map((c, i) => (
          <NeuralConnection key={i} x1={c.x} y1={c.y} x2={c.x2} y2={c.y2} delay={i * 0.08} />
        ))}
        {layers.flat().map((node, i) => (
          <NeuralNode key={i} x={node.x} y={node.y} delay={i * 0.12} />
        ))}
      </svg>

      {/* Spinning ring */}
      <div style={{ position: "relative", width: 60, height: 60 }}>
        <motion.div
          animate={{ rotate: 360 }}
          transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
          style={{
            width: 60,
            height: 60,
            borderRadius: "50%",
            border: "3px solid transparent",
            borderTopColor: "#a855f7",
            borderRightColor: "#06b6d4",
            position: "absolute",
          }}
        />
        <div style={{
          position: "absolute",
          top: "50%", left: "50%",
          transform: "translate(-50%, -50%)",
          fontSize: 24,
        }}>
          {stages[currentStage].icon}
        </div>
      </div>

      {/* Stage text */}
      <motion.p
        key={currentStage}
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        exit={{ opacity: 0, y: -10 }}
        style={{
          color: "rgba(255,255,255,0.8)",
          fontSize: 15,
          fontWeight: 500,
          textAlign: "center",
        }}
      >
        {stages[currentStage].text}
      </motion.p>

      {/* Progress dots */}
      <div style={{ display: "flex", gap: 6 }}>
        {stages.map((_, i) => (
          <motion.div
            key={i}
            animate={{
              scale: i === currentStage ? 1.3 : 1,
              background: i === currentStage ? "#a855f7" : "rgba(255,255,255,0.2)",
            }}
            style={{
              width: 8, height: 8,
              borderRadius: "50%",
              transition: "all 0.3s",
            }}
          />
        ))}
      </div>
    </motion.div>
  );
}
