"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { ApiError, fetchMe } from "../lib/api";
import type { Me } from "../lib/api";
import { supabase } from "../lib/supabase";

const TENANT_KEY = "selectedTenantId";

// What each role will be able to open. Labels only for now; pages arrive in later phases.
const AREAS: Record<string, string[]> = {
  student: ["My profile", "Experience", "Skills", "Placement drives"],
  faculty_verifier: ["Verification queue", "Students"],
  tpo: ["Placement drives", "Companies", "Reports"],
  recruiter: ["My drives", "Applicants"],
  institution_admin: ["Users and invitations", "Organisation units", "Reports"],
};

const card = {
  background: "#fff",
  border: "1px solid #d9dee3",
  borderRadius: 8,
  padding: 20,
  marginBottom: 16,
} as const;

export default function Home() {
  const router = useRouter();
  const [me, setMe] = useState<Me | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  const load = useCallback(
    async (tenantId?: string) => {
      try {
        const result = await fetchMe(tenantId);
        setMe(result);
        setError(null);
      } catch (err) {
        if (err instanceof ApiError && err.status === 401) {
          router.replace("/login");
          return;
        }
        if (err instanceof ApiError && err.status === 403 && tenantId) {
          sessionStorage.removeItem(TENANT_KEY);
          await load();
          return;
        }
        setError(err instanceof Error ? err.message : "Something went wrong");
      } finally {
        setLoading(false);
      }
    },
    [router],
  );

  useEffect(() => {
    load(sessionStorage.getItem(TENANT_KEY) ?? undefined);
  }, [load]);

  function selectTenant(id: string) {
    sessionStorage.setItem(TENANT_KEY, id);
    setLoading(true);
    load(id);
  }

  async function signOut() {
    await supabase.auth.signOut();
    sessionStorage.removeItem(TENANT_KEY);
    router.replace("/login");
  }

  if (loading) {
    return <main style={{ maxWidth: 640, margin: "80px auto", padding: "0 24px" }}>Loading...</main>;
  }

  if (error || !me) {
    return (
      <main style={{ maxWidth: 640, margin: "80px auto", padding: "0 24px" }}>
        <p style={{ color: "#b42318" }}>{error ?? "Could not load your account."}</p>
        <button onClick={signOut}>Sign out</button>
      </main>
    );
  }

  const active = me.active_tenant;
  const roles = new Set<string>();
  active?.memberships.forEach((m) => m.roles.forEach((r) => roles.add(r)));
  const areas = new Set<string>();
  roles.forEach((r) => (AREAS[r] ?? []).forEach((a) => areas.add(a)));

  return (
    <main style={{ maxWidth: 640, margin: "60px auto", padding: "0 24px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <div>
          <h1 style={{ marginBottom: 4 }}>Campus Placement Platform</h1>
          <p style={{ color: "#52606d", marginTop: 0 }}>{me.user.email}</p>
        </div>
        <button onClick={signOut}>Sign out</button>
      </div>

      {me.tenants.length === 0 && (
        <div style={card}>
          <strong>No institution yet</strong>
          <p style={{ marginBottom: 0 }}>Your account is not part of any institution. Ask your administrator.</p>
        </div>
      )}

      {me.tenant_selection_required && (
        <div style={card}>
          <strong>Choose an institution</strong>
          <div style={{ marginTop: 12 }}>
            {me.tenants.map((t) => (
              <button key={t.id} onClick={() => selectTenant(t.id)} style={{ marginRight: 8 }}>
                {t.name}
              </button>
            ))}
          </div>
        </div>
      )}

      {active && (
        <>
          <div style={card}>
            <strong>{active.name}</strong>
            {active.memberships.map((m) => (
              <p key={m.org_unit.id} style={{ marginBottom: 0 }}>
                {m.org_unit.name} ({m.org_unit.type}) - {m.roles.join(", ") || "no role"}
              </p>
            ))}
            {me.tenants.length > 1 && (
              <p style={{ marginBottom: 0, marginTop: 12 }}>
                {me.tenants
                  .filter((t) => t.id !== active.id)
                  .map((t) => (
                    <button key={t.id} onClick={() => selectTenant(t.id)} style={{ marginRight: 8 }}>
                      Switch to {t.name}
                    </button>
                  ))}
              </p>
            )}
          </div>

          <div style={card}>
            <strong>Your areas</strong>
            <ul style={{ marginBottom: 0 }}>
              {[...areas].map((a) => (
                <li key={a} style={{ color: "#7b8794" }}>
                  {a} (coming soon)
                </li>
              ))}
            </ul>
          </div>
        </>
      )}
    </main>
  );
}
