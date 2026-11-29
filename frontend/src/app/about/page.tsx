"use client";

import React from "react";
import Link from "next/link";
import {
  Sparkles,
  ShieldCheck,
  Search,
  Radio,
  BarChart3,
  Zap,
  ArrowRight,
  Globe2,
  Cpu,
} from "lucide-react";

export default function AboutPage() {
  return (
    <div className="max-w-4xl mx-auto space-y-12 pb-20">
      {/* Hero */}
      <div className="text-center space-y-4 pt-6">
        <div className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-moolya-lavender border border-moolya-border text-moolya-purple text-[11px] font-extrabold uppercase tracking-wider">
          <Sparkles className="w-3.5 h-3.5" />
          <span>Product Architecture & Principles</span>
        </div>
        <h1 className="text-3xl sm:text-5xl font-extrabold tracking-tight text-moolya-text">
          "Buy for value, not just price."
        </h1>
        <p className="text-sm sm:text-base text-moolya-muted font-medium max-w-xl mx-auto">
          Moolya AI is an India-first multilingual shopping intelligence platform. We evaluate products across verified marketplaces to help shoppers make genuinely informed purchasing decisions.
        </p>
      </div>

      {/* Non-Custodial Core Principle */}
      <div className="p-6 sm:p-7 rounded-card-lg bg-white border border-moolya-border shadow-moolya-card space-y-3">
        <h2 className="text-base font-extrabold text-moolya-text flex items-center space-x-2">
          <ShieldCheck className="w-5 h-5 text-moolya-purple" />
          <span>Independent Shopping Intelligence (Non-Custodial Architecture)</span>
        </h2>
        <p className="text-xs sm:text-sm text-moolya-muted leading-relaxed font-medium">
          Moolya AI is <strong>not</strong> an e-commerce marketplace and does <strong>not</strong> own product inventory, warehousing, payment processing, or order fulfillment. Customers complete all purchases directly on original merchant platforms (Amazon, Flipkart, Google Shopping partners).
        </p>
        <p className="text-xs text-moolya-muted leading-relaxed">
          Outbound links are securely validated through our redirect service to prevent phishing and maintain proper referral attribution, respecting provider terms of service.
        </p>
      </div>

      {/* Architecture Blocks */}
      <div className="space-y-6">
        <h2 className="text-xl font-extrabold text-moolya-text tracking-tight">
          Platform Technology Stack
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {/* Gemini AI */}
          <div className="p-6 rounded-card bg-white border border-moolya-border shadow-moolya-card space-y-2">
            <div className="w-9 h-9 rounded-2xl bg-moolya-lavender text-moolya-purple flex items-center justify-center">
              <Cpu className="w-5 h-5" />
            </div>
            <h3 className="font-extrabold text-moolya-text text-sm">Gemini 2.5 Flash Intent Engine</h3>
            <p className="text-xs text-moolya-muted leading-relaxed font-medium">
              Extracts structured shopping intent from Indian multilingual queries (Hindi, Hinglish, English) without inventing hallucinated preferences.
            </p>
          </div>

          {/* Gnani Voice */}
          <div className="p-6 rounded-card bg-white border border-moolya-border shadow-moolya-card space-y-2">
            <div className="w-9 h-9 rounded-2xl bg-moolya-lavender text-moolya-purple flex items-center justify-center">
              <Radio className="w-5 h-5" />
            </div>
            <h3 className="font-extrabold text-moolya-text text-sm">Gnani Voice Services</h3>
            <p className="text-xs text-moolya-muted leading-relaxed font-medium">
              Voice-first commerce powered by Gnani Prisma v3.0 Speech-to-Text and Timbre v3.0 Text-to-Speech (Shivani voice), delivering natural Indian-accented verbal verdicts.
            </p>
          </div>

          {/* Marketplace Connectors */}
          <div className="p-6 rounded-card bg-white border border-moolya-border shadow-moolya-card space-y-2">
            <div className="w-9 h-9 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <Globe2 className="w-5 h-5" />
            </div>
            <h3 className="font-extrabold text-moolya-text text-sm">Marketplace Provider Abstraction</h3>
            <p className="text-xs text-moolya-muted leading-relaxed font-medium">
              Resilient aggregator architecture with circuit breakers and fallback tiers: Google Shopping (SerpApi), Amazon Creators API, and Flipkart Affiliate API. Zero scraping.
            </p>
          </div>

          {/* Pulse & Tanu */}
          <div className="p-6 rounded-card bg-white border border-moolya-border shadow-moolya-card space-y-2">
            <div className="w-9 h-9 rounded-2xl bg-violet-50 text-violet-600 flex items-center justify-center">
              <BarChart3 className="w-5 h-5" />
            </div>
            <h3 className="font-extrabold text-moolya-text text-sm">Moolya Pulse & Tanu Actions</h3>
            <p className="text-xs text-moolya-muted leading-relaxed font-medium">
              Turns unmet buyer demand into actionable commercial briefs for KartAI's Tanu seller agent. Anonymizes customer intent into Demand Radar clusters for market supply intelligence.
            </p>
          </div>
        </div>
      </div>

      {/* CTA */}
      <div className="p-8 rounded-card-lg bg-moolya-text text-white text-center space-y-4 shadow-moolya-card">
        <h3 className="text-xl sm:text-2xl font-extrabold">Experience Moolya AI in Action</h3>
        <p className="text-xs sm:text-sm text-moolya-muted max-w-lg mx-auto">
          Start with a natural language query in Hindi or English, and see how Moolya compares offers across stores.
        </p>
        <Link
          href="/"
          className="inline-flex items-center space-x-2 px-6 py-2.5 rounded-full bg-moolya-purple hover:bg-moolya-purple-hover text-white font-bold text-xs transition"
        >
          <span>Launch Moolya Explore</span>
          <ArrowRight className="w-3.5 h-3.5" />
        </Link>
      </div>
    </div>
  );
}
