"use client";

import { useState } from "react";
import { Shell } from "@/components/Shell";
import { Filters, type FilterValues } from "@/components/Filters";
import { buildQuery, session } from "@/lib/api";

export default function ReportCenter() {
  const [filters, setFilters] = useState<FilterValues>({});
  const [busy, setBusy] = useState(false);

  async function downloadCsv() {
    setBusy(true);
    try {
      const q = buildQuery({ ...filters, limit: 5000 });
      const res = await fetch(`/api/v1/extracts/encounters.csv${q}`, {
        headers: { Authorization: `Bearer ${session.token ?? ""}` },
      });
      if (!res.ok) throw new Error(`Export failed (${res.status})`);
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "encounters.csv";
      document.body.appendChild(a);
      a.click();
      a.remove();
      URL.revokeObjectURL(url);
    } catch (err) {
      alert((err as Error).message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <Shell>
      <h1 className="text-2xl font-semibold mb-4">Data Extract / Report Center</h1>
      <p className="text-sm text-slate-600 mb-4">
        Apply filters, preview, and export row-level encounter data to CSV. Exports are audited.
      </p>
      <Filters value={filters} onChange={setFilters} />
      <div className="bg-white rounded-lg shadow p-4">
        <h2 className="font-semibold mb-2">Encounters Extract</h2>
        <button
          onClick={downloadCsv}
          disabled={busy}
          className="bg-brand-600 text-white px-4 py-2 rounded-md text-sm hover:bg-brand-700 disabled:opacity-50"
        >
          {busy ? "Preparing…" : "Download CSV"}
        </button>
        <p className="text-xs text-slate-500 mt-2">
          Viewer role exports receive provider names masked as REDACTED.
        </p>
      </div>
    </Shell>
  );
}
