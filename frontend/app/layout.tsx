import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Movie Mind",
  description: "Movie discovery and recommendation dashboard"
};

export default function RootLayout({
  children
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
