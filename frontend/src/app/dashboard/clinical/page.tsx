"use client";

import useSWR from "swr";
import { useState } from "react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Shell } from "@/components/Shell";
import { Filters, type FilterValues } from "@/components/Filters";
import { apiFetch, buildQuery } from "@/lib/api";

type DxTrend = { category: string; period: string; count: number };
type ProviderOutcome = {
  provider_id: number;
  provider_name: string;
  specialty: string;
  encounter_count: number;
  readmission_rate_pct: number;
  complication_rate_pct: number;
  avg_los_days: number;
};

type Prediction = {
  risk_score: number;
  risk_tier: string;
  contributing_features: string[];
  model_version: string;
  disclaimer: string;
};

const fetcher = (url: string) => apiFetch(url);

export default function ClinicalDashboard() {
  const [filters, setFilters] = useState<FilterValues>({});
  const q = buildQuery(filters);

  const { data: dx } = useSWR<DxTrend[]>(`/analytics/diagnosis-trends${q}`, fetcher);
  const { data: outcomes } = useSWR<ProviderOutcome[]>(`/analytics/provider-outcomes${q}`, fetcher);

  const pivot = buildPivot(dx ?? []);
  const categories = Array.from(new Set((dx ?? []).map((d) => d.category)));

  return (
    <Shell>
      <h1 className="text-2xl font-semibold mb-4">Clinical Outcomes</h1>
      <Filters value={filters} onChange={setFilters} />

      <div className="bg-white rounded-lg shadow p-4 mb-4">
        <h2 className="font-semibold mb-2">Diagnosis Category Trends</h2>
        <div className="h-80">
          <ResponsiveContainer>
            <LineChart data={pivot}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="period" />
              <YAxis />
              <Tooltip />
              <Legend />
              {categories.map((c, i) => (
                <Line
                  key={c}
                  type="monotone"
                  dataKey={c}
                  stroke={`hsl(${(i * 47) % 360}, 70%, 45%)`}
                  dot={false}
                />
              ))}
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow p-4 mb-4">
        <h2 className="font-semibold mb-2">Provider Outcomes</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="text-left text-slate-500 border-b">
              <tr>
                <th className="py-2">Provider</th>
                <th>Specialty</th>
                <th className="text-right">Encounters</th>
                <th className="text-right">Readmit %</th>
                <th className="text-right">Complication %</th>
                <th className="text-right">Avg LOS</th>
              </tr>
            </thead>
            <tbody>
              {(outcomes ?? []).slice(0, 20).map((o) => (
                <tr key={o.provider_id} className="border-b">
                  <td className="py-2">{o.provider_name}</td>
                  <td>{o.specialty}</td>
                  <td className="text-right">{o.encounter_count}</td>
                  <td className="text-right">{o.readmission_rate_pct.toFixed(1)}</td>
                  <td className="text-right">{o.complication_rate_pct.toFixed(1)}</td>
                  <td className="text-right">{o.avg_los_days.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      <RiskWidget />
    </Shell>
  );
}

function buildPivot(rows: DxTrend[]): Record<string, string | number>[] {
  const map = new Map<string, Record<string, string | number>>();
  for (const r of rows) {
    const key = r.period;
    if (!map.has(key)) map.set(key, { period: key });
    map.get(key)![r.category] = r.count;
  }
  return Array.from(map.values()).sort((a, b) => String(a.period).localeCompare(String(b.period)));
}

function RiskWidget() {
  const [form, setForm] = useState({
    age: 65,
    sex: "M",
    diagnosis_category: "Cardiovascular",
    prior_visits_12mo: 2,
    comorbidity_count: 3,
    payer_type: "Medicare",
    length_of_stay_days: 5,
  });
  const [result, setResult] = useState<Prediction | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    try {
      const res = await apiFetch<Prediction>("/predict/readmission", {
        method: "POST",
        body: JSON.stringify(form),
      });
      setResult(res);
    } catch (err) {
      setError((err as Error).message);
    }
  }

  return (
    <div className="bg-white rounded-lg shadow p-4">
      <h2 className="font-semibold mb-2">30-Day Readmission Risk Estimator</h2>
      <form className="grid grid-cols-2 md:grid-cols-4 gap-3" onSubmit={submit}>
        <NumberField label="Age" value={form.age} onChange={(v) => setForm({ ...form, age: v })} />
        <SelectField
          label="Sex"
          value={form.sex}
          options={["M", "F"]}
          onChange={(v) => setForm({ ...form, sex: v })}
        />
        <SelectField
          label="Diagnosis Category"
          value={form.diagnosis_category}
          options={[
            "Cardiovascular",
            "Respiratory",
            "Endocrine",
            "Infectious",
            "Musculoskeletal",
            "Neurological",
            "Oncology",
            "Renal",
            "Gastrointestinal",
            "Other",
          ]}
          onChange={(v) => setForm({ ...form, diagnosis_category: v })}
        />
        <SelectField
          label="Payer"
          value={form.payer_type}
          options={["Medicare", "Medicaid", "Commercial", "Self-Pay"]}
          onChange={(v) => setForm({ ...form, payer_type: v })}
        />
        <NumberField
          label="Prior visits (12mo)"
          value={form.prior_visits_12mo}
          onChange={(v) => setForm({ ...form, prior_visits_12mo: v })}
        />
        <NumberField
          label="Comorbidities"
          value={form.comorbidity_count}
          onChange={(v) => setForm({ ...form, comorbidity_count: v })}
        />
        <NumberField
          label="LOS (days)"
          value={form.length_of_stay_days}
          onChange={(v) => setForm({ ...form, length_of_stay_days: v })}
        />
        <div className="flex items-end">
          <button className="bg-brand-600 text-white px-3 py-1.5 rounded-md text-sm hover:bg-brand-700 w-full">
            Score
          </button>
        </div>
      </form>
      {error && <p className="text-red-600 text-sm mt-2">{error}</p>}
      {result && (
        <div className="mt-4 border-t pt-3 text-sm">
          <div className="flex gap-4 items-baseline">
            <span className="text-slate-500">Risk score:</span>
            <span className="text-xl font-semibold">{(result.risk_score * 100).toFixed(1)}%</span>
            <span
              className={`px-2 py-0.5 rounded-full text-xs ${
                result.risk_tier === "HIGH"
                  ? "bg-red-100 text-red-700"
                  : result.risk_tier === "MEDIUM"
                  ? "bg-amber-100 text-amber-700"
                  : "bg-emerald-100 text-emerald-700"
              }`}
            >
              {result.risk_tier}
            </span>
            <span className="text-slate-500">Model v{result.model_version}</span>
          </div>
          <p className="text-xs text-slate-500 mt-2">{result.disclaimer}</p>
        </div>
      )}
    </div>
  );
}

function NumberField({
  label,
  value,
  onChange,
}: {
  label: string;
  value: number;
  onChange: (v: number) => void;
}) {
  return (
    <label className="text-sm">
      <span className="block text-xs text-slate-500">{label}</span>
      <input
        type="number"
        className="border rounded-md px-2 py-1 w-full"
        value={value}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    </label>
  );
}

function SelectField({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: string;
  options: string[];
  onChange: (v: string) => void;
}) {
  return (
    <label className="text-sm">
      <span className="block text-xs text-slate-500">{label}</span>
      <select
        className="border rounded-md px-2 py-1 w-full"
        value={value}
        onChange={(e) => onChange(e.target.value)}
      >
        {options.map((o) => (
          <option key={o} value={o}>
            {o}
          </option>
        ))}
      </select>
    </label>
  );
}
