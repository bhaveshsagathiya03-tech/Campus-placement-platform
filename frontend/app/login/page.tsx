"use client";

import type { FormEvent } from "react";
import { useState } from "react";
import { useRouter } from "next/navigation";

import { supabase, supabaseConfigured } from "../../lib/supabase";

const box = {
  background: "#fff",
  border: "1px solid #d9dee3",
  borderRadius: 8,
  padding: 24,
} as const;

const input = {
  display: "block",
  width: "100%",
  boxSizing: "border-box",
  padding: 10,
  marginTop: 6,
  marginBottom: 16,
  border: "1px solid #b8c0c8",
  borderRadius: 6,
  fontSize: 16,
} as const;

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    const { error: signInError } = await supabase.auth.signInWithPassword({ email, password });
    setBusy(false);
    if (signInError) {
      setError("Sign-in failed. Check your email and password.");
      return;
    }
    router.replace("/");
  }

  return (
    <main style={{ maxWidth: 400, margin: "80px auto", padding: "0 24px" }}>
      <h1 style={{ marginBottom: 4 }}>Campus Placement Platform</h1>
      <p style={{ color: "#52606d", marginTop: 0 }}>Sign in with the account your institution created for you.</p>
      {!supabaseConfigured && (
        <p style={{ color: "#b42318" }}>
          Sign-in is not configured. Set SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY in .env and restart.
        </p>
      )}
      <form onSubmit={onSubmit} style={box}>
        <label>
          Email
          <input style={input} type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        </label>
        <label>
          Password
          <input
            style={input}
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
          />
        </label>
        {error && <p style={{ color: "#b42318", marginTop: 0 }}>{error}</p>}
        <button
          type="submit"
          disabled={busy || !supabaseConfigured}
          style={{ padding: "10px 16px", fontSize: 16, borderRadius: 6, border: 0, background: "#1f4e79", color: "#fff" }}
        >
          {busy ? "Signing in..." : "Sign in"}
        </button>
      </form>
    </main>
  );
}
