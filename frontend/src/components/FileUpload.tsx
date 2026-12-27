import { useState, type FormEvent } from "react";

interface FileUploadProps {
  loading: boolean;
  onUpload: (file: File, domain: string) => void;
}

export default function FileUpload({ loading, onUpload }: FileUploadProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [domain, setDomain] = useState<string>("");

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!selectedFile) return;
    onUpload(selectedFile, domain);
  }

  return (
    <section className="card">
      <h2>Upload Dataset</h2>
      <p className="card-subtitle">
        Upload a CSV or Excel file (.csv, .xlsx, .xls). The original file is never modified.
      </p>
      <form className="upload-row" onSubmit={handleSubmit}>
        <div className="field">
          <label htmlFor="dataset-file">Dataset File</label>
          <input
            id="dataset-file"
            type="file"
            accept=".csv,.xlsx,.xls"
            onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
          />
        </div>

        <div className="field" style={{ maxWidth: 260 }}>
          <label htmlFor="domain-select">Optional Domain Profile</label>
          <select
            id="domain-select"
            value={domain}
            onChange={(e) => setDomain(e.target.value)}
          >
            <option value="">Universal checks only</option>
            <option value="retail">Retail domain profile</option>
          </select>
        </div>

        <button className="btn" type="submit" disabled={!selectedFile || loading}>
          {loading ? "Analyzing..." : "Analyze Dataset"}
        </button>
      </form>
    </section>
  );
}
