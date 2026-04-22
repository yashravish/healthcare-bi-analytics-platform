import Link from "next/link";

export default function Home() {
  return (
    <main className="min-h-screen flex items-center justify-center p-8">
      <div className="max-w-2xl text-center space-y-6">
        <h1 className="text-4xl font-bold tracking-tight">Healthcare BI & Analytics Platform</h1>
        <p className="text-slate-600">
          Synthetic-data analytics application with dashboards, reporting, data extracts, and a
          30-day readmission risk model. Built to showcase Application Analyst / BI /
          Clinical Informatics engineering skills.
        </p>
        <div className="flex justify-center gap-3">
          <Link
            href="/login"
            className="px-4 py-2 rounded-md bg-brand-600 text-white hover:bg-brand-700"
          >
            Sign in
          </Link>
          <Link
            href="/dashboard/executive"
            className="px-4 py-2 rounded-md border border-slate-300 hover:bg-white"
          >
            Go to dashboards
          </Link>
        </div>
        <p className="text-xs text-slate-500">
          Demo users (password <code>ChangeMe123!</code>): admin@hbi.local, analyst@hbi.local,
          clinician@hbi.local, finance@hbi.local, viewer@hbi.local
        </p>
      </div>
    </main>
  );
}
