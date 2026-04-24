"use client";
import { motion } from "framer-motion";

export default function GlassCard({ children, className = "", delay = 0, style = {}, hover = true, ...props }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, delay, ease: "easeOut" }}
      whileHover={hover ? { scale: 1.02, y: -4 } : {}}
      style={{
        background: "rgba(255, 255, 255, 0.05)",
        backdropFilter: "blur(16px)",
        WebkitBackdropFilter: "blur(16px)",
        border: "1px solid rgba(255, 255, 255, 0.1)",
        borderRadius: 16,
        padding: 24,
        transition: "box-shadow 0.3s ease, border-color 0.3s ease",
        ...style,
      }}
      onMouseEnter={(e) => {
        if (hover) {
          e.currentTarget.style.borderColor = "rgba(168, 85, 247, 0.4)";
          e.currentTarget.style.boxShadow = "0 0 20px rgba(168, 85, 247, 0.3)";
        }
      }}
      onMouseLeave={(e) => {
        if (hover) {
          e.currentTarget.style.borderColor = "rgba(255,255,255,0.1)";
          e.currentTarget.style.boxShadow = "none";
        }
      }}
      {...props}
    >
      {children}
    </motion.div>
  );
}
