"use client";

import { useEffect, useState } from "react";
import { CartesianGrid, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { Activity, AlertCircle, FileText } from "lucide-react";
import DashboardLayout from "@/components/layout/DashboardLayout";
import { BiomarkerTrend, getReports, getTrends } from "@/lib/api/reports";

const statusColor: Record<string, string> = {
  NORMAL: "badge-green",
  HIGH: "badge-red",
  LOW: "badge-red",
  UNKNOWN: "badge-red",
};

export default function AnalyticsPage() {
  const [trends, setTrends] = useState<BiomarkerTrend[]>([]);
  const [reportCount, setReportCount] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    Promise.all([getTrends(), getReports()])
      .then(([t, r]) => {
        setTrends(t);
        setReportCount(r.length);
      })
      .catch(() => setError(true))
      .finally(() => setLoading(false));
  }, []);

  const flagged = trends.filter((t) => t.points[t.points.length - 1].status !== "NORMAL").length;
  const metrics = [
    { label: "Reports", value: reportCount, sub: "Analyzed so far", icon: FileText, tone: "text-[#2f7de8]", glow: "hover-glow" },
    { label: "Tracked Markers", value: trends.length, sub: "Across all reports", icon: Activity, tone: "text-[#f07c00]", glow: "hover-glow-orange" },
    { label: "Currently Flagged", value: flagged, sub: "Latest value outside range", icon: AlertCircle, tone: "text-[#e53e3e]", glow: "hover-glow" },
  ];

  return (
    <DashboardLayout>
      <div className="mx-auto max-w-[1400px]">
        <h1 className="text-2xl font-semibold tracking-tight text-[#0e1d38]">Analytics</h1>
        <p className="mt-1.5 text-sm text-[#5a6b86]">How each biomarker changes across your uploaded reports</p>

        <div className="mt-7 grid gap-5 lg:grid-cols-3">
          {metrics.map((m) => (
            <div key={m.label} className={`glass-card ${m.glow} rounded-2xl p-6 cursor-default`}>
              <m.icon className={m.tone} size={26} strokeWidth={1.9} />
              <p className="mt-4 text-xs font-medium uppercase tracking-[0.10em] text-[#8a97aa]">{m.label}</p>
              <p className="mt-1.5 text-3xl font-semibold tracking-tight text-[#0e1d38]">{m.value}</p>
              <p className="mt-1 text-xs text-[#a8b4c4]">{m.sub}</p>
            </div>
          ))}
        </div>

        {loading && <div className="glass-card mt-6 rounded-xl p-6 text-sm text-[#5a6b86]">Loading…</div>}
        {error && <div className="glass-card mt-6 rounded-xl p-6 text-sm text-[#e53e3e]">Could not load analytics.</div>}
        {!loading && !error && trends.length === 0 && (
          <div className="glass-card mt-6 rounded-xl p-6 text-sm text-[#5a6b86]">
            Upload a report to start tracking your biomarkers.
          </div>
        )}

        <div className="mt-6 grid gap-5 xl:grid-cols-2">
          {trends.map((t) => {
            const latest = t.points[t.points.length - 1];
            const data = t.points.map((p) => ({
              date: new Date(p.date).toLocaleDateString(),
              value: p.value,
            }));
            return (
              <section key={t.test_name} className="glass-card hover-glow rounded-2xl p-6">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <h2 className="text-sm font-semibold text-[#0e1d38]">{t.test_name}</h2>
                    <p className="mt-0.5 text-xs text-[#8a97aa]">
                      {t.reference_range ? `Reference ${t.reference_range}` : "No reference range"}
                    </p>
                  </div>
                  <span className={`${statusColor[latest.status] ?? "badge-red"} rounded-full px-2.5 py-0.5 text-xs font-semibold`}>
                    {latest.value} · {latest.status}
                  </span>
                </div>
                {t.points.length > 1 ? (
                  <div className="mt-4 h-48">
                    <ResponsiveContainer width="100%" height="100%">
                      <LineChart data={data}>
                        <CartesianGrid strokeDasharray="3 3" stroke="#0e1d3810" />
                        <XAxis dataKey="date" tick={{ fontSize: 11 }} />
                        <YAxis tick={{ fontSize: 11 }} domain={["auto", "auto"]} width={40} />
                        <Tooltip />
                        <Line type="monotone" dataKey="value" stroke="#2f7de8" strokeWidth={2.5} dot />
                      </LineChart>
                    </ResponsiveContainer>
                  </div>
                ) : (
                  <p className="mt-4 text-xs text-[#8a97aa]">Upload another report to see a trend.</p>
                )}
              </section>
            );
          })}
        </div>
      </div>
    </DashboardLayout>
  );
}
