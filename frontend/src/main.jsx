import React from "react";
import { createRoot } from "react-dom/client";
import { Download, FileAudio, FileText, Loader2, UploadCloud, Wand2 } from "lucide-react";
import "./styles.css";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";
const allowedTypes = [".pdf", ".docx", ".txt", ".ppt", ".pptx"];

function App() {
  const [file, setFile] = React.useState(null);
  const [documentInfo, setDocumentInfo] = React.useState(null);
  const [summaryType, setSummaryType] = React.useState("medium");
  const [summary, setSummary] = React.useState(null);
  const [audio, setAudio] = React.useState(null);
  const [busy, setBusy] = React.useState("");
  const [error, setError] = React.useState("");
  const [progress, setProgress] = React.useState(0);

  const selectFile = (incomingFile) => {
    setError("");
    setSummary(null);
    setAudio(null);
    setDocumentInfo(null);
    if (!incomingFile) return;
    const extension = "." + incomingFile.name.split(".").pop().toLowerCase();
    if (!allowedTypes.includes(extension)) {
      setError("Unsupported file type. Upload PDF, DOCX, TXT, PPT, or PPTX.");
      return;
    }
    setFile(incomingFile);
  };

  const upload = async () => {
    if (!file) {
      setError("Choose a document first.");
      return;
    }
    setBusy("Uploading and parsing document");
    setProgress(15);
    setError("");
    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${API_URL}/upload`, { method: "POST", body: formData });
      const data = await parseResponse(response);
      setDocumentInfo(data);
      setProgress(data.progress || 35);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy("");
    }
  };

  const summarize = async () => {
    if (!documentInfo?.document_id) {
      setError("Upload a document before summarizing.");
      return;
    }
    setBusy("Generating summary with Groq");
    setProgress(55);
    setError("");
    setAudio(null);

    try {
      const response = await fetch(`${API_URL}/summarize`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          document_id: documentInfo.document_id,
          summary_type: summaryType,
          language: "English",
        }),
      });
      const data = await parseResponse(response);
      setSummary(data);
      setProgress(data.progress || 80);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy("");
    }
  };

  const generateAudio = async () => {
    if (!summary?.summary) {
      setError("Generate a summary before creating audio.");
      return;
    }
    setBusy("Creating MP3 narration");
    setProgress(90);
    setError("");

    try {
      const response = await fetch(`${API_URL}/generate-audio`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          document_id: summary.document_id,
          text: summary.summary,
          language: "en",
        }),
      });
      const data = await parseResponse(response);
      setAudio(data);
      setProgress(100);
    } catch (err) {
      setError(err.message);
    } finally {
      setBusy("");
    }
  };

  const downloadSummary = () => {
    if (!summary?.summary) return;
    const blob = new Blob([summary.summary], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    triggerDownload(url, `${documentInfo?.filename || "summary"}.txt`);
    URL.revokeObjectURL(url);
  };

  return (
    <main className="app-shell">
      <section className="workspace">
        <header className="topbar">
          <div>
            <p className="eyebrow">AI document workflow</p>
            <h1>Summarization and voice generation</h1>
          </div>
          <div className="status-pill">{progress}%</div>
        </header>

        <div className="flow-grid">
          <section className="panel upload-panel">
            <DropZone file={file} onFile={selectFile} />
            <div className="controls-row">
              <button className="primary" onClick={upload} disabled={Boolean(busy)}>
                {busy.includes("Uploading") ? <Loader2 className="spin" /> : <UploadCloud />}
                Upload
              </button>
              <SummarySelector value={summaryType} onChange={setSummaryType} />
              <button className="primary secondary" onClick={summarize} disabled={Boolean(busy) || !documentInfo}>
                {busy.includes("summary") ? <Loader2 className="spin" /> : <Wand2 />}
                Summarize
              </button>
            </div>
            {documentInfo && <Metadata info={documentInfo} />}
          </section>

          <section className="panel result-panel">
            <div className="panel-heading">
              <FileText />
              <h2>Summary</h2>
              {summary && (
                <button className="icon-button" onClick={downloadSummary} title="Download summary">
                  <Download />
                </button>
              )}
            </div>
            {summary ? (
              <SummaryView summary={summary} />
            ) : (
              <EmptyState text="Your generated summary will appear here." />
            )}
          </section>

          <section className="panel audio-panel">
            <div className="panel-heading">
              <FileAudio />
              <h2>Voice narration</h2>
              {audio && (
                <a className="icon-button" href={`${API_URL}${audio.audio_url}`} download title="Download MP3">
                  <Download />
                </a>
              )}
            </div>
            <button className="primary" onClick={generateAudio} disabled={Boolean(busy) || !summary}>
              {busy.includes("MP3") ? <Loader2 className="spin" /> : <FileAudio />}
              Generate MP3
            </button>
            {audio ? (
              <audio className="player" controls src={`${API_URL}${audio.audio_url}`} />
            ) : (
              <EmptyState text="Create an MP3 after the summary is ready." />
            )}
          </section>
        </div>

        {busy && <div className="toast loading"><Loader2 className="spin" />{busy}</div>}
        {error && <div className="toast error">{error}</div>}
      </section>
    </main>
  );
}

function DropZone({ file, onFile }) {
  const [dragging, setDragging] = React.useState(false);
  return (
    <label
      className={`drop-zone ${dragging ? "dragging" : ""}`}
      onDragOver={(event) => {
        event.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(event) => {
        event.preventDefault();
        setDragging(false);
        onFile(event.dataTransfer.files?.[0]);
      }}
    >
      <UploadCloud />
      <input type="file" accept=".pdf,.docx,.txt,.ppt,.pptx" onChange={(event) => onFile(event.target.files?.[0])} />
      <span>{file ? file.name : "Drop a document or choose a file"}</span>
      <small>PDF, DOCX, TXT, PPT, PPTX</small>
    </label>
  );
}

function SummarySelector({ value, onChange }) {
  return (
    <div className="segmented" role="group" aria-label="Summary length">
      {["short", "medium", "detailed"].map((option) => (
        <button key={option} className={value === option ? "active" : ""} onClick={() => onChange(option)}>
          {option}
        </button>
      ))}
    </div>
  );
}

function Metadata({ info }) {
  return (
    <div className="metadata">
      <span>{info.filename}</span>
      <span>{info.section_count} sections</span>
      <span>{info.metadata?.source_type?.toUpperCase()}</span>
    </div>
  );
}

function SummaryView({ summary }) {
  return (
    <div className="summary-view">
      <pre>{summary.summary}</pre>
      {summary.keywords?.length > 0 && (
        <div className="keywords">
          {summary.keywords.map((keyword) => (
            <span key={keyword}>{keyword}</span>
          ))}
        </div>
      )}
    </div>
  );
}

function EmptyState({ text }) {
  return <div className="empty-state">{text}</div>;
}

async function parseResponse(response) {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(data.detail || "Request failed.");
  }
  return data;
}

function triggerDownload(url, filename) {
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
}

createRoot(document.getElementById("root")).render(<App />);
