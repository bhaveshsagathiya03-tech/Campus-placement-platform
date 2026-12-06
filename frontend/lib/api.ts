import { supabase } from "./supabase";

export type Membership = {
  org_unit: { id: string; name: string; type: string; code: string };
  roles: string[];
};

export type Tenant = { id: string; name: string; roles: string[] };

export type Me = {
  user: { id: string; email: string; full_name: string };
  tenants: Tenant[];
  tenant_selection_required: boolean;
  active_tenant: null | { id: string; name: string; memberships: Membership[] };
};

export class ApiError extends Error {
  status: number;

  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

// The browser only *selects* a tenant; the server checks it against the user's memberships.
export async function fetchMe(tenantId?: string): Promise<Me> {
  const { data } = await supabase.auth.getSession();
  const token = data.session?.access_token;
  if (!token) {
    throw new ApiError(401, "Not signed in");
  }
  const headers: Record<string, string> = { Authorization: `Bearer ${token}` };
  if (tenantId) {
    headers["X-Tenant-ID"] = tenantId;
  }
  const res = await fetch("/api/v1/me/", { headers });
  if (!res.ok) {
    const body = await res.json().catch(() => ({}));
    throw new ApiError(res.status, body.detail ?? "Request failed");
  }
  return res.json();
}
