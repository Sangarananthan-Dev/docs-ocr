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
      setError("Please select a PDF file first.");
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
        throw new Error(errorData.detail || "Failed to process the document.");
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
    <div className="flex flex-col min-h-screen bg-zinc-50 text-zinc-900 font-sans">
      {/* Header */}
      <header className="px-8 py-6 bg-white flex justify-between items-center">
        <div>
          <h1 className="text-xl font-medium tracking-tight text-zinc-800">
            Trust Document Extraction
          </h1>
          <p className="text-xs text-zinc-500 mt-1">
            Proof of Concept • Powered by Docling
          </p>
        </div>
        {result && (
          <button
            onClick={handleReset}
            className="text-xs font-medium text-zinc-500 hover:text-zinc-900 bg-zinc-100 hover:bg-zinc-200 px-4 py-2 transition-colors cursor-pointer"
          >
            Upload Another File
          </button>
        )}
      </header>

      {/* Main Workspace */}
      <main className="flex-1 flex flex-col px-8 pb-8">
        {!result ? (
          /* Upload View */
          <div className="flex-1 flex items-center justify-center py-12">
            <div className="w-full max-w-lg bg-white p-8">
              <h2 className="text-sm font-medium text-zinc-700 mb-6 uppercase tracking-wider">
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
                      {file ? file.name : "Click to select trust statement PDF"}
                    </p>
                    <p className="text-xs text-zinc-400">
                      PDF documents up to 50MB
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
                  {uploading ? "Processing layout..." : "Run Extraction"}
                </button>
              </form>
            </div>
          </div>
        ) : (
          /* Results View (Side-by-Side) */
          <div className="flex-1 grid grid-cols-1 lg:grid-cols-2 gap-8 mt-2 h-[calc(100vh-140px)]">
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

            {/* Right Column: Extracted Structured Data */}
            <div className="flex flex-col bg-white h-full overflow-hidden">
              {/* Metadata Panel */}
              <div className="px-6 py-4 bg-zinc-100">
                <span className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Extracted Metadata
                </span>
              </div>
              
              <div className="p-6 bg-zinc-50 grid grid-cols-2 sm:grid-cols-3 gap-y-6 gap-x-4">
                <div className="col-span-2">
                  <span className="block text-[10px] uppercase tracking-wider text-zinc-400 font-semibold">
                    Trust Name
                  </span>
                  <span className="text-sm font-medium text-zinc-800">
                    {result.data.metadata.trust_name || "—"}
                  </span>
                </div>
                <div>
                  <span className="block text-[10px] uppercase tracking-wider text-zinc-400 font-semibold">
                    Account Number
                  </span>
                  <span className="text-sm font-medium text-zinc-800">
                    {result.data.metadata.account_number || "—"}
                  </span>
                </div>
                <div>
                  <span className="block text-[10px] uppercase tracking-wider text-zinc-400 font-semibold">
                    Statement Date
                  </span>
                  <span className="text-sm font-medium text-zinc-800 font-mono">
                    {result.data.metadata.statement_date || "—"}
                  </span>
                </div>
                <div>
                  <span className="block text-[10px] uppercase tracking-wider text-zinc-400 font-semibold">
                    Opening Balance
                  </span>
                  <span className="text-sm font-semibold text-zinc-800 font-mono">
                    {result.data.metadata.opening_balance !== null
                      ? `$${result.data.metadata.opening_balance.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
                      : "—"}
                  </span>
                </div>
                <div>
                  <span className="block text-[10px] uppercase tracking-wider text-zinc-400 font-semibold">
                    Closing Balance
                  </span>
                  <span className="text-sm font-semibold text-zinc-800 font-mono">
                    {result.data.metadata.closing_balance !== null
                      ? `$${result.data.metadata.closing_balance.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
                      : "—"}
                  </span>
                </div>
              </div>

              {/* Transactions Ledger */}
              <div className="px-6 py-4 bg-zinc-100 flex justify-between items-center">
                <span className="text-xs font-semibold uppercase tracking-wider text-zinc-600">
                  Extracted Transactions
                </span>
                <span className="text-xs text-zinc-500 font-medium">
                  {result.data.transactions.length} rows found
                </span>
              </div>

              <div className="flex-1 overflow-auto">
                {result.data.transactions.length === 0 ? (
                  <div className="p-8 text-center text-xs text-zinc-400">
                    No transactions found in this document.
                  </div>
                ) : (
                  <table className="w-full text-left text-xs font-medium">
                    <thead className="sticky top-0 bg-zinc-200 text-zinc-600 font-semibold uppercase tracking-wider">
                      <tr>
                        <th className="px-6 py-3">Date</th>
                        <th className="px-6 py-3">Description</th>
                        <th className="px-6 py-3 text-right">Amount</th>
                        <th className="px-6 py-3 text-right">Balance</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-zinc-100">
                      {result.data.transactions.map((tx, idx) => (
                        <tr
                          key={idx}
                          className={`${idx % 2 === 0 ? "bg-white" : "bg-zinc-50"} hover:bg-zinc-100/50`}
                        >
                          <td className="px-6 py-3.5 font-mono text-zinc-600">
                            {tx.date}
                          </td>
                          <td className="px-6 py-3.5 text-zinc-800">
                            {tx.description}
                          </td>
                          <td
                            className={`px-6 py-3.5 text-right font-mono font-semibold ${
                              tx.amount < 0
                                ? "text-red-700"
                                : tx.amount > 0
                                ? "text-emerald-700"
                                : "text-zinc-400"
                            }`}
                          >
                            {tx.amount !== 0
                              ? `${tx.amount < 0 ? "-" : ""}$${Math.abs(tx.amount).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`
                              : "—"}
                          </td>
                          <td className="px-6 py-3.5 text-right font-mono text-zinc-700">
                            ${tx.balance.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                )}
              </div>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
