import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Reading Shower",
  description: "AI時代の未読処理ツール。読むべき文書を、浴びる。"
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ja">
      <body>{children}</body>
    </html>
  );
}
