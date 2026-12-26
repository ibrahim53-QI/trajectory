"use client";

import { Canvas, useFrame } from "@react-three/fiber";
import { Float, Line, OrbitControls, Stars } from "@react-three/drei";
import { useEffect, useRef, useState } from "react";
import * as THREE from "three";

function OrbitNode({ position, color, scale = 0.09 }: { position: [number, number, number]; color: string; scale?: number }) {
  return <Float speed={1.2} rotationIntensity={0.2} floatIntensity={0.35}>
    <mesh position={position}>
      <icosahedronGeometry args={[scale, 2]} />
      <meshStandardMaterial color={color} emissive={color} emissiveIntensity={1.8} roughness={0.25} metalness={0.35} />
    </mesh>
  </Float>;
}

function Core() {
  const ref = useRef<THREE.Mesh>(null);
  useFrame((_, delta) => { if (ref.current) ref.current.rotation.y += delta * 0.12; });
  return <mesh ref={ref}>
    <icosahedronGeometry args={[0.62, 2]} />
    <meshStandardMaterial color="#b6a5ff" emissive="#6650d8" emissiveIntensity={0.7} roughness={0.28} metalness={0.55} wireframe />
  </mesh>;
}

export default function CareerOrbit({ skills }: { skills: { is_required: boolean; reported: boolean }[] }) {
  const [showScene, setShowScene] = useState(false);
  useEffect(() => {
    const motion = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => {
      const gl = !motion.matches && document.createElement("canvas").getContext("webgl2");
      setShowScene(Boolean(gl));
      if (gl) gl.getExtension("WEBGL_lose_context")?.loseContext();
    };
    update();
    motion.addEventListener("change", update);
    return () => motion.removeEventListener("change", update);
  }, []);
  if (!showScene) return <div className="orbit-static" aria-hidden="true" />;

  const points = skills.map((_, i): [number, number, number] => {
    const angle = 2 * Math.PI * i / skills.length;
    return [1.45 * Math.cos(angle), 1.4 * Math.sin(angle), 0.4 * Math.cos(2 * angle)];
  });
  return <div className="orbit-canvas" aria-label="Interactive 3D visualization of connected career skills">
    <Canvas camera={{ position: [0, 0, 5.2], fov: 42 }} dpr={[1, 1.5]}>
      <ambientLight intensity={0.7} />
      <pointLight position={[3, 3, 3]} intensity={24} color="#a995ff" />
      <pointLight position={[-3, -2, 2]} intensity={12} color="#65d9ca" />
      <Stars radius={35} depth={18} count={650} factor={1.5} fade speed={0.25} />
      <Core />
      {points.map((p, i) => <group key={i}>
        <Line points={[[0, 0, 0], p]} color={skills[i].is_required ? "#8b79df" : "#5c6a9d"} transparent opacity={0.42} lineWidth={0.8} />
        <OrbitNode position={p} scale={skills[i].reported ? 0.15 : 0.09}
          color={skills[i].is_required ? "#b29cff" : "#6bd9c7"} />
      </group>)}
      <OrbitControls enableZoom={false} enablePan={false} autoRotate autoRotateSpeed={0.35} minPolarAngle={Math.PI / 2.7} maxPolarAngle={Math.PI / 1.7} />
    </Canvas>
  </div>;
}
