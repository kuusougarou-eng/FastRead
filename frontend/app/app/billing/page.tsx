import { BillingActions } from "./BillingActions";

const plans = [
  { name: "Free", docs: "月30文書", chars: "月300,000文字", cta: "無料で試す" },
  { name: "Pro", docs: "月300文書", chars: "月3,000,000文字", cta: "Proにアップグレード" }
];

export default function BillingPage() {
  return (
    <main className="min-h-screen px-6 py-10">
      <div className="mx-auto max-w-5xl">
        <p className="text-sm uppercase tracking-[0.3em] text-rs-amber">Pricing</p>
        <h1 className="mt-2 text-4xl font-bold">未読量に合わせて選ぶ</h1>
        <div className="mt-8 grid gap-6 md:grid-cols-2">
          {plans.map((plan) => (
            <article key={plan.name} className="rounded-lg border border-rs-line bg-rs-surface p-8">
              <h2 className="text-2xl font-bold">{plan.name}</h2>
              <p className="mt-4 text-rs-muted">{plan.docs}</p>
              <p className="mt-2 text-rs-muted">{plan.chars}</p>
              <button className="mt-6 rounded-full bg-rs-amber px-5 py-3 font-semibold text-rs-ink hover:bg-rs-text">{plan.cta}</button>
            </article>
          ))}
        </div>
        <BillingActions />
      </div>
    </main>
  );
}
