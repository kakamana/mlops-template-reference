import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "MLOps Template Reference",
  description: "MLflow + BentoML + canary deploy + rollback.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
