"use client";
import { useState, useRef } from "react";
import { motion, AnimatePresence } from "framer-motion";

export default function FileUpload({ label, accept = "image/*", onFileSelect, icon = "📁" }) {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [isDragOver, setIsDragOver] = useState(false);
  const inputRef = useRef(null);

  const handleFile = (f) => {
    if (!f) return;
    setFile(f);
    onFileSelect?.(f);
    const reader = new FileReader();
    reader.onload = (e) => setPreview(e.target.result);
    reader.readAsDataURL(f);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragOver(false);
    const f = e.dataTransfer.files[0];
    if (f) handleFile(f);
  };

  const handleRemove = (e) => {
    e.stopPropagation();
    setFile(null);
    setPreview(null);
    onFileSelect?.(null);
    if (inputRef.current) inputRef.current.value = "";
  };

  return (
    <div>
      <label style={{
        display: "block",
        fontSize: 14,
        fontWeight: 600,
        color: "rgba(255,255,255,0.8)",
        marginBottom: 8,
      }}>
        {icon} {label}
      </label>

      <motion.div
        whileHover={{ scale: 1.01 }}
        onClick={() => !file && inputRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setIsDragOver(true); }}
        onDragLeave={() => setIsDragOver(false)}
        onDrop={handleDrop}
        style={{
          border: `2px dashed ${isDragOver ? "#a855f7" : "rgba(168, 85, 247, 0.3)"}`,
          borderRadius: 16,
          padding: file ? 16 : "40px 20px",
          textAlign: "center",
          cursor: file ? "default" : "pointer",
          background: isDragOver ? "rgba(168, 85, 247, 0.08)" : "rgba(168, 85, 247, 0.03)",
          transition: "all 0.3s ease",
          minHeight: 160,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          justifyContent: "center",
          position: "relative",
        }}
      >
        <input
          ref={inputRef}
          type="file"
          accept={accept}
          onChange={(e) => handleFile(e.target.files[0])}
          style={{ display: "none" }}
        />

        <AnimatePresence mode="wait">
          {preview ? (
            <motion.div
              key="preview"
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              style={{ position: "relative", width: "100%" }}
            >
              <img
                src={preview}
                alt="Preview"
                style={{
                  maxWidth: "100%",
                  maxHeight: 180,
                  borderRadius: 12,
                  objectFit: "contain",
                  margin: "0 auto",
                  display: "block",
                }}
              />
              <motion.button
                whileHover={{ scale: 1.1 }}
                whileTap={{ scale: 0.9 }}
                onClick={handleRemove}
                style={{
                  position: "absolute",
                  top: -8,
                  right: -8,
                  width: 28,
                  height: 28,
                  borderRadius: "50%",
                  background: "#ef4444",
                  color: "white",
                  border: "none",
                  cursor: "pointer",
                  fontSize: 14,
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                ✕
              </motion.button>
              <p style={{ marginTop: 8, fontSize: 12, color: "rgba(255,255,255,0.5)" }}>
                {file?.name}
              </p>
            </motion.div>
          ) : (
            <motion.div
              key="placeholder"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
            >
              <div style={{ fontSize: 40, marginBottom: 12 }}>{icon}</div>
              <p style={{ color: "rgba(255,255,255,0.6)", fontSize: 14 }}>
                Drag & drop or <span style={{ color: "#a855f7", fontWeight: 600 }}>click to upload</span>
              </p>
              <p style={{ color: "rgba(255,255,255,0.3)", fontSize: 12, marginTop: 4 }}>
                PNG, JPG, JPEG supported
              </p>
            </motion.div>
          )}
        </AnimatePresence>
      </motion.div>
    </div>
  );
}
