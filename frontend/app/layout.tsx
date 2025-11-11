import type { Metadata } from "next";
import { StudentProviderWrapper, WebSocketProvider } from "@/lib/context";
import { AuthProvider } from "@/lib/auth/AuthContext";
import { Footer } from "@/components/shared";
import "./globals.css";

export const metadata: Metadata = {
  title: "IvyLevel - Multi-Agent College Coaching Platform",
  description: "AI-powered college admissions coaching with specialized multi-agent system",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="smooth-scroll">
      <body className="antialiased">
        <AuthProvider>
          <WebSocketProvider>
            <StudentProviderWrapper>
              <div className="flex flex-col min-h-screen">
                <main className="flex-1">
                  {children}
                </main>
                <Footer />
              </div>
            </StudentProviderWrapper>
          </WebSocketProvider>
        </AuthProvider>
      </body>
    </html>
  );
}
