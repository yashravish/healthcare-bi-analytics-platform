"use client";

import useSWR from "swr";
import { useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Shell } from "@/components/Shell";
import { KpiCard } from "@/components/KpiCard";
import { Filters, type FilterValues } from "@/components/Filters";
import { apiFetch, buildQuery } from "@/lib/api";

type KPIs = {
  total_visits: number;
  unique_patients: number;
  avg_length_of_stay_days: number;
  readmission_rate_pct: number;
  total_billed_revenue: number;
  total_paid_revenue: number;
  denied_claims_pct: number;
  collection_rate_pct: number;
};

type TrendResponse = { points: { period: string; value: number }[] };

type PayerMixItem = { payer_name: string; share_pct: number; billed_amount: number };

const COLORS = ["#2563eb", "#16a34a", "#f59e0b", "#db2777", "#7c3aed", "#0891b2", "#dc2626"];

const fetcher = (url: string) => apiFetch(url);

export default function ExecutiveDashboard() {
  const [filters, setFilters] = useState<FilterValues>({});
  const q = buildQuery(filters);

  const { data: kpis } = useSWR<KPIs>(`/analytics/kpis${q}`, fetcher);
  const { data: trend } = useSWR<TrendResponse>(`/analytics/trends/visits${q}`, fetcher);
  const { data: payerMix } = useSWR<PayerMixItem[]>(`/analytics/payer-mix${q}`, fetcher);

  return (
    <Shell>
      <h1 className="text-2xl font-semibold mb-4">Executive Overview</h1>
      <Filters value={filters} onChange={setFilters} />

      <div className="grid grid-cols-2 md:grid-cols-4 gap-3 mb-6">
        <KpiCard label="Total Visits" value={kpis?.total_visits.toLocaleString() ?? "—"} />
        <KpiCard
          label="Readmission Rate"
          value={kpis?.readmission_rate_pct.toFixed(1) ?? "—"}
          suffix="%"
        />
        <KpiCard
          label="Total Billed"
          value={kpis ? `$${(kpis.total_billed_revenue / 1_000_000).toFixed(2)}M` : "—"}
        />
        <KpiCard
          label="Denied Claims"
          value={kpis?.denied_claims_pct.toFixed(1) ?? "—"}
          suffix="%"
        />
        <KpiCard label="Unique Patients" value={kpis?.unique_patients.toLocaleString() ?? "—"} />
        <KpiCard label="Avg LOS" value={kpis?.avg_length_of_stay_days.toFixed(2) ?? "—"} suffix="d" />
        <KpiCard
          label="Collection Rate"
          value={kpis?.collection_rate_pct.toFixed(1) ?? "—"}
          suffix="%"
        />
        <KpiCard
          label="Total Paid"
          value={kpis ? `$${(kpis.total_paid_revenue / 1_000_000).toFixed(2)}M` : "—"}
        />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="bg-white rounded-lg shadow p-4">
          <h2 className="font-semibold mb-2">Visit Volume Trend</h2>
          <div className="h-72">
            <ResponsiveContainer>
              <LineChart data={trend?.points ?? []}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="period" />
                <YAxis />
                <Tooltip />
                <Line type="monotone" dataKey="value" stroke="#2563eb" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-4">
          <h2 className="font-semibold mb-2">Payer Mix (by Billed)</h2>
          <div className="h-72">
            <ResponsiveContainer>
              <PieChart>
                <Pie
                  data={payerMix ?? []}
                  dataKey="billed_amount"
                  nameKey="payer_name"
                  outerRadius={100}
                  label={(e) => `${e.payer_name}`}
                >
                  {(payerMix ?? []).map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(v: number) => `$${Number(v).toLocaleString()}`} />
                <Legend />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>
    </Shell>
  );
}
