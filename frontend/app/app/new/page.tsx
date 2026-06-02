import { NewDocumentForm } from "./NewDocumentForm";

export default function NewDocumentPage() {
  return (
    <main className="px-6 py-10">
      <div className="mx-auto max-w-4xl">
        <p className="text-sm uppercase tracking-[0.3em] text-rs-amber">Document Intake</p>
        <h1 className="mt-2 text-4xl font-bold">文書を投入する</h1>
        <p className="mt-4 text-rs-muted">URL / Text / Markdownを同期処理でRSVPストリームに変換します。</p>
        <NewDocumentForm />
      </div>
    </main>
  );
}
