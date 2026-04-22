export function KpiCard({
  label,
  value,
  suffix,
}: {
  label: string;
  value: string | number;
  suffix?: string;
}) {
  return (
    <div className="bg-white rounded-lg shadow p-4">
      <div className="text-xs uppercase tracking-wide text-slate-500">{label}</div>
      <div className="mt-1 text-2xl font-semibold">
        {value}
        {suffix ? <span className="text-base text-slate-500 ml-1">{suffix}</span> : null}
      </div>
    </div>
  );
}
