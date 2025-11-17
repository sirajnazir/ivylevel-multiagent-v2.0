import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "IvyLevel Platform v1.0",
  description: "Multi-Agent College Coaching Platform",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.Node;
}>) {
  return (
    <html lang="en">
      <body className="antialiased">
        {children}
      </body>
    </html>
  );
}
