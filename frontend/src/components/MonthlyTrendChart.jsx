import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

export default function MonthlyTrendChart({ data, loading }) {
  const chartData = (data || []).map((d) => ({
    ...d,
    label: `${d.year}-${String(d.month).padStart(2, "0")}`,
  }));

  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5 lg:col-span-2">
      <h3 className="text-sm font-semibold text-slate-700 mb-4">Monthly Revenue Trend</h3>
      {loading ? (
        <div className="h-72 animate-pulse bg-slate-100 rounded-lg" />
      ) : (
        <ResponsiveContainer width="100%" height={288}>
          <LineChart data={chartData} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
            <XAxis dataKey="label" tick={{ fontSize: 12 }} />
            <YAxis tick={{ fontSize: 12 }} />
            <Tooltip formatter={(v) => `$${Number(v).toLocaleString()}`} />
            <Line type="monotone" dataKey="revenue" stroke="#6366f1" strokeWidth={2.5} dot={{ r: 3 }} />
          </LineChart>
        </ResponsiveContainer>
      )}
    </div>
  );
}
