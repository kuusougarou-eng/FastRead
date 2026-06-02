"use client";

import { useEffect, useMemo, useState } from "react";
import { clientApiFetch } from "../../../lib/client-api";

type Account = {
  id: string;
  clerk_user_id: string;
  email: string;
  plan: string;
  subscription_status: string;
  monthly_doc_limit: number;
  monthly_chars_limit: number;
  monthly_chars_used: number;
};

type Usage = {
  monthly_chars_limit: number;
  monthly_chars_used: number;
  monthly_doc_limit: number;
  monthly_docs_used: number;
  single_doc_char_limit: number;
};

export default function AccountPage() {
  const [account, setAccount] = useState<Account | null>(null);
  const [usage, setUsage] = useState<Usage | null>(null);

  useEffect(() => {
    clientApiFetch("/api/account/me")
      .then((response) => (response.ok ? response.json() : null))
      .then((payload) => setAccount(payload as Account | null))
      .catch(() => setAccount(null));
    clientApiFetch("/api/usage")
      .then((response) => (response.ok ? response.json() : null))
      .then((payload) => setUsage(payload as Usage | null))
      .catch(() => setUsage(null));
  }, []);

  const charsLimit = usage?.monthly_chars_limit ?? account?.monthly_chars_limit ?? 300000;
  const charsUsed = usage?.monthly_chars_used ?? account?.monthly_chars_used ?? 0;
  const usedPercent = useMemo(() => Math.min(100, Math.round((charsUsed / charsLimit) * 100)), [charsLimit, charsUsed]);

  return (
    <main className="px-6 py-10">
      <div className="mx-auto max-w-5xl">
        <p className="text-sm uppercase tracking-[0.3em] text-rs-amber">Account</p>
        <h1 className="mt-2 text-4xl font-bold">利用状況とアカウント</h1>
        <div className="mt-8 grid gap-5 md:grid-cols-[1fr_1fr]">
          <section className="rounded-lg border border-rs-line bg-rs-surface p-6">
            <p className="text-sm text-rs-muted">Signed in as</p>
            <p className="mt-2 text-xl font-semibold">{account?.email ?? "Local dev user"}</p>
            <p className="mt-4 text-sm text-rs-dim">Clerk ID</p>
            <p className="mt-1 break-all font-mono text-sm text-rs-muted">{account?.clerk_user_id ?? "dev_user_reading_shower"}</p>
          </section>
          <section className="rounded-lg border border-rs-line bg-rs-surface p-6">
            <p className="text-sm text-rs-muted">Plan</p>
            <div className="mt-2 flex items-end justify-between gap-4">
              <p className="text-3xl font-bold capitalize">{account?.plan ?? "free"}</p>
              <span className="rounded-full border border-rs-amber/40 bg-rs-amber/10 px-3 py-1 text-sm text-rs-text">
                {account?.subscription_status ?? "inactive"}
              </span>
            </div>
            <div className="mt-6 h-2 rounded-full bg-rs-raised">
              <div className="h-2 rounded-full bg-rs-amber" style={{ width: `${usedPercent}%` }} />
            </div>
            <p className="mt-3 text-sm text-rs-muted">
              {charsUsed.toLocaleString()} / {charsLimit.toLocaleString()} chars this month
            </p>
            <p className="mt-1 text-sm text-rs-dim">
              {usage?.monthly_docs_used ?? 0} / {usage?.monthly_doc_limit ?? account?.monthly_doc_limit ?? 30} docs
            </p>
          </section>
        </div>
        <section className="mt-5 rounded-lg border border-rs-line bg-rs-surface p-6">
          <p className="text-sm text-rs-muted">API account status</p>
          {account ? (
            <div className="mt-4 grid gap-3 text-sm md:grid-cols-3">
              <div>
                <p className="text-rs-dim">API user</p>
                <p className="mt-1 break-all font-mono text-rs-muted">{account.id}</p>
              </div>
              <div>
                <p className="text-rs-dim">Document limit</p>
                <p className="mt-1 text-rs-muted">{account.monthly_doc_limit.toLocaleString()} / month</p>
              </div>
              <div>
                <p className="text-rs-dim">Single document limit</p>
                <p className="mt-1 text-rs-muted">{(usage?.single_doc_char_limit ?? 10000).toLocaleString()} chars</p>
              </div>
            </div>
          ) : (
            <p className="mt-4 text-sm text-rs-danger">APIに接続できません。API URLとCORS設定を確認してください。</p>
          )}
        </section>
      </div>
    </main>
  );
}
