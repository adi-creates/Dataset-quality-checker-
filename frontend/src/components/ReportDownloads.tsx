import { useState } from "react";
import { downloadReport } from "../services/api";
import type { ReportFormat } from "../types";

interface ReportDownloadsProps {
  analysisId: string;
  filename: string;
  onError: (message: string) => void;
}

export default function ReportDownloads({
  analysisId,
  filename,
  onError,
}: ReportDownloadsProps) {
  const [downloading, setDownloading] = useState<ReportFormat | null>(null);
  const stem = filename.replace(/\.[^.]+$/, "") || "dataset";

  async function handleDownload(format: ReportFormat) {
    setDownloading(format);
    try {
      await downloadReport(analysisId, format, stem);
    } catch {
      onError(`Failed to download ${format.toUpperCase()} report.`);
    } finally {
      setDownloading(null);
    }
  }

  return (
    <section className="card">
      <h2>Download Reports</h2>
      <p className="card-subtitle">
        Export the dataset summary, independent quality metrics, issues, anomalies, and domain violations.
      </p>
      <div className="btn-group">
        <button
          className="btn"
          type="button"
          onClick={() => handleDownload("csv")}
          disabled={downloading !== null}
        >
          {downloading === "csv" ? "Generating CSV..." : "Download CSV"}
        </button>
        <button
          className="btn btn-secondary"
          type="button"
          onClick={() => handleDownload("excel")}
          disabled={downloading !== null}
        >
          {downloading === "excel" ? "Generating Excel..." : "Download Excel (.xlsx)"}
        </button>
        <button
          className="btn btn-secondary"
          type="button"
          onClick={() => handleDownload("pdf")}
          disabled={downloading !== null}
        >
          {downloading === "pdf" ? "Generating PDF..." : "Download PDF"}
        </button>
      </div>
    </section>
  );
}
