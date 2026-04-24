"use client";
import { useRef, useMemo } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls } from "@react-three/drei";
import * as THREE from "three";

function Brain({ autoRotate }) {
  const meshRef = useRef();
  const glowRef = useRef();

  const geometry = useMemo(() => {
    const geo = new THREE.SphereGeometry(1.8, 64, 64);
    const pos = geo.attributes.position;
    const vec = new THREE.Vector3();

    for (let i = 0; i < pos.count; i++) {
      vec.fromBufferAttribute(pos, i);
      const { x, y, z } = vec;

      // Brain-like deformations
      let displacement = 0;
      displacement += Math.sin(x * 3 + y * 2) * 0.12;
      displacement += Math.cos(y * 4 + z * 3) * 0.08;
      displacement += Math.sin(z * 5 + x * 2) * 0.06;

      // Sulci (grooves)
      displacement += Math.sin(y * 8) * Math.cos(x * 6) * 0.05;
      displacement += Math.sin(x * 10 + z * 8) * 0.03;

      // Hemisphere split
      if (Math.abs(x) < 0.08) displacement -= 0.15;

      // Flatten bottom slightly
      if (y < -0.5) displacement -= (Math.abs(y) - 0.5) * 0.3;

      vec.normalize().multiplyScalar(1.8 + displacement);
      pos.setXYZ(i, vec.x, vec.y, vec.z);
    }

    geo.computeVertexNormals();
    return geo;
  }, []);

  useFrame((state) => {
    if (meshRef.current && autoRotate) {
      meshRef.current.rotation.y += 0.003;
    }
    if (glowRef.current && autoRotate) {
      glowRef.current.rotation.y += 0.003;
    }
  });

  return (
    <group>
      {/* Main brain mesh */}
      <mesh ref={meshRef} geometry={geometry}>
        <meshPhysicalMaterial
          color="#c084fc"
          roughness={0.3}
          metalness={0.1}
          clearcoat={0.8}
          clearcoatRoughness={0.2}
          transparent
          opacity={0.85}
          emissive="#7c3aed"
          emissiveIntensity={0.15}
        />
      </mesh>

      {/* Glow shell */}
      <mesh ref={glowRef} geometry={geometry} scale={1.03}>
        <meshBasicMaterial
          color="#a855f7"
          transparent
          opacity={0.08}
          side={THREE.BackSide}
        />
      </mesh>
    </group>
  );
}

function Particles() {
  const ref = useRef();
  const count = 600;

  const positions = useMemo(() => {
    const arr = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      arr[i * 3] = (Math.random() - 0.5) * 15;
      arr[i * 3 + 1] = (Math.random() - 0.5) * 15;
      arr[i * 3 + 2] = (Math.random() - 0.5) * 15;
    }
    return arr;
  }, []);

  useFrame((state) => {
    if (ref.current) {
      ref.current.rotation.y += 0.0005;
      ref.current.rotation.x += 0.0002;
    }
  });

  return (
    <points ref={ref}>
      <bufferGeometry>
        <bufferAttribute attach="attributes-position" count={count} array={positions} itemSize={3} />
      </bufferGeometry>
      <pointsMaterial size={0.03} color="#a855f7" transparent opacity={0.5} sizeAttenuation />
    </points>
  );
}

export default function BrainViewer({ autoRotate = true, height = "500px" }) {
  return (
    <div style={{ width: "100%", height, position: "relative" }}>
      <Canvas camera={{ position: [0, 0, 5.5], fov: 45 }} dpr={[1, 1.5]}>
        <ambientLight intensity={0.4} />
        <directionalLight position={[5, 5, 5]} intensity={1} color="#e9d5ff" />
        <directionalLight position={[-5, -3, -5]} intensity={0.4} color="#06b6d4" />
        <pointLight position={[0, 3, 0]} intensity={0.8} color="#a855f7" distance={10} />
        <spotLight position={[0, -5, 3]} intensity={0.5} color="#ec4899" angle={0.4} />

        <Brain autoRotate={autoRotate} />
        <Particles />

        <OrbitControls
          enableZoom={true}
          enablePan={false}
          minDistance={3}
          maxDistance={10}
          autoRotate={false}
        />
      </Canvas>
    </div>
  );
}
