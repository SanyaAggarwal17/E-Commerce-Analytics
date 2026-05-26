import { useEffect, useMemo, useState } from "react";
import { BarChart3, DollarSign, Flame, TrendingUp } from "lucide-react";

const CATEGORY_LABELS = {
  electronics: "Electronics",
  books: "Books",
  apparel: "Apparel",
};

function formatCurrency(amount) {
  const v = Number(amount || 0);
  return new Intl.NumberFormat(undefined, {
    style: "currency",
    currency: "USD",
    maximumFractionDigits: 2,
  }).format(v);
}

function clamp(n, min, max) {
  const v = Number(n);
  if (Number.isNaN(v)) return min;
  return Math.max(min, Math.min(max, v));
}

function sumRevenue(categories) {
  return categories.reduce((acc, cat) => acc + (cat?.products || []).reduce((a, p) => a + (p?.total_revenue || 0), 0), 0);
}

export default function App() {
  const [raw, setRaw] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedCategory, setSelectedCategory] = useState("electronics");

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        setLoading(true);
        setError(null);

        const resp = await fetch("/data.json");
        if (!resp.ok) {
          throw new Error(`Failed to fetch data.json: ${resp.status}`);
        }

        const json = await resp.json();
        if (!cancelled) {
          setRaw(json);
          const available = (json || []).map((c) => c?.category).filter(Boolean);
          if (available.length) {
            setSelectedCategory((prev) => (available.includes(prev) ? prev : available[0]));
          }
        }
      } catch (e) {
        if (!cancelled) setError(e.message || String(e));
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    load();

    return () => {
      cancelled = true;
    };
  }, []);

  const categories = useMemo(() => (Array.isArray(raw) ? raw : []), [raw]);

  const totalRevenue = useMemo(() => sumRevenue(categories), [categories]);

  const selectedBlock = useMemo(() => {
    return categories.find((c) => c?.category === selectedCategory) || null;
  }, [categories, selectedCategory]);

  const topProducts = selectedBlock?.products ?? [];

  const categoryRevenue = useMemo(() => {
    return (selectedBlock?.products || []).reduce((acc, p) => acc + (p?.total_revenue || 0), 0);
  }, [selectedBlock]);

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-950 via-slate-950 to-slate-900 text-slate-100">
      <div className="mx-auto max-w-6xl px-4 py-10">
        <header className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <div className="flex items-center gap-3">
              <div className="inline-flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-500/15 text-emerald-300">
                <Flame className="h-6 w-6" />
              </div>
              <div>
                <h1 className="text-2xl font-bold tracking-tight">E-Commerce Hot Products Analytics Platform</h1>
                <p className="text-sm text-slate-300">Top 3 products per category ranked by total revenue.</p>
              </div>
            </div>
          </div>

          <div className="flex flex-col sm:flex-row gap-2 sm:items-center">
            <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-white/5 px-3 py-2">
              <TrendingUp className="h-4 w-4 text-sky-300" />
              <select
                className="bg-transparent text-sm outline-none"
                value={selectedCategory}
                onChange={(e) => setSelectedCategory(e.target.value)}
                disabled={loading || categories.length === 0}
              >
                {categories.map((c) => (
                  <option key={c.category} value={c.category}>
                    {CATEGORY_LABELS[c.category] || c.category}
                  </option>
                ))}
              </select>
            </div>

            <div className="rounded-xl border border-white/10 bg-white/5 px-3 py-2 text-xs text-slate-300">
              <span className="inline-flex items-center gap-2">
                <BarChart3 className="h-4 w-4 text-violet-300" />
                {loading ? "Loading…" : error ? "Data unavailable" : "Live mock snapshot"}
              </span>
            </div>
          </div>
        </header>

        <section className="mt-8 grid gap-4 sm:grid-cols-3">
          <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
            <div className="flex items-center gap-3">
              <div className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-500/15 text-emerald-300">
                <DollarSign className="h-5 w-5" />
              </div>
              <div>
                <p className="text-xs text-slate-300">Total System Revenue</p>
                <p className="text-xl font-semibold">{formatCurrency(totalRevenue)}</p>
              </div>
            </div>
          </div>

          <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
            <div className="flex items-center gap-3">
              <div className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-sky-500/15 text-sky-300">
                <TrendingUp className="h-5 w-5" />
              </div>
              <div>
                <p className="text-xs text-slate-300">Selected Category Revenue</p>
                <p className="text-xl font-semibold">{formatCurrency(categoryRevenue)}</p>
              </div>
            </div>
          </div>

          <div className="rounded-2xl border border-white/10 bg-white/5 p-5">
            <div className="flex items-center gap-3">
              <div className="inline-flex h-10 w-10 items-center justify-center rounded-xl bg-violet-500/15 text-violet-300">
                <Flame className="h-5 w-5" />
              </div>
              <div>
                <p className="text-xs text-slate-300">Hot Products</p>
                <p className="text-xl font-semibold">{topProducts.length}</p>
              </div>
            </div>
          </div>
        </section>

        <section className="mt-6 rounded-2xl border border-white/10 bg-white/5 p-6">
          <div className="flex items-start justify-between gap-4">
            <div>
              <h2 className="text-lg font-semibold">Top Products — {CATEGORY_LABELS[selectedCategory] || selectedCategory}</h2>
              <p className="text-sm text-slate-300">Progress bars represent each product’s revenue share within the selected category.</p>
            </div>
          </div>

          {loading ? (
            <div className="mt-6 rounded-xl border border-white/10 bg-white/5 p-5 text-sm text-slate-300">Loading dashboard data…</div>
          ) : error ? (
            <div className="mt-6 rounded-xl border border-red-500/30 bg-red-500/10 p-5 text-sm text-red-200">{error}</div>
          ) : (
            <div className="mt-5 grid gap-4">
              {topProducts.map((p, idx) => {
                const pct = clamp((p?.market_share ?? 0) * 100, 0, 100);
                return (
                  <div key={`${p.product_id}-${idx}`} className="rounded-xl border border-white/10 bg-slate-950/30 p-4">
                    <div className="flex items-start justify-between gap-4">
                      <div>
                        <div className="flex items-center gap-2">
                          <span className="inline-flex h-7 w-7 items-center justify-center rounded-lg bg-white/10 text-xs font-semibold">
                            {idx + 1}
                          </span>
                          <div className="font-semibold">{p.product_id}</div>
                        </div>
                        <div className="mt-1 text-xs text-slate-300">Revenue: {formatCurrency(p.total_revenue)}</div>
                      </div>
                      <div className="text-right">
                        <div className="text-sm font-semibold">{pct.toFixed(1)}%</div>
                        <div className="text-xs text-slate-300">market share</div>
                      </div>
                    </div>

                    <div className="mt-3">
                      <div className="h-2 w-full overflow-hidden rounded-full bg-white/10">
                        <div
                          className="h-2 rounded-full bg-gradient-to-r from-emerald-400 via-sky-400 to-violet-400"
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                    </div>
                  </div>
                );
              })}

              {!topProducts.length ? (
                <div className="rounded-xl border border-white/10 bg-white/5 p-5 text-sm text-slate-300">No products available.</div>
              ) : null}
            </div>
          )}
        </section>

        <footer className="mt-10 text-xs text-slate-400">Data source: generated top-3 products stored as public/data.json for instant presentation.</footer>
      </div>
    </div>
  );
}

