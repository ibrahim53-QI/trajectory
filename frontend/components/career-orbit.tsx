"use client";

import { Canvas, useFrame } from "@react-three/fiber";
import { Float, Line, OrbitControls, Stars } from "@react-three/drei";
import { useRef } from "react";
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

export default function CareerOrbit() {
  const points: [number, number, number][] = [
    [-1.55, 0.55, 0.2], [-1.15, -0.85, -0.35], [0.1, 1.35, -0.25],
    [1.55, 0.65, 0.1], [1.3, -0.95, -0.3], [0.05, -1.45, 0.15],
  ];
  return <div className="orbit-canvas" aria-label="Interactive 3D visualization of connected career skills">
    <Canvas camera={{ position: [0, 0, 5.2], fov: 42 }} dpr={[1, 1.5]}>
      <ambientLight intensity={0.7} />
      <pointLight position={[3, 3, 3]} intensity={24} color="#a995ff" />
      <pointLight position={[-3, -2, 2]} intensity={12} color="#65d9ca" />
      <Stars radius={35} depth={18} count={650} factor={1.5} fade speed={0.25} />
      <Core />
      {points.map((p, i) => <group key={i}>
        <Line points={[[0, 0, 0], p]} color={i % 2 ? "#5c6a9d" : "#8b79df"} transparent opacity={0.42} lineWidth={0.8} />
        <OrbitNode position={p} color={i % 2 ? "#6bd9c7" : "#b29cff"} />
      </group>)}
      <OrbitControls enableZoom={false} enablePan={false} autoRotate autoRotateSpeed={0.35} minPolarAngle={Math.PI / 2.7} maxPolarAngle={Math.PI / 1.7} />
    </Canvas>
  </div>;
}
