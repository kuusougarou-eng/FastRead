import Link from "next/link";

export default function SignInPage() {
  return (
    <main className="flex min-h-screen items-center justify-center px-6 py-10 text-center">
      <div>
        <p className="text-sm uppercase tracking-[0.3em] text-rs-amber">Local Dev</p>
        <h1 className="mt-3 text-3xl font-bold">Reading Shower</h1>
        <p className="mt-4 max-w-xl text-rs-muted">
          Azureデモではローカル開発ユーザーとしてAPIへ接続します。Clerkキーを設定すると認証画面へ差し替えられます。
        </p>
        <Link className="mt-6 inline-flex rounded-full bg-rs-amber px-6 py-3 font-semibold text-rs-ink" href="/app">
          アプリを開く
        </Link>
      </div>
    </main>
  );
}
