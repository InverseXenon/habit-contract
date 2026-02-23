/** API Client — all backend calls in one place */
const BASE = "http://localhost:5000/api";

async function request(method, path, body) {
  const res = await fetch(`${BASE}${path}`, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || data.error || "Request failed");
  return data;
}

export const api = {
  // Contracts
  listContracts: () => request("GET", "/contracts"),
  getContract: (id) => request("GET", `/contracts/${id}`),
  createContract: (body) => request("POST", "/contracts", body),
  updateContract: (id, body) => request("PATCH", `/contracts/${id}`, body),
  activateContract: (id) => request("PATCH", `/contracts/${id}/activate`),
  getStripeSession: (id) => request("POST", `/contracts/${id}/stripe-session`),
  verifyPayment: (id, sessionId) => request("GET", `/contracts/${id}/verify-payment?session_id=${sessionId}`),
  cancelContract: (id) => request("PATCH", `/contracts/${id}/cancel`),
  deleteContract: (id) => request("DELETE", `/contracts/${id}`),

  // Logs
  getLogs: (id) => request("GET", `/contracts/${id}/logs`),
  addLog: (id, date, proofText, proofImageUrl) => request("POST", `/contracts/${id}/logs`, {
    completed_date: date,
    proof_text: proofText,
    proof_image_url: proofImageUrl
  }),

  // Admin
  getAdminStats: () => request("GET", "/admin/stats"),
  getPendingLogs: () => request("GET", "/admin/pending-logs"),
  verifyLog: (logId, status, comment) => request("POST", `/admin/logs/${logId}/verify`, { status, comment }),

  // AI
  recommend: (goal) => request("POST", "/ai/recommend", { goal }),
  riskAnalysis: (data) => request("POST", "/ai/risk", data),
};
