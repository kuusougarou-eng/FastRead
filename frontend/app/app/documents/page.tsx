"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import type { DocumentSummary } from "../../../lib/api";
import { clientApiFetch } from "../../../lib/client-api";

export default function DocumentsPage() {
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    clientApiFetch("/api/documents")
      .then(async (response) => {
        if (!response.ok) return { items: [] };
        return (await response.json()) as { items: DocumentSummary[] };
      })
      .then((payload) => {
        if (!cancelled) setDocuments(payload.items);
      })
      .catch(() => {
        if (!cancelled) setDocuments([]);
      })
      .finally(() => {
        if (!cancelled) setIsLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <main className="px-6 py-10">
      <div className="mx-auto max-w-6xl">
        <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.3em] text-rs-amber">Documents</p>
            <h1 className="mt-2 text-4xl font-bold">履歴</h1>
          </div>
          <Link className="rounded-full bg-rs-amber px-5 py-3 font-semibold text-rs-ink hover:bg-rs-text" href="/app/new">
            新規投入
          </Link>
        </div>

        {isLoading ? (
          <div className="mt-8 rounded-lg border border-dashed border-rs-line bg-rs-surface p-10 text-center text-rs-muted">
            読み込み中です。
          </div>
        ) : documents.length === 0 ? (
          <div className="mt-8 rounded-lg border border-dashed border-rs-line bg-rs-surface p-10 text-center text-rs-muted">
            まだ文書がありません。
          </div>
        ) : (
          <div className="mt-8 overflow-hidden rounded-lg border border-rs-line bg-rs-surface">
            <div className="grid grid-cols-[1fr_120px_120px_120px] gap-4 border-b border-rs-line px-5 py-3 text-sm text-rs-dim">
              <span>Title</span>
              <span>Type</span>
              <span>Status</span>
              <span>Time</span>
            </div>
            {documents.map((document) => (
              <Link
                key={document.document_id}
                href={`/app/reader?id=${document.document_id}`}
                className="grid grid-cols-[1fr_120px_120px_120px] gap-4 border-b border-rs-raised px-5 py-4 text-sm hover:bg-rs-raised"
              >
                <span className="min-w-0 truncate font-medium text-rs-text">{document.title || "Untitled Document"}</span>
                <span className="uppercase text-rs-muted">{document.source_type}</span>
                <span className="text-rs-teal">{document.status}</span>
                <span className="text-rs-muted">{document.estimated_seconds ?? 0}s</span>
              </Link>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}
