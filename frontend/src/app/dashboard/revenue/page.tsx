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

type PayerMixItem = {
  payer_name: string;
  payer_type: string;
  encounter_count: number;
  billed_amount: number;
  paid_amount: number;
  share_pct: number;
};

type DenialTrend = {
  period: string;
  submitted_count: number;
  denied_count: number;
  denial_rate_pct: number;
};

const fetcher = (url: string) => apiFetch(url);

export default function RevenueDashboard() {
  const [filters, setFilters] = useState<FilterValues>({});
  const q = buildQuery(filters);

  const { data: mix } = useSWR<PayerMixItem[]>(`/analytics/payer-mix${q}`, fetcher);
  const { data: trends } = useSWR<DenialTrend[]>(`/analytics/denial-trends${q}`, fetcher);

  return (
    <Shell>
      <h1 className="text-2xl font-semibold mb-4">Revenue Cycle</h1>
      <Filters value={filters} onChange={setFilters} />

      <div className="bg-white rounded-lg shadow p-4 mb-4">
        <h2 className="font-semibold mb-2">Billed vs Paid by Payer</h2>
        <div className="h-80">
          <ResponsiveContainer>
            <BarChart data={mix ?? []}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="payer_name" />
              <YAxis />
              <Tooltip formatter={(v: number) => `$${Number(v).toLocaleString()}`} />
              <Legend />
              <Bar dataKey="billed_amount" fill="#2563eb" name="Billed" />
              <Bar dataKey="paid_amount" fill="#16a34a" name="Paid" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow p-4 mb-4">
        <h2 className="font-semibold mb-2">Denial Rate Trend</h2>
        <div className="h-80">
          <ResponsiveContainer>
            <LineChart data={trends ?? []}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="period" />
              <YAxis yAxisId="left" />
              <YAxis yAxisId="right" orientation="right" />
              <Tooltip />
              <Legend />
              <Line
                yAxisId="left"
                type="monotone"
                dataKey="denial_rate_pct"
                stroke="#dc2626"
                name="Denial %"
              />
              <Line
                yAxisId="right"
                type="monotone"
                dataKey="submitted_count"
                stroke="#2563eb"
                name="Submitted"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="bg-white rounded-lg shadow p-4">
        <h2 className="font-semibold mb-2">Collection Detail</h2>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="text-left text-slate-500 border-b">
              <tr>
                <th className="py-2">Payer</th>
                <th>Type</th>
                <th className="text-right">Encounters</th>
                <th className="text-right">Billed</th>
                <th className="text-right">Paid</th>
                <th className="text-right">Collection %</th>
                <th className="text-right">Share %</th>
              </tr>
            </thead>
            <tbody>
              {(mix ?? []).map((m) => (
                <tr key={m.payer_name} className="border-b">
                  <td className="py-2">{m.payer_name}</td>
                  <td>{m.payer_type}</td>
                  <td className="text-right">{m.encounter_count}</td>
                  <td className="text-right">${m.billed_amount.toLocaleString()}</td>
                  <td className="text-right">${m.paid_amount.toLocaleString()}</td>
                  <td className="text-right">
                    {m.billed_amount > 0
                      ? ((m.paid_amount / m.billed_amount) * 100).toFixed(1)
                      : "0.0"}
                  </td>
                  <td className="text-right">{m.share_pct.toFixed(1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </Shell>
  );
}
