import { createClient } from "@supabase/supabase-js";

const url = process.env.NEXT_PUBLIC_SUPABASE_URL ?? "";
const key = process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY ?? "";

export const supabaseConfigured = Boolean(url && key);

// Placeholders keep the app from crashing when settings are missing; the pages show a message.
export const supabase = createClient(url || "http://localhost", key || "missing-key");
