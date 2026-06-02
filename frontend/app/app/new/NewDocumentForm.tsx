"use client";

import { useState } from "react";
import Link from "next/link";
import { RsvpReader } from "../../../components/RsvpReader";
import type { RSVPDocument } from "../../../lib/mock-rsvp";

type SourceType = "url" | "text" | "markdown";

export function NewDocumentForm() {
  const [sourceType, setSourceType] = useState<SourceType>("text");
  const [title, setTitle] = useState("");
  const [body, setBody] = useState("");
  const [document, setDocument] = useState<RSVPDocument | null>(null);
  const [documentId, setDocumentId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  async function submitDocument() {
    setError(null);
    setIsSubmitting(true);
    const token = await getClerkToken();
    const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";
    const payload =
      sourceType === "url"
        ? { source_type: sourceType, title, url: body }
        : sourceType === "markdown"
        ? { source_type: sourceType, title, markdown: body }
        : { source_type: sourceType, title, text: body };

    try {
      const response = await fetch(`${apiBaseUrl}/api/documents`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          ...(token
            ? { Authorization: `Bearer ${token}` }
            : {
                "X-Clerk-User-Id": "dev_user_reading_shower",
                "X-User-Email": "dev@reading-shower.local"
              })
        },
        body: JSON.stringify(payload)
      });
      const data = await readJsonResponse(response);
      if (!response.ok) {
        setError(readErrorMessage(data) || "文書の変換に失敗しました。");
        return;
      }
      setDocument(data.rsvp as RSVPDocument);
      setDocumentId(data.document_id as string);
    } catch {
      setError(`APIに接続できません。FastAPIが ${apiBaseUrl} で起動しているか、CORS_ORIGINSに現在のfrontend URLが含まれているか確認してください。`);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <div className="mt-8 grid gap-6 lg:grid-cols-[0.9fr_1.1fr]">
      <section className="rounded-lg border border-rs-line bg-rs-surface p-6">
        <div className="grid grid-cols-3 gap-2 rounded-lg border border-rs-line bg-rs-shell p-1">
          {(["url", "text", "markdown"] as SourceType[]).map((type) => (
            <button
              key={type}
              type="button"
              onClick={() => setSourceType(type)}
              className={`rounded-md px-4 py-2 text-sm font-semibold capitalize ${
                sourceType === type ? "bg-rs-amber text-rs-ink" : "text-rs-muted hover:bg-rs-raised hover:text-rs-text"
              }`}
            >
              {type}
            </button>
          ))}
        </div>
        <label className="mt-5 block text-sm text-rs-muted" htmlFor="title">
          タイトル
        </label>
        <input
          id="title"
          value={title}
          onChange={(event) => setTitle(event.target.value)}
          className="mt-2 w-full rounded-lg border border-rs-line bg-rs-shell px-4 py-3 text-rs-text outline-none focus:border-rs-amber"
          placeholder="社内研修資料"
        />
        <label className="mt-5 block text-sm text-rs-muted" htmlFor="document-body">
          {sourceType === "url" ? "URL" : "本文"}
        </label>
        {sourceType === "url" ? (
          <input
            id="document-body"
            type="url"
            value={body}
            onChange={(event) => setBody(event.target.value)}
            className="mt-2 w-full rounded-lg border border-rs-line bg-rs-shell px-4 py-3 text-rs-text outline-none focus:border-rs-amber"
            placeholder="https://example.com/article"
          />
        ) : (
          <textarea
            id="document-body"
            value={body}
            onChange={(event) => setBody(event.target.value)}
            className="mt-2 min-h-64 w-full rounded-lg border border-rs-line bg-rs-shell px-4 py-3 text-rs-text outline-none focus:border-rs-amber"
            placeholder={sourceType === "markdown" ? "# 見出し\n\nMarkdown本文を貼り付けます" : "ここにテキストを貼り付けます"}
          />
        )}
        {error ? <p className="mt-4 text-sm text-rs-danger">{error}</p> : null}
        <button
          type="button"
          onClick={submitDocument}
          disabled={isSubmitting || body.trim().length === 0}
          className="mt-5 rounded-full bg-rs-amber px-6 py-3 font-semibold text-rs-ink hover:bg-rs-text disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isSubmitting ? "変換中" : "RSVPへ変換"}
        </button>
      </section>
      <section className="min-w-0">
        {document ? (
          <div className="space-y-4">
            <div className="flex justify-end">
              <Link
                className="rounded-full border border-rs-line px-4 py-2 text-sm text-rs-muted hover:bg-rs-raised hover:text-rs-text"
                href={`/app/reader?id=${documentId}`}
              >
                詳細で開く
              </Link>
            </div>
            <RsvpReader document={document} />
          </div>
        ) : (
          <div className="flex min-h-[420px] items-center justify-center rounded-lg border border-dashed border-rs-line bg-rs-surface p-6 text-center text-rs-muted">
            変換後のストリームがここに表示されます。
          </div>
        )}
      </section>
    </div>
  );
}

async function getClerkToken(): Promise<string | null> {
  const clerk = (window as unknown as { Clerk?: { session?: { getToken: () => Promise<string | null> } } }).Clerk;
  return clerk?.session?.getToken() ?? null;
}

async function readJsonResponse(response: Response): Promise<Record<string, unknown>> {
  const text = await response.text();
  if (!text) {
    return {};
  }
  try {
    return JSON.parse(text) as Record<string, unknown>;
  } catch {
    return { detail: text };
  }
}

function readErrorMessage(data: Record<string, unknown>): string | null {
  const detail = data.detail;
  if (typeof detail === "string") {
    return detail;
  }
  if (detail && typeof detail === "object" && "message" in detail) {
    return String((detail as { message: unknown }).message);
  }
  return null;
}
