import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

const client = axios.create({
  baseURL: API_BASE_URL,
});

/** Strips undefined/empty values so axios doesn't send empty query params. */
function cleanParams(params) {
  const out = {};
  Object.entries(params || {}).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      out[key] = value;
    }
  });
  return out;
}

export async function getSummary(filters) {
  const { data } = await client.get("/api/kpis/summary", { params: cleanParams(filters) });
  return data;
}

export async function getRevenueByRegion(filters) {
  const { data } = await client.get("/api/kpis/revenue-by-region", { params: cleanParams(filters) });
  return data;
}

export async function getTopProducts(filters, limit = 10) {
  const { data } = await client.get("/api/kpis/top-products", {
    params: cleanParams({ ...filters, limit }),
  });
  return data;
}

export async function getMonthlyTrend(filters) {
  const { data } = await client.get("/api/kpis/monthly-trend", {
    params: cleanParams({ region: filters?.region, category: filters?.category }),
  });
  return data;
}
