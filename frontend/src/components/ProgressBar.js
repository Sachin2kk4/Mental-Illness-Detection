"use client";
import { motion } from "framer-motion";
import { useEffect, useState } from "react";

function getColor(value) {
  if (value < 30) return "#22c55e";
  if (value < 60) return "#eab308";
  if (value < 80) return "#f97316";
  return "#ef4444";
}

export default function ProgressBar({ value = 0, label = "", showPercentage = true, color = null, delay = 0, height = 12 }) {
  const [animatedWidth, setAnimatedWidth] = useState(0);
  const barColor = color || getColor(value);

  useEffect(() => {
    const timer = setTimeout(() => setAnimatedWidth(value), delay * 1000 + 200);
    return () => clearTimeout(timer);
  }, [value, delay]);

  return (
    <div style={{ width: "100%" }}>
      {(label || showPercentage) && (
        <div style={{
          display: "flex",
          justifyContent: "space-between",
          marginBottom: 6,
          fontSize: 13,
        }}>
          <span style={{ color: "rgba(255,255,255,0.7)", fontWeight: 500 }}>{label}</span>
          {showPercentage && (
            <motion.span
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: delay + 0.3 }}
              style={{ color: barColor, fontWeight: 600 }}
            >
              {Math.round(animatedWidth)}%
            </motion.span>
          )}
        </div>
      )}
      <div style={{
        background: "rgba(255,255,255,0.08)",
        borderRadius: height / 2,
        overflow: "hidden",
        height,
      }}>
        <motion.div
          initial={{ width: 0 }}
          animate={{ width: `${animatedWidth}%` }}
          transition={{ duration: 1.5, delay, ease: "easeOut" }}
          style={{
            height: "100%",
            borderRadius: height / 2,
            background: `linear-gradient(90deg, ${barColor}, ${barColor}cc)`,
            boxShadow: `0 0 10px ${barColor}80`,
            position: "relative",
          }}
        />
      </div>
    </div>
  );
}
