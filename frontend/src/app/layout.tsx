import type { Metadata } from "next";
import { Manrope } from "next/font/google";
import { Navbar } from "@/components/Navbar";
import "./globals.css";

const manrope = Manrope({
  subsets: ["latin"],
  weight: ["300", "400", "500", "600", "700", "800"],
  variable: "--font-manrope",
  display: "swap",
});

export const metadata: Metadata = {
  title: "Moolya AI — India-First Multilingual Shopping Intelligence",
  description: "Find what fits. Know what it's worth. One request. Multiple stores. One smarter buying decision.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className={manrope.variable}>
      <body className={`${manrope.className} min-h-screen flex flex-col bg-moolya-bg text-moolya-text antialiased`}>
        <Navbar />
        <main className="flex-1 max-w-[1180px] w-full mx-auto px-4 sm:px-6 pt-6 sm:pt-8">
          {children}
        </main>
        <footer className="border-t border-moolya-border bg-white py-8 text-xs text-moolya-muted mt-16">
          <div className="max-w-[1180px] mx-auto px-4 sm:px-6 flex flex-col sm:flex-row items-center justify-between gap-3 text-center sm:text-left">
            <div>
              <span className="font-extrabold text-moolya-text">Moolya AI</span> — India-First Multilingual Shopping Intelligence
            </div>
            <div className="text-[11px]">
              Moolya does not own inventory or process checkout. All purchases complete on original merchant platforms.
            </div>
          </div>
        </footer>
      </body>
    </html>
  );
}
