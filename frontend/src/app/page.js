"use client";

import { useState } from "react";

export default function Home() {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setError("Please select a file first.");
      return;
    }

    setUploading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/upload", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const errorData = await response.json();
        throw new Error(errorData.detail || "Failed to parse the document.");
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(err.message || "An unexpected error occurred.");
    } finally {
      setUploading(false);
    }
  };

  const handleReset = () => {
    setFile(null);
    setResult(null);
    setError(null);
  };

  return (
    <div className="flex flex-col min-h-screen w-screen max-w-none bg-zinc-50 text-zinc-900 font-sans overflow-x-hidden">
      {/* Header */}
      <header className="px-4 py-4 w-screen bg-white flex justify-between items-center">
        <div>
          <h1 className="text-xl font-medium tracking-tight text-zinc-800">
            Document Extraction & Layout Engine
          </h1>
          <p className="text-xs text-zinc-500 mt-1">
            Proof of Concept • Raw layout, tables, formulas & text parsing
          </p>
        </div>
        {result && (
          <button
            onClick={handleReset}
            className="text-xs font-semibold uppercase tracking-wider text-zinc-500 hover:text-zinc-900 bg-zinc-100 hover:bg-zinc-200 px-4 py-2 transition-colors cursor-pointer"
          >
            Upload Another File
          </button>
        )}
      </header>

      {/* Main Workspace */}
      <main className="flex-1 flex flex-col w-screen px-4 pb-4 max-w-none">
        {!result ? (
          /* Upload Screen */
          <div className="flex-1 flex items-center justify-center py-12">
            <div className="w-full max-w-lg bg-white p-8">
              <h2 className="text-xs font-semibold text-zinc-500 mb-6 uppercase tracking-wider">
                Ingest Document
              </h2>
              
              <form onSubmit={handleUpload} className="space-y-6">
                <div className="bg-zinc-100 p-8 flex flex-col items-center justify-center text-center relative">
                  <input
                    type="file"
                    accept=".pdf"
                    onChange={handleFileChange}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                    disabled={uploading}
                  />
                  <div className="space-y-2">
                    <p className="text-sm text-zinc-600">
                      {file ? file.name : "Click to select a PDF document"}
                    </p>
                    <p className="text-xs text-zinc-400">
                      PDF files containing tables, text, formulas, or images
                    </p>
                  </div>
                </div>

                {error && (
                  <div className="bg-red-50 p-4 text-xs text-red-700 font-medium">
                    {error}
                  </div>
                )}

                <button
                  type="submit"
                  disabled={uploading || !file}
                  className={`w-full py-3 text-xs font-semibold uppercase tracking-wider transition-colors ${
                    uploading || !file
                      ? "bg-zinc-200 text-zinc-400 cursor-not-allowed"
                      : "bg-zinc-900 text-white hover:bg-zinc-800 cursor-pointer"
                  }`}
                >
                  {uploading ? "Analyzing document structure..." : "Extract Document Layout"}
                </button>
              </form>
            </div>
          </div>
        ) : (
          /* Workspace View (Side-by-Side) */
          <div className="flex-1 grid grid-cols-1 lg:grid-cols-2 gap-4 mt-2 h-[calc(100vh-140px)] w-full max-w-none">
            {/* Left Column: Original Document */}
            <div className="flex flex-col bg-white h-full overflow-hidden">
              <div className="px-6 py-4 bg-zinc-100 flex justify-between items-center">
                <span className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Original PDF Document
                </span>
                <span className="text-xs text-zinc-500 font-mono">
                  {result.filename}
                </span>
              </div>
              <div className="flex-1 bg-zinc-200">
                <iframe
                  src={`http://127.0.0.1:8000/api/pdf/${result.file_id}`}
                  className="w-full h-full"
                  title="Original Document PDF"
                />
              </div>
            </div>

            {/* Right Column: Extracted Structural Data */}
            <div className="flex flex-col bg-white h-full overflow-hidden">
              <div className="px-6 py-4 bg-zinc-100 flex justify-between items-center">
                <span className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Extracted Document Structure & Layout
                </span>
                <span className="text-xs text-zinc-500 font-semibold uppercase">
                  Raw Output
                </span>
              </div>

              {/* Rendered HTML container */}
              <div className="flex-1 overflow-auto p-6 docling-output bg-white">
                <div 
                  dangerouslySetInnerHTML={{ __html: result.data.html }} 
                />
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
