"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { session, type SessionUser } from "@/lib/api";

const NAV = [
  { href: "/dashboard/executive", label: "Executive" },
  { href: "/dashboard/clinical", label: "Clinical Outcomes" },
  { href: "/dashboard/revenue", label: "Revenue Cycle" },
  { href: "/dashboard/reports", label: "Report Center" },
];

export function Shell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const [user, setUser] = useState<SessionUser | null>(null);

  useEffect(() => {
    const u = session.user;
    if (!u) {
      router.replace("/login");
      return;
    }
    setUser(u);
  }, [router]);

  return (
    <div className="min-h-screen flex">
      <aside className="w-60 bg-slate-900 text-slate-100 p-4 flex flex-col">
        <div className="text-lg font-semibold mb-6">HBI Analytics</div>
        <nav className="flex-1 space-y-1">
          {NAV.map((n) => (
            <Link
              key={n.href}
              href={n.href}
              className={`block px-3 py-2 rounded-md text-sm ${
                pathname?.startsWith(n.href) ? "bg-slate-800" : "hover:bg-slate-800"
              }`}
            >
              {n.label}
            </Link>
          ))}
        </nav>
        {user && (
          <div className="text-xs text-slate-400 border-t border-slate-800 pt-4 mt-4">
            <div>{user.full_name}</div>
            <div className="uppercase">{user.role}</div>
            <button
              onClick={() => {
                session.clear();
                router.replace("/login");
              }}
              className="mt-2 text-brand-500 hover:underline"
            >
              Sign out
            </button>
          </div>
        )}
      </aside>
      <main className="flex-1 p-6 overflow-x-auto">{children}</main>
    </div>
  );
}
