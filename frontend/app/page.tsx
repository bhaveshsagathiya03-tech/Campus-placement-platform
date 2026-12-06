"use client";

import { useEffect, useState } from "react";

type Health = { status: string; database: string };

export default function Home() {
  const [health, setHealth] = useState<Health | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/v1/health/")
      .then((res) => res.json())
      .then(setHealth)
      .catch(() => setError("Backend not reachable"));
  }, []);

  return (
    <main style={{ maxWidth: 640, margin: "80px auto", padding: "0 24px" }}>
      <h1 style={{ marginBottom: 4 }}>Campus Placement Platform</h1>
      <p style={{ color: "#52606d", marginTop: 0 }}>Phase 1 — foundation check</p>
      <div style={{ background: "#fff", border: "1px solid #d9dee3", borderRadius: 8, padding: 20 }}>
        <strong>Backend status</strong>
        <p style={{ marginBottom: 0 }}>
          {error
            ? error
            : health
              ? `API: ${health.status} · Database: ${health.database}`
              : "Checking..."}
        </p>
      </div>
    </main>
  );
}
