const currency = (n) =>
  new Intl.NumberFormat("en-US", { style: "currency", currency: "USD", maximumFractionDigits: 0 }).format(n || 0);

const number = (n) => new Intl.NumberFormat("en-US").format(n || 0);

function Card({ label, value, accent }) {
  return (
    <div className="bg-white rounded-xl shadow-sm border border-slate-200 p-5 flex-1 min-w-[180px]">
      <p className="text-sm text-slate-500 font-medium">{label}</p>
      <p className={`mt-2 text-2xl font-semibold ${accent || "text-slate-900"}`}>{value}</p>
    </div>
  );
}

export default function SummaryCards({ summary, loading }) {
  if (loading || !summary) {
    return (
      <div className="flex flex-wrap gap-4">
        {[1, 2, 3].map((i) => (
          <div key={i} className="bg-white rounded-xl shadow-sm border border-slate-200 p-5 flex-1 min-w-[180px] animate-pulse h-24" />
        ))}
      </div>
    );
  }

  const growth = summary.growth_rate_pct;
  const growthDisplay = growth === null || growth === undefined ? "—" : `${growth > 0 ? "+" : ""}${growth.toFixed(1)}%`;
  const growthAccent = growth > 0 ? "text-emerald-600" : growth < 0 ? "text-rose-600" : "text-slate-900";

  return (
    <div className="flex flex-wrap gap-4">
      <Card label="Total Revenue" value={currency(summary.total_revenue)} />
      <Card label="Total Orders" value={number(summary.total_orders)} />
      <Card label="Units Sold" value={number(summary.total_quantity)} />
      <Card label="Growth %" value={growthDisplay} accent={growthAccent} />
    </div>
  );
}
