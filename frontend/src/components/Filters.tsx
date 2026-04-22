"use client";

import { useState } from "react";

export type FilterValues = {
  start_date?: string;
  end_date?: string;
  department?: string;
  payer?: string;
};

const DEPARTMENTS = [
  "",
  "Emergency",
  "Cardiology",
  "Oncology",
  "Orthopedics",
  "Internal Medicine",
  "Pediatrics",
  "Obstetrics",
  "Neurology",
];

const PAYERS = [
  "",
  "Medicare",
  "Medicaid",
  "Blue Cross Blue Shield",
  "UnitedHealthcare",
  "Aetna",
  "Cigna",
  "Self Pay",
];

export function Filters({
  value,
  onChange,
}: {
  value: FilterValues;
  onChange: (v: FilterValues) => void;
}) {
  const [local, setLocal] = useState<FilterValues>(value);

  function apply() {
    onChange(local);
  }

  return (
    <div className="flex flex-wrap gap-3 items-end bg-white rounded-lg shadow p-4 mb-4">
      <div>
        <label className="block text-xs text-slate-500">Start</label>
        <input
          type="date"
          className="border rounded-md px-2 py-1 text-sm"
          value={local.start_date || ""}
          onChange={(e) => setLocal({ ...local, start_date: e.target.value })}
        />
      </div>
      <div>
        <label className="block text-xs text-slate-500">End</label>
        <input
          type="date"
          className="border rounded-md px-2 py-1 text-sm"
          value={local.end_date || ""}
          onChange={(e) => setLocal({ ...local, end_date: e.target.value })}
        />
      </div>
      <div>
        <label className="block text-xs text-slate-500">Department</label>
        <select
          className="border rounded-md px-2 py-1 text-sm"
          value={local.department || ""}
          onChange={(e) => setLocal({ ...local, department: e.target.value })}
        >
          {DEPARTMENTS.map((d) => (
            <option key={d} value={d}>
              {d || "All"}
            </option>
          ))}
        </select>
      </div>
      <div>
        <label className="block text-xs text-slate-500">Payer</label>
        <select
          className="border rounded-md px-2 py-1 text-sm"
          value={local.payer || ""}
          onChange={(e) => setLocal({ ...local, payer: e.target.value })}
        >
          {PAYERS.map((p) => (
            <option key={p} value={p}>
              {p || "All"}
            </option>
          ))}
        </select>
      </div>
      <button
        onClick={apply}
        className="bg-brand-600 text-white px-3 py-1.5 rounded-md text-sm hover:bg-brand-700"
      >
        Apply
      </button>
    </div>
  );
}
