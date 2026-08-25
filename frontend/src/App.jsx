import { useEffect, useState, useCallback } from "react";
import FilterBar from "./components/FilterBar.jsx";
import SummaryCards from "./components/SummaryCards.jsx";
import RevenueByRegionChart from "./components/RevenueByRegionChart.jsx";
import TopProductsChart from "./components/TopProductsChart.jsx";
import MonthlyTrendChart from "./components/MonthlyTrendChart.jsx";
import { getSummary, getRevenueByRegion, getTopProducts, getMonthlyTrend } from "./api/client.js";

const KNOWN_REGIONS = ["United Kingdom", "Germany", "France", "EIRE", "Spain", "Netherlands"];
const KNOWN_CATEGORIES = ["General", "Homeware", "Gifts", "Stationery"];

export default function App() {
  const [filters, setFilters] = useState({ start_date: "", end_date: "", region: "", category: "" });
  const [summary, setSummary] = useState(null);
  const [regionData, setRegionData] = useState([]);
  const [productData, setProductData] = useState([]);
  const [trendData, setTrendData] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadData = useCallback(async (currentFilters) => {
    setLoading(true);
    setError(null);
    try {
      const [summaryRes, regionRes, productRes, trendRes] = await Promise.all([
        getSummary(currentFilters),
        getRevenueByRegion(currentFilters),
        getTopProducts(currentFilters, 8),
        getMonthlyTrend(currentFilters),
      ]);
      setSummary(summaryRes);
      setRegionData(regionRes);
      setProductData(productRes);
      setTrendData(trendRes);
    } catch (err) {
      console.error(err);
      setError("Could not reach the KPI API. Is the backend running?");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadData(filters);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [filters]);

  return (
    <div className="min-h-screen bg-slate-50">
      <header className="bg-white border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-6 py-5">
          <h1 className="text-xl font-bold text-slate-900">Analytics-Ready KPI Dashboard</h1>
          <p className="text-sm text-slate-500 mt-1">
            Live metrics from the star-schema sales warehouse
          </p>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-8 space-y-6">
        {error && (
          <div className="bg-rose-50 border border-rose-200 text-rose-700 text-sm rounded-lg px-4 py-3">
            {error}
          </div>
        )}

        <FilterBar
          filters={filters}
          onChange={setFilters}
          regions={KNOWN_REGIONS}
          categories={KNOWN_CATEGORIES}
        />

        <SummaryCards summary={summary} loading={loading} />

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <RevenueByRegionChart data={regionData} loading={loading} />
          <TopProductsChart data={productData} loading={loading} />
          <MonthlyTrendChart data={trendData} loading={loading} />
        </div>
      </main>
    </div>
  );
}
