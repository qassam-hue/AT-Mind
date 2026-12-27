"use client";

import { useRef, useState } from "react";
import { formatBytes } from "@/lib/format";

interface FileFieldProps {
  id: string;
  label: string;
  hint?: string;
  accept: string;
  extensions: string[];
  file: File | null;
  onChange: (file: File | null) => void;
  maxMb?: number;
}

export function FileField({
  id,
  label,
  hint,
  accept,
  extensions,
  file,
  onChange,
  maxMb = 25,
}: FileFieldProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [error, setError] = useState<string | null>(null);
  const [dragging, setDragging] = useState(false);

  function handleFile(candidate: File | null) {
    if (!candidate) return;
    const ext = candidate.name.toLowerCase().match(/\.[^.]+$/)?.[0] ?? "";
    if (!extensions.includes(ext)) {
      setError(`نوع الملف غير مدعوم. المسموح: ${extensions.join("، ")}`);
      return;
    }
    if (candidate.size > maxMb * 1024 * 1024) {
      setError(`الملف كبير جداً (الحد ${maxMb} ميغابايت).`);
      return;
    }
    setError(null);
    onChange(candidate);
  }

  if (file) {
    return (
      <div>
        <label className="mb-1.5 block text-sm font-semibold text-navy">{label}</label>
        <div className="flex items-center justify-between gap-3 rounded-xl border border-teal/40 bg-teal/5 px-4 py-3">
          <div className="min-w-0">
            <div className="truncate text-sm font-medium text-navy" dir="ltr" title={file.name}>
              {file.name}
            </div>
            <div className="text-xs text-slate-500">{formatBytes(file.size)} · جاهز للرفع</div>
          </div>
          <div className="flex shrink-0 items-center gap-2">
            <button
              type="button"
              onClick={() => inputRef.current?.click()}
              className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:border-teal hover:text-teal"
            >
              تغيير
            </button>
            <button
              type="button"
              onClick={() => {
                setError(null);
                onChange(null);
              }}
              className="rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-red-600 hover:border-red-400"
            >
              إزالة
            </button>
          </div>
        </div>
        <input
          ref={inputRef}
          id={id}
          type="file"
          accept={accept}
          className="sr-only"
          tabIndex={-1}
          aria-hidden="true"
          onChange={(e) => {
            handleFile(e.target.files?.[0] ?? null);
            e.target.value = "";
          }}
        />
      </div>
    );
  }

  return (
    <div>
      <label htmlFor={id} className="mb-1.5 block text-sm font-semibold text-navy">
        {label}
      </label>
      <input
        ref={inputRef}
        id={id}
        type="file"
        accept={accept}
        className="sr-only"
        onChange={(e) => {
          handleFile(e.target.files?.[0] ?? null);
          e.target.value = "";
        }}
      />
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        onDragOver={(e) => {
          e.preventDefault();
          setDragging(true);
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={(e) => {
          e.preventDefault();
          setDragging(false);
          handleFile(e.dataTransfer.files?.[0] ?? null);
        }}
        className={`flex w-full flex-col items-center justify-center gap-1 rounded-xl border-2 border-dashed px-4 py-7 text-center transition ${
          dragging
            ? "border-teal bg-teal/10"
            : "border-slate-300 bg-slate-50 hover:border-teal hover:bg-teal/5"
        }`}
      >
        <span className="flex h-10 w-10 items-center justify-center rounded-full bg-teal/10 text-teal">
          <svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
            <path d="M12 16V4" />
            <path d="m7 9 5-5 5 5" />
            <path d="M20 16.5A4.5 4.5 0 0 0 17.5 8h-1.1A7 7 0 1 0 4 15.9" />
          </svg>
        </span>
        <span className="text-sm font-semibold text-navy">اسحب الملف هنا أو اضغط للاختيار</span>
        {hint && <span className="text-xs text-slate-500">{hint}</span>}
      </button>
      {error && <p className="mt-2 text-xs font-medium text-red-600">{error}</p>}
    </div>
  );
}
