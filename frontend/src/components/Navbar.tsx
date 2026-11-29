"use client";

import React, { useState } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import {
  Compass,
  GitCompare,
  Radar,
  Zap,
  Activity,
  Menu,
  X,
  Search,
  UserRound,
} from "lucide-react";
import { DiagnosticsDrawer } from "./DiagnosticsDrawer";

export function Navbar() {
  const pathname = usePathname();
  const router = useRouter();
  const [diagnosticsOpen, setDiagnosticsOpen] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navLinks = [
    { label: "Explore", href: "/", icon: Compass },
    { label: "Compare", href: "/compare/latest", icon: GitCompare },
    { label: "Demand Radar", href: "/pulse", icon: Radar },
    { label: "Tanu Bridge", href: "/actions", icon: Zap },
    { label: "Profile", href: "/profile", icon: UserRound },
  ];

  const handleStartSearching = () => {
    if (pathname === "/") {
      const searchInput = document.getElementById("moolya-main-search") as HTMLInputElement;
      if (searchInput) {
        searchInput.focus();
        searchInput.scrollIntoView({ behavior: "smooth", block: "center" });
      }
    } else {
      router.push("/#search");
    }
  };

  return (
    <>
      <div className="sticky top-4 z-40 w-full px-4 sm:px-6">
        <header className="max-w-[1180px] mx-auto bg-white/95 backdrop-blur-md border border-moolya-border rounded-full shadow-nav-capsule px-4 sm:px-6 h-16 flex items-center justify-between transition-all">
          {/* Left: Distinctive Moolya Brand Wordmark */}
          <Link href="/" className="flex items-center space-x-2.5 group shrink-0">
            {/* Custom geometric Moolya glyph */}
            <div className="w-8 h-8 rounded-full bg-gradient-to-tr from-moolya-purple to-moolya-purple-deep flex items-center justify-center shadow-xs group-hover:scale-105 transition-transform">
              <svg
                viewBox="0 0 24 24"
                fill="none"
                xmlns="http://www.w3.org/2000/svg"
                className="w-4 h-4 text-white"
              >
                <path
                  d="M4 18V8L9.5 14.5L14.5 9L19.5 15.5V18"
                  stroke="currentColor"
                  strokeWidth="2.4"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
                <circle cx="14.5" cy="6" r="1.8" fill="currentColor" />
              </svg>
            </div>
            <div className="flex flex-col">
              <span className="font-bold text-base tracking-tight text-moolya-text flex items-center">
                Moolya<span className="text-moolya-purple ml-0.5 font-extrabold">AI</span>
              </span>
            </div>
          </Link>

          {/* Center: Desktop Navigation Links */}
          <nav className="hidden md:flex items-center space-x-1 lg:space-x-2">
            {navLinks.map((item) => {
              const isActive =
                item.href === "/"
                  ? pathname === "/"
                  : pathname?.startsWith(item.href.replace("/latest", ""));

              return (
                <Link
                  key={item.label}
                  href={item.href}
                  className={`px-3.5 py-1.5 rounded-full text-xs font-semibold transition-all ${
                    isActive
                      ? "bg-moolya-lavender text-moolya-purple"
                      : "text-moolya-muted hover:text-moolya-text hover:bg-moolya-lavender/40"
                  }`}
                >
                  {item.label}
                </Link>
              );
            })}
          </nav>

          {/* Right: Telemetry & Start Searching CTA */}
          <div className="hidden sm:flex items-center space-x-2.5 shrink-0">
            <button
              onClick={() => setDiagnosticsOpen(true)}
              className="p-2 rounded-full text-moolya-muted hover:text-moolya-purple hover:bg-moolya-lavender/50 transition border border-transparent hover:border-moolya-border"
              title="System Telemetry & Health"
            >
              <Activity className="w-4 h-4 text-emerald-500" />
            </button>

            <button
              onClick={handleStartSearching}
              className="px-5 py-2 rounded-full bg-moolya-purple hover:bg-moolya-purple-hover text-white text-xs font-bold tracking-tight shadow-sm transition hover:shadow-moolya-sm flex items-center space-x-1.5"
            >
              <Search className="w-3.5 h-3.5" />
              <span>Start Searching</span>
            </button>
          </div>

          {/* Mobile Hamburger Button */}
          <div className="flex items-center sm:hidden space-x-1">
            <button
              onClick={() => setDiagnosticsOpen(true)}
              className="p-1.5 rounded-full text-moolya-muted hover:text-moolya-purple"
            >
              <Activity className="w-4 h-4 text-emerald-500" />
            </button>
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="p-2 rounded-full text-moolya-text hover:bg-moolya-lavender/50"
            >
              {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </header>

        {/* Mobile Dropdown Menu */}
        {mobileMenuOpen && (
          <div className="sm:hidden mt-2 max-w-[1180px] mx-auto bg-white rounded-2xl border border-moolya-border p-3 shadow-nav-capsule space-y-1">
            {navLinks.map((item) => (
              <Link
                key={item.label}
                href={item.href}
                onClick={() => setMobileMenuOpen(false)}
                className="flex items-center space-x-2.5 px-3 py-2 rounded-xl text-xs font-semibold text-moolya-text hover:bg-moolya-lavender/50"
              >
                <item.icon className="w-4 h-4 text-moolya-purple" />
                <span>{item.label}</span>
              </Link>
            ))}
            <div className="pt-2 border-t border-moolya-border">
              <button
                onClick={() => {
                  setMobileMenuOpen(false);
                  handleStartSearching();
                }}
                className="w-full py-2.5 rounded-xl bg-moolya-purple text-white text-xs font-bold tracking-tight text-center"
              >
                Start Searching
              </button>
            </div>
          </div>
        )}
      </div>

      <DiagnosticsDrawer
        isOpen={diagnosticsOpen}
        onClose={() => setDiagnosticsOpen(false)}
      />
    </>
  );
}
