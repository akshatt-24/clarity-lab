import { AlertCircle, CheckCircle2 } from "lucide-react";
import { ClarityReport } from "@/lib/api/reports";
import AttentionCard from "./AttentionCard";
import NormalBiomarkersCard from "./NormalBiomarkersCard";

export default function ReportViewer({ report }: { report: ClarityReport }) {
  const attention = report.attention_required ?? [];
  const normal    = report.normal_biomarkers   ?? [];

  return (
    <section className="mt-7 space-y-5">
      <div className="grid gap-4 lg:grid-cols-3">
        {/* Summary */}
        <div className="glass-card hover-glow rounded-2xl p-6 lg:col-span-2">
          <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[#8a97aa]">Summary</p>
          <h2 className="mt-2 text-base font-semibold text-[#0e1d38]">Report interpretation</h2>
          <p className="mt-3 text-sm leading-relaxed text-[#5a6b86]">
            {report.summary ?? "Your report was processed."}
          </p>
        </div>
        {/* Biomarkers overview */}
        <div className="glass-card hover-glow rounded-2xl p-6">
          <p className="text-[10px] font-semibold uppercase tracking-[0.14em] text-[#8a97aa]">Biomarkers</p>
          <div className="mt-4 grid grid-cols-3 gap-2.5 text-center">
            <Metric label="Normal" value={report.normal_count ?? normal.length}   tone="green"  />
            <Metric label="Low"    value={report.low_count ?? 0}                  tone="blue"   />
            <Metric label="High"   value={report.high_count ?? 0}  tone="orange" />
          </div>
        </div>
      </div>

      <div className="grid gap-5 xl:grid-cols-2">
        {/* Attention */}
        <div className="glass-card hover-glow rounded-2xl p-6">
          <div className="flex items-center gap-2.5">
            <AlertCircle className="text-[#e53e3e]" size={18} />
            <h3 className="text-sm font-semibold text-[#0e1d38]">Needs Attention</h3>
          </div>
          <div className="mt-4 space-y-2.5">
            {attention.length ? (
              attention.map((item, index) => (
                <AttentionCard key={String(item.test_name ?? index)} biomarker={item} />
              ))
            ) : (
              <p className="rounded-xl bg-white/58 px-4 py-3 text-xs text-[#5a6b86]">No values outside the reference range.</p>
            )}
          </div>
        </div>

        {/* Normal */}
        <div className="glass-card hover-glow rounded-2xl p-6">
          <div className="flex items-center gap-2.5">
            <CheckCircle2 className="text-[#28893e]" size={18} />
            <h3 className="text-sm font-semibold text-[#0e1d38]">Normal Biomarkers</h3>
          </div>
          <div className="mt-4 space-y-2.5">
            {normal.length ? (
              <NormalBiomarkersCard biomarkers={normal} />
            ) : (
              <p className="rounded-xl bg-white/58 px-4 py-3 text-xs text-[#5a6b86]">Normal biomarkers will appear here after analysis.</p>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}

function Metric({ label, value, tone }: { label: string; value: number; tone: "green" | "blue" | "orange" }) {
  const color =
    tone === "green"  ? "text-[#28893e]"  :
    tone === "blue"   ? "text-[#2f7de8]"  :
                        "text-[#f07c00]";
  return (
    <div className="rounded-xl bg-white/58 p-3">
      <div className={`text-2xl font-semibold ${color}`}>{value}</div>
      <div className="mt-0.5 text-[11px] font-medium text-[#8a97aa]">{label}</div>
    </div>
  );
}
