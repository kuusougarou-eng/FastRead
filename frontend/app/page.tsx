import Link from "next/link";

export default function LandingPage() {
  return (
    <main className="min-h-screen bg-[radial-gradient(circle_at_top,#3A2A12,transparent_32%),#080A0C] px-6 py-10 text-rs-text">
      <nav className="mx-auto flex max-w-6xl items-center justify-between">
        <span className="text-xl font-bold tracking-tight">Reading Shower</span>
        <div className="flex items-center gap-3">
          <Link className="rounded-full border border-rs-line px-4 py-2 text-rs-muted hover:bg-rs-raised hover:text-rs-text" href="/sign-in">
            ログイン
          </Link>
          <Link className="rounded-full bg-rs-amber px-4 py-2 font-semibold text-rs-ink hover:bg-rs-text" href="/app">
            アプリを開く
          </Link>
        </div>
      </nav>
      <section className="mx-auto grid max-w-6xl gap-10 py-24 md:grid-cols-[1.1fr_0.9fr] md:items-center">
        <div>
          <p className="mb-4 text-sm uppercase tracking-[0.35em] text-rs-amber">Reading Compression Pipeline</p>
          <h1 className="text-5xl font-black leading-tight md:text-7xl">
            AI時代の
            <br />未読処理ツール。
          </h1>
          <p className="mt-6 text-3xl font-semibold text-rs-page">読むべき文書を、浴びる。</p>
          <p className="mt-6 max-w-2xl text-lg leading-8 text-rs-muted">
            社内資料、報告書、長文記事、ニュース、研修資料。深く読む必要はない。でも、未読のままにはできない。
            Reading Shower は、大量の文書を短時間で一巡するための高速リーディングツールです。
          </p>
          <div className="mt-8 flex flex-wrap gap-4">
            <Link className="rounded-full bg-rs-amber px-6 py-3 font-semibold text-rs-ink hover:bg-rs-text" href="/app/new">
              無料で試す
            </Link>
            <Link className="rounded-full border border-rs-line px-6 py-3 font-semibold text-rs-muted hover:bg-rs-raised hover:text-rs-text" href="/app/billing">
              Proにアップグレード
            </Link>
          </div>
        </div>
        <div className="rounded-lg border border-rs-line bg-rs-surface p-6 shadow-2xl shadow-black/30">
          <div className="rounded-lg border border-rs-pageLine bg-rs-page p-8 text-center text-rs-ink">
            <p className="text-sm text-rs-dim">現在のセグメント</p>
            <p className="my-16 text-5xl font-bold">未読から接触済みへ</p>
            <div className="h-2 rounded-full bg-rs-pageLine">
              <div className="h-2 w-2/3 rounded-full bg-rs-amber" />
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
