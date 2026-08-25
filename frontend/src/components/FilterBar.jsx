export default function FilterBar({ filters, onChange, regions, categories }) {
  const handleField = (field) => (e) => {
    onChange({ ...filters, [field]: e.target.value });
  };

  return (
    <div className="flex flex-wrap items-end gap-4 bg-white rounded-xl shadow-sm border border-slate-200 p-4">
      <div className="flex flex-col">
        <label className="text-xs font-medium text-slate-500 mb-1">Start date</label>
        <input
          type="date"
          value={filters.start_date || ""}
          onChange={handleField("start_date")}
          className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
      </div>

      <div className="flex flex-col">
        <label className="text-xs font-medium text-slate-500 mb-1">End date</label>
        <input
          type="date"
          value={filters.end_date || ""}
          onChange={handleField("end_date")}
          className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
        />
      </div>

      <div className="flex flex-col">
        <label className="text-xs font-medium text-slate-500 mb-1">Region</label>
        <select
          value={filters.region || ""}
          onChange={handleField("region")}
          className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400 min-w-[10rem]"
        >
          <option value="">All regions</option>
          {regions.map((r) => (
            <option key={r} value={r}>
              {r}
            </option>
          ))}
        </select>
      </div>

      <div className="flex flex-col">
        <label className="text-xs font-medium text-slate-500 mb-1">Category</label>
        <select
          value={filters.category || ""}
          onChange={handleField("category")}
          className="border border-slate-300 rounded-lg px-3 py-1.5 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400 min-w-[10rem]"
        >
          <option value="">All categories</option>
          {categories.map((c) => (
            <option key={c} value={c}>
              {c}
            </option>
          ))}
        </select>
      </div>

      <button
        onClick={() => onChange({ start_date: "", end_date: "", region: "", category: "" })}
        className="text-sm text-indigo-600 hover:text-indigo-800 font-medium px-3 py-1.5"
      >
        Reset filters
      </button>
    </div>
  );
}
