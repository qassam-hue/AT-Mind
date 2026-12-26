"use client";

import { Document, Page, pdfjs } from "react-pdf";
import { useState } from "react";

pdfjs.GlobalWorkerOptions.workerSrc = `//cdnjs.cloudflare.com/ajax/libs/pdf.js/${pdfjs.version}/pdf.worker.min.js`;

export function PdfViewer({ url, page }: { url: string; page?: number }) {
  const [numPages, setNumPages] = useState(0);
  return (
    <div className="border rounded bg-white p-2">
      <Document file={url} onLoadSuccess={({ numPages }) => setNumPages(numPages)}>
        <Page pageNumber={page || 1} width={600} />
      </Document>
      <div className="text-xs text-slate-500 mt-1">صفحات: {numPages}</div>
    </div>
  );
}
