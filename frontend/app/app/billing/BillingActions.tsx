"use client";

import { useState } from "react";
import { getApiBaseUrl } from "../../../lib/config";

async function getClerkToken(): Promise<string | null> {
  const clerk = (window as unknown as { Clerk?: { session?: { getToken: () => Promise<string | null> } } }).Clerk;
  return clerk?.session?.getToken() ?? null;
}

async function postBilling(path: string, body?: Record<string, unknown>) {
  const token = await getClerkToken();
  const response = await fetch(`${getApiBaseUrl()}${path}`, {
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
    body: body ? JSON.stringify(body) : undefined
  });
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(typeof payload.detail === "string" ? payload.detail : "Billing request failed");
  }
  return payload as { url: string };
}

export function BillingActions() {
  const [error, setError] = useState<string | null>(null);
  const [loadingAction, setLoadingAction] = useState<"checkout" | "portal" | null>(null);

  async function redirectToCheckout() {
    setError(null);
    setLoadingAction("checkout");
    try {
      const session = await postBilling("/api/billing/checkout", { plan: "pro" });
      window.location.href = session.url;
    } catch (error) {
      setError(error instanceof Error ? error.message : "Checkoutを開始できませんでした。");
    } finally {
      setLoadingAction(null);
    }
  }

  async function redirectToPortal() {
    setError(null);
    setLoadingAction("portal");
    try {
      const session = await postBilling("/api/billing/portal");
      window.location.href = session.url;
    } catch (error) {
      setError(error instanceof Error ? error.message : "Billing Portalを開始できませんでした。");
    } finally {
      setLoadingAction(null);
    }
  }

  return (
    <div className="mt-8 rounded-lg border border-rs-line bg-rs-surface p-6">
      <div className="flex flex-wrap gap-3">
        <button
          type="button"
          onClick={redirectToCheckout}
          disabled={loadingAction !== null}
          className="rounded-full bg-rs-amber px-5 py-3 font-semibold text-rs-ink hover:bg-rs-text disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loadingAction === "checkout" ? "Checkout準備中" : "Proにアップグレード"}
        </button>
        <button
          type="button"
          onClick={redirectToPortal}
          disabled={loadingAction !== null}
          className="rounded-full border border-rs-line px-5 py-3 font-semibold text-rs-muted hover:bg-rs-raised disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loadingAction === "portal" ? "Portal準備中" : "Billing Portal"}
        </button>
      </div>
      {error ? <p className="mt-4 text-sm text-rs-danger">{error}</p> : null}
    </div>
  );
}
