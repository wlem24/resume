import { useRef, useState } from "react";
import { IconUpload, IconFileText, IconX } from "../ui/Icons";

export default function DropZone({ file, onChange, accept = ".pdf,application/pdf" }) {
  const [isDragging, setIsDragging] = useState(false);
  const inputRef = useRef(null);

  function handleDragEnter(e) {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  }
  function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  }
  function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    // Only clear if leaving the dropzone itself, not a child element
    if (!e.currentTarget.contains(e.relatedTarget)) setIsDragging(false);
  }
  function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
    const dropped = e.dataTransfer.files?.[0];
    if (dropped) validateAndSet(dropped);
  }
  function handleInputChange(e) {
    const selected = e.target.files?.[0];
    if (selected) validateAndSet(selected);
    // Reset input so the same file can be re-selected after clearing
    e.target.value = "";
  }
  function validateAndSet(f) {
    const isPDF = f.type === "application/pdf" || f.name.toLowerCase().endsWith(".pdf");
    onChange(isPDF ? f : null, isPDF ? null : "Only PDF files are accepted.");
  }
  function clearFile(e) {
    e.stopPropagation();
    onChange(null, null);
  }

  const zoneClass = [
    "dropzone",
    isDragging ? "drag-over" : "",
    file ? "has-file" : "",
  ].filter(Boolean).join(" ");

  return (
    <div
      className={zoneClass}
      onClick={() => !file && inputRef.current?.click()}
      onDragEnter={handleDragEnter}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onDrop={handleDrop}
      role="button"
      tabIndex={0}
      aria-label="Upload PDF resume"
      onKeyDown={(e) => e.key === "Enter" && !file && inputRef.current?.click()}
    >
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        onChange={handleInputChange}
        style={{ display: "none" }}
      />

      {file ? (
        /* File selected state */
        <>
          <div className="dropzone-icon">
            <IconFileText size={26} />
          </div>
          <div className="dropzone-title" style={{ marginBottom: "var(--s3)" }}>
            Resume selected
          </div>
          <div className="dropzone-file-info">
            <IconFileText size={14} />
            {file.name}
            <span style={{ color: "var(--text-subtle)", marginLeft: "var(--s1)" }}>
              ({(file.size / 1024).toFixed(0)} KB)
            </span>
          </div>
          <button
            type="button"
            className="btn btn-sm btn-ghost"
            onClick={clearFile}
            style={{ marginTop: "var(--s4)", color: "var(--text-muted)" }}
          >
            <IconX size={14} />
            Remove file
          </button>
        </>
      ) : (
        /* Empty state */
        <>
          <div className="dropzone-icon">
            <IconUpload size={26} />
          </div>
          <div className="dropzone-title">
            {isDragging ? "Drop your resume here" : "Drag your resume here"}
          </div>
          <div className="dropzone-sub">or click to browse files</div>
          <button
            type="button"
            className="btn btn-secondary btn-sm"
            onClick={(e) => { e.stopPropagation(); inputRef.current?.click(); }}
          >
            Browse files
          </button>
          <p className="dropzone-hint" style={{ marginTop: "var(--s3)" }}>
            PDF format only · Max 10 MB
          </p>
        </>
      )}
    </div>
  );
}
