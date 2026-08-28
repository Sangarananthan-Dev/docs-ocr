"use client";

import { useState } from "react";
import JsonView from "react18-json-view";
import "react18-json-view/src/style.css";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";

const getBackendUrl = (path) => {
  if (typeof window !== "undefined") {
    const hostname = window.location.hostname;
    return `http://${hostname}:8000${path}`;
  }
  return `http://localhost:8000${path}`;
};

export default function Home() {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [currentPage, setCurrentPage] = useState(0);
  const [activeTab, setActiveTab] = useState("layout");
  const [engine, setEngine] = useState("docling");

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
    setCurrentPage(0);

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(getBackendUrl(`/api/upload?engine=${engine}`), {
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
    setCurrentPage(0);
    setActiveTab("layout");
  };

  return (
    <div className="flex flex-col min-h-screen w-screen max-w-none bg-zinc-50 text-zinc-900 font-sans overflow-x-hidden">
      {/* Header */}
      {result && (
        <header className="px-4 py-4 w-screen bg-white flex justify-end items-center">
          <button
            onClick={handleReset}
            className="text-xs font-semibold uppercase tracking-wider text-zinc-500 hover:text-zinc-900 bg-zinc-100 hover:bg-zinc-200 px-4 py-2 transition-colors cursor-pointer"
          >
            Upload Another File
          </button>
        </header>
      )}

      {/* Main Workspace */}
      <main className="flex-1 flex flex-col w-screen px-4 pb-4 max-w-none">
        {!result ? (
          /* Upload Screen */
          <div className="flex-1 flex items-center justify-center py-12">
            <div className="w-full max-w-lg bg-white p-8">
              <div className="flex justify-between items-center mb-6">
                <h2 className="text-xs font-semibold text-zinc-500 uppercase tracking-wider">
                  Ingest Document
                </h2>
                
                {/* Engine Selector Toggle */}
                <div className="flex gap-1 bg-zinc-100 p-0.5">
                  <button
                    type="button"
                    onClick={() => setEngine("docling")}
                    className={`text-[9px] font-semibold uppercase tracking-wider px-3 py-1.5 transition-colors cursor-pointer ${
                      engine === "docling"
                        ? "bg-white text-zinc-900 shadow-none font-bold"
                        : "text-zinc-500 hover:text-zinc-900"
                    }`}
                  >
                    Docling
                  </button>
                  <button
                    type="button"
                    onClick={() => setEngine("glm")}
                    className={`text-[9px] font-semibold uppercase tracking-wider px-3 py-1.5 transition-colors cursor-pointer ${
                      engine === "glm"
                        ? "bg-white text-zinc-900 shadow-none font-bold"
                        : "text-zinc-500 hover:text-zinc-900"
                    }`}
                  >
                    GLM-4V
                  </button>
                </div>
              </div>
              
              <form onSubmit={handleUpload} className="space-y-6">
                <div className="bg-zinc-100 p-8 flex flex-col items-center justify-center text-center relative">
                  <input
                    type="file"
                    accept=".pdf,.png,.jpg,.jpeg,.tiff,.tif,.docx,.xlsx,.pptx"
                    onChange={handleFileChange}
                    className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
                    disabled={uploading}
                  />
                  <div className="space-y-2">
                    <p className="text-sm text-zinc-600">
                      {file ? file.name : "Click to select a document or image"}
                    </p>
                    <p className="text-xs text-zinc-400">
                      PDF, Images (PNG, JPG, TIFF) or Office files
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
          /* Workspace View (Full-Width Raw Output with Tabbed Views) */
          (() => {
            const pages = result.data.html
              .split(/<div[^>]*class="[^"]*page-break[^"]*"[^>]*><\/div>/i)
              .filter((p) => p.trim());

            return (
              <div className="flex-1 flex flex-col bg-white h-[calc(100vh-140px)] w-full max-w-none overflow-hidden">
                {/* Tabbed Header Bar */}
                <div className="px-6 py-4 bg-zinc-100 flex justify-between items-center select-none">
                  {/* Tabs Selection */}
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => setActiveTab("layout")}
                      className={`text-[10px] font-semibold uppercase tracking-wider transition-colors cursor-pointer px-3 py-2 ${
                        activeTab === "layout"
                          ? "bg-zinc-200 text-zinc-900 font-bold"
                          : "text-zinc-500 hover:text-zinc-900"
                      }`}
                    >
                      Document Layout
                    </button>
                    <button
                      onClick={() => setActiveTab("markdown")}
                      className={`text-[10px] font-semibold uppercase tracking-wider transition-colors cursor-pointer px-3 py-2 ${
                        activeTab === "markdown"
                          ? "bg-zinc-200 text-zinc-900 font-bold"
                          : "text-zinc-500 hover:text-zinc-900"
                      }`}
                    >
                      Raw Text (Markdown)
                    </button>
                    <button
                      onClick={() => setActiveTab("json")}
                      className={`text-[10px] font-semibold uppercase tracking-wider transition-colors cursor-pointer px-3 py-2 ${
                        activeTab === "json"
                          ? "bg-zinc-200 text-zinc-900 font-bold"
                          : "text-zinc-500 hover:text-zinc-900"
                      }`}
                    >
                      Raw JSON
                    </button>
                  </div>
                  
                  {/* Flat Page Switcher (Only visible in Document Layout tab) */}
                  {activeTab === "layout" && pages.length > 1 && (
                    <div className="flex items-center gap-6 text-xs">
                      <button
                        disabled={currentPage === 0}
                        onClick={() => setCurrentPage((prev) => Math.max(0, prev - 1))}
                        className={`font-semibold uppercase tracking-wider cursor-pointer transition-colors ${
                          currentPage === 0 
                            ? "text-zinc-300 cursor-not-allowed" 
                            : "text-zinc-500 hover:text-zinc-900"
                        }`}
                      >
                        Prev Page
                      </button>
                      <span className="font-mono text-zinc-500 font-medium">
                        Page {currentPage + 1} of {pages.length}
                      </span>
                      <button
                        disabled={currentPage === pages.length - 1}
                        onClick={() => setCurrentPage((prev) => Math.min(pages.length - 1, prev + 1))}
                        className={`font-semibold uppercase tracking-wider cursor-pointer transition-colors ${
                          currentPage === pages.length - 1 
                            ? "text-zinc-300 cursor-not-allowed" 
                            : "text-zinc-500 hover:text-zinc-900"
                        }`}
                      >
                        Next Page
                      </button>
                    </div>
                  )}

                  <span className="text-xs text-zinc-500 font-mono">
                    {result.filename}
                  </span>
                </div>

                {/* Tab Contents */}
                <div className="flex-1 overflow-auto bg-white flex flex-col">
                  {activeTab === "layout" && (
                    <div className="flex-1 overflow-auto p-8 docling-output">
                      <div dangerouslySetInnerHTML={{ __html: pages[currentPage] || "" }} />
                    </div>
                  )}

                  {activeTab === "markdown" && (
                    <div className="flex-1 overflow-auto p-8 prose max-w-none text-zinc-700 bg-white select-text">
                      <ReactMarkdown
                        remarkPlugins={[remarkGfm, remarkMath]}
                        rehypePlugins={[rehypeKatex]}
                        components={{
                          table: ({node, ...props}) => (
                            <div className="overflow-x-auto my-6">
                              <table className="min-w-full border-collapse" {...props} />
                            </div>
                          ),
                          th: ({node, ...props}) => (
                            <th className="bg-zinc-100 text-zinc-600 font-semibold text-xs uppercase tracking-wider p-3 text-left border-b border-zinc-200 white-space-nowrap" {...props} />
                          ),
                          td: ({node, ...props}) => (
                            <td className="p-3 border-b border-zinc-100 text-zinc-800 text-xs white-space-nowrap" {...props} />
                          ),
                        }}
                      >
                        {result.data.markdown}
                      </ReactMarkdown>
                    </div>
                  )}

                  {activeTab === "json" && (
                    <div className="flex-1 overflow-auto p-8 font-mono text-xs select-text bg-white">
                      <JsonView 
                        src={result} 
                        enableClipboard={true} 
                        displaySize={true} 
                        collapseDepth={2}
                      />
                    </div>
                  )}
                </div>
              </div>
            );
          })()
        )}
      </main>
    </div>
  );
}
