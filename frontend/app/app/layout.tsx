"use client";

import Link from "next/link";

const navItems = [
  { href: "/app", label: "Reader" },
  { href: "/app/new", label: "New" },
  { href: "/app/documents", label: "Documents" },
  { href: "/app/account", label: "Account" },
  { href: "/app/billing", label: "Billing" }
];

export default function AppLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-rs-ink text-rs-text">
      <header className="border-b border-rs-line bg-rs-shell/95">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <Link href="/app" className="font-bold tracking-tight">
            Reading Shower
          </Link>
          <nav className="hidden items-center gap-1 rounded-full border border-rs-line bg-rs-surface p-1 md:flex">
            {navItems.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="rounded-full px-4 py-2 text-sm text-rs-muted hover:bg-rs-raised hover:text-rs-text"
              >
                {item.label}
              </Link>
            ))}
          </nav>
          <div className="flex items-center gap-3">
            <span className="hidden max-w-48 truncate text-sm text-rs-muted sm:inline">Local dev</span>
            <span className="rounded-full border border-rs-line px-3 py-1 text-sm text-rs-muted">Local</span>
          </div>
        </div>
      </header>
      {children}
    </div>
  );
}
