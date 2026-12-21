export const clean = (value, max = 12000) => String(value ?? "").replace(/\0/g, "").trim().slice(0, max);

export const json = (value, fallback) => {
  try { return typeof value === "string" ? JSON.parse(value || JSON.stringify(fallback)) : (value ?? fallback); }
  catch { return fallback; }
};

export async function sha256(value) {
  const bytes = new TextEncoder().encode(value);
  const digest = await crypto.subtle.digest("SHA-256", bytes);
  return [...new Uint8Array(digest)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
