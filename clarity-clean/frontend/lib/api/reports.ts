import api from "./client";

export interface Biomarker {
  test_name: string;
  value: string | number;
  unit?: string;
  reference_range?: string | null;
  status: string;
  explanation?: string | null;
  possible_causes?: string[] | null;
  questions_to_ask?: string[] | null;
  disclaimer?: string | null;
}

export interface ClarityReport {
  report_id: string;
  summary: string;
  normal_count: number;
  low_count: number;
  high_count: number;
  biomarkers: Biomarker[];
  attention_required: Biomarker[];
  normal_biomarkers: Biomarker[];
}

export interface ReportHistoryItem {
  id: string;
  file_name: string;
  summary: string;
  uploaded_at: string;
}

export interface TrendPoint {
  date: string;
  value: number;
  status: string;
  report_id: string;
}

export interface BiomarkerTrend {
  test_name: string;
  reference_range: string | null;
  points: TrendPoint[];
}

export async function uploadReport(file: File): Promise<ClarityReport> {
  const formData = new FormData();
  formData.append("file", file);
  return (await api.post("/reports/upload", formData)).data;
}

export async function getReports(): Promise<ReportHistoryItem[]> {
  return (await api.get("/reports/history")).data;
}

export async function getReport(reportId: string): Promise<ClarityReport> {
  return (await api.get(`/reports/${reportId}`)).data;
}

export async function deleteReport(reportId: string): Promise<void> {
  await api.delete(`/reports/${reportId}`);
}

export async function getTrends(): Promise<BiomarkerTrend[]> {
  return (await api.get("/analytics/trends")).data;
}
