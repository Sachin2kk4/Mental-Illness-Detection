import "./globals.css";

export const metadata = {
  title: "NeuroScan AI — Mental Illness Detection",
  description: "Federated Multimodal Deep Learning Framework for Mental Illness Detection using MRI and Facial Expressions with Advanced 3D UI",
  keywords: "mental health, AI, MRI, facial expression, deep learning, federated learning",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <head>
        <link
          href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Outfit:wght@300;400;500;600;700;800&display=swap"
          rel="stylesheet"
        />
      </head>
      <body style={{ fontFamily: "'Inter', sans-serif" }}>
        {children}
      </body>
    </html>
  );
}
