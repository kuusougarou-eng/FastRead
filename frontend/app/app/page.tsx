import Link from "next/link";
import { RsvpReader } from "../../components/RsvpReader";
import { mockRSVPDocument } from "../../lib/mock-rsvp";

export default function DashboardPage() {
  return (
    <main className="min-h-screen px-6 py-10">
      <div className="mx-auto max-w-6xl">
        <div className="mb-8 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.3em] text-rs-amber">Dashboard</p>
            <h1 className="mt-2 text-4xl font-bold">未読を浴びる準備ができました</h1>
          </div>
          <div className="flex gap-3">
            <Link className="rounded-full bg-rs-amber px-5 py-3 font-semibold text-rs-ink hover:bg-rs-text" href="/app/new">
              新規投入
            </Link>
            <Link className="rounded-full border border-rs-line px-5 py-3 text-rs-muted hover:bg-rs-raised hover:text-rs-text" href="/app/documents/demo">
              デモ詳細
            </Link>
          </div>
        </div>
        <RsvpReader document={mockRSVPDocument} />
      </div>
    </main>
  );
}
