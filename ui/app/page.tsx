"use client";

import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

type RoutingTable = {
  stable_version: string;
  canary_version: string;
  canary_pct: number;
  version: number;
};

type PredictResponse = {
  customer_ref: string;
  served_by_version: string;
  churn_probability: number;
};

type HistoryRow = {
  ts: string;
  version: number;
  stable_version: string;
  canary_version: string;
  canary_pct: number;
};

const DEMO_FEATURES = {
  customer_ref: "cust-demo-001",
  tenure_months: 18,
  monthly_spend: 79.5,
  support_tickets: 2,
  nps: 6,
  has_addons: 1,
  plan_tier: "pro",
  auto_renew: 1,
  login_30d: 9,
  feature_rollouts_used: 2,
  billing_failures_90d: 0,
  segment: "smb",
};

export default function Home() {
  const [table, setTable] = useState<RoutingTable | null>(null);
  const [pct, setPct] = useState(0);
  const [pred, setPred] = useState<PredictResponse | null>(null);
  const [hist, setHist] = useState<HistoryRow[]>([]);
  const [loading, setLoading] = useState(false);

  async function refresh() {
    const [t, h] = await Promise.all([
      fetch(`${API}/routing_table`).then((r) => r.json()),
      fetch(`${API}/routing_history`).then((r) => r.json()),
    ]);
    setTable(t);
    setHist(h);
    setPct(t.canary_pct);
  }

  useEffect(() => {
    refresh().catch(() => null);
  }, []);

  async function applyCanary() {
    setLoading(true);
    try {
      await fetch(`${API}/rollout/canary`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ new_version: "canary", pct }),
      });
      await refresh();
    } finally {
      setLoading(false);
    }
  }

  async function rollback() {
    setLoading(true);
    try {
      await fetch(`${API}/rollout/rollback`, { method: "POST" });
      await refresh();
    } finally {
      setLoading(false);
    }
  }

  async function predict() {
    const r = await fetch(`${API}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...DEMO_FEATURES, customer_ref: `cust-${Math.random().toString(36).slice(2, 10)}` }),
    });
    if (r.ok) setPred(await r.json());
  }

  return (
    <main className="min-h-screen p-8 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold">MLOps Template Reference</h1>
      <p className="opacity-70 mb-6">
        MLflow tracking, BentoML serving, canary deploy + rollback - the boring 80% of MLOps, wired up.
      </p>

      {table && (
        <section className="mb-6 rounded-2xl border p-4">
          <div className="text-xs uppercase opacity-60">Current routing table v{table.version}</div>
          <div className="mt-2 text-sm grid grid-cols-3 gap-3">
            <div><b>stable:</b> {table.stable_version}</div>
            <div><b>canary:</b> {table.canary_version}</div>
            <div><b>canary %:</b> {table.canary_pct}</div>
          </div>
        </section>
      )}

      <section className="mb-6 rounded-2xl border p-4">
        <div className="text-xs uppercase opacity-60 mb-2">Canary slider</div>
        <input
          type="range"
          min={0}
          max={100}
          value={pct}
          onChange={(e) => setPct(parseInt(e.target.value, 10))}
          className="w-full"
        />
        <div className="mt-1 text-sm">canary_pct = {pct}</div>
        <div className="mt-3 flex gap-2">
          <button
            onClick={applyCanary}
            disabled={loading}
            className="rounded-xl px-4 py-2 bg-black text-white disabled:opacity-50"
          >
            Apply
          </button>
          <button
            onClick={rollback}
            disabled={loading}
            className="rounded-xl px-4 py-2 bg-red-600 text-white disabled:opacity-50"
          >
            Rollback
          </button>
        </div>
      </section>

      <section className="mb-6 rounded-2xl border p-4">
        <div className="text-xs uppercase opacity-60 mb-2">Demo prediction</div>
        <button onClick={predict} className="rounded-xl px-4 py-2 bg-black text-white">
          Score random demo customer
        </button>
        {pred && (
          <div className="mt-3 text-sm">
            <div>ref: <span className="font-mono">{pred.customer_ref}</span></div>
            <div>routed to: <b>{pred.served_by_version}</b></div>
            <div>churn p: {(pred.churn_probability * 100).toFixed(1)}%</div>
          </div>
        )}
      </section>

      <section className="rounded-2xl border p-4">
        <div className="text-xs uppercase opacity-60 mb-2">Rollout history</div>
        <ul className="divide-y text-sm">
          {hist.length === 0 && <li className="opacity-60 py-2">no history yet.</li>}
          {hist.slice(-10).reverse().map((h, i) => (
            <li key={i} className="py-2 flex justify-between">
              <span>v{h.version} - {h.canary_version} @ {h.canary_pct}%</span>
              <span className="opacity-60">{h.ts}</span>
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
