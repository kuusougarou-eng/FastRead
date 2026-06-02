"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { RsvpReader } from "../../../components/RsvpReader";
import { clientApiFetch } from "../../../lib/client-api";
import type { RSVPDocument } from "../../../lib/mock-rsvp";

export default function ReaderPage() {
  const [document, setDocument] = useState<RSVPDocument | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const id = new URLSearchParams(window.location.search).get("id");
    if (!id) {
      setError("document idがありません。");
      return;
    }
    clientApiFetch(`/api/documents/${id}/rsvp`)
      .then(async (response) => {
        if (!response.ok) throw new Error("RSVPを取得できませんでした。");
        return (await response.json()) as RSVPDocument;
      })
      .then(setDocument)
      .catch((error) => setError(error instanceof Error ? error.message : "RSVPを取得できませんでした。"));
  }, []);

  return (
    <main className="px-6 py-10">
      <div className="mx-auto max-w-6xl">
        <div className="mb-6 flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
          <div>
            <Link className="text-sm text-rs-amber hover:text-rs-text" href="/app/documents">
              ← 履歴へ戻る
            </Link>
            <h1 className="mt-3 text-4xl font-bold">{document?.title ?? "Reader"}</h1>
          </div>
          <Link className="rounded-full border border-rs-line px-5 py-3 text-sm text-rs-muted hover:bg-rs-raised" href="/app/new">
            追加投入
          </Link>
        </div>
        {document ? (
          <RsvpReader document={document} />
        ) : (
          <div className="rounded-lg border border-dashed border-rs-line bg-rs-surface p-10 text-center text-rs-muted">
            {error ?? "読み込み中です。"}
          </div>
        )}
      </div>
    </main>
  );
}
