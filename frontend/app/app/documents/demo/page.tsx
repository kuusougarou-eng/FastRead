import { RsvpReader } from "../../../../components/RsvpReader";
import { mockRSVPDocument } from "../../../../lib/mock-rsvp";

export default function DemoDocumentPage() {
  return (
    <main className="min-h-screen px-6 py-10">
      <div className="mx-auto max-w-6xl">
        <p className="text-sm uppercase tracking-[0.3em] text-rs-amber">Document Detail</p>
        <h1 className="mt-2 mb-8 text-4xl font-bold">{mockRSVPDocument.title}</h1>
        <RsvpReader document={mockRSVPDocument} />
      </div>
    </main>
  );
}
