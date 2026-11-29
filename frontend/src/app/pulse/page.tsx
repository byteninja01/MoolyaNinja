"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Radar,
  ArrowRight,
  ShieldCheck,
  AlertCircle,
  Users,
  Target,
  Sparkles,
  PieChart,
  TrendingUp,
} from "lucide-react";
import { api } from "@/lib/api";
import { PulseOverviewResponse, DemandRadarInsight } from "@/types/api";

export default function PulsePage() {
  const router = useRouter();
  const [context, setContext] = useState<"context_a" | "context_b">("context_a");
  const [data, setData] = useState<PulseOverviewResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [generatingId, setGeneratingId] = useState<string | null>(null);

  useEffect(() => {
    fetchPulseData(context);
  }, [context]);

  const fetchPulseData = async (ctx: "context_a" | "context_b") => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getPulseOverview(ctx);
      setData(res);
    } catch (e: any) {
      setError(e.message || "Failed to load Pulse data.");
    } finally {
      setLoading(false);
    }
  };

  const handleCreateActionBrief = async (insightId: string) => {
    setGeneratingId(insightId);
    try {
      await api.generateActionFromInsight(insightId);
      router.push("/actions");
    } catch (e: any) {
      alert("Error generating action brief: " + e.message);
    } finally {
      setGeneratingId(null);
    }
  };

  return (
    <div className="space-y-8 pb-20">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-moolya-border pb-5">
        <div>
          <div className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-moolya-lavender border border-moolya-border text-moolya-purple text-[11px] font-extrabold uppercase tracking-wider mb-1.5">
            <Radar className="w-3.5 h-3.5" />
            <span>Buyer Intent & Market Demand Intelligence</span>
          </div>
          <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-moolya-text">
            Moolya Pulse™ Demand Radar
          </h1>
          <p className="text-xs sm:text-sm text-moolya-muted mt-1 font-medium">
            Aggregated, privacy-safe demand signals derived directly from real shopper intent and unmet market criteria.
          </p>
        </div>

        {/* Demo Data Indicator */}
        {data && (
          <div className="flex items-center space-x-2 text-xs self-start sm:self-center">
            <span
              className={`px-3.5 py-1.5 rounded-full font-bold text-[11px] border ${
                data.data_nature === "real_database"
                  ? "bg-emerald-50 text-emerald-800 border-emerald-300"
                  : "bg-moolya-lavender text-moolya-purple border-moolya-border"
              }`}
            >
              {data.data_nature === "real_database" ? "LIVE DATABASE AGGREGATION" : "DEMO DATA · AUTHORISED SAMPLE"}
            </span>
          </div>
        )}
      </div>

      {/* Context Selection (Strict Separation) */}
      <div className="flex space-x-2 border-b border-moolya-border pb-1">
        <button
          onClick={() => setContext("context_a")}
          className={`pb-3 px-4 text-xs font-bold transition flex items-center space-x-2 border-b-2 -mb-1 ${
            context === "context_a"
              ? "border-moolya-purple text-moolya-purple"
              : "border-transparent text-moolya-muted hover:text-moolya-text"
          }`}
        >
          <Users className="w-4 h-4" />
          <span>Context A: Aggregated Shopper Intent</span>
        </button>

        <button
          onClick={() => setContext("context_b")}
          className={`pb-3 px-4 text-xs font-bold transition flex items-center space-x-2 border-b-2 -mb-1 ${
            context === "context_b"
              ? "border-moolya-purple text-moolya-purple"
              : "border-transparent text-moolya-muted hover:text-moolya-text"
          }`}
        >
          <Target className="w-4 h-4" />
          <span>Context B: Connected Storefront Intelligence</span>
        </button>
      </div>

      {loading ? (
        <div className="py-24 text-center space-y-4">
          <div className="w-10 h-10 border-3 border-moolya-purple border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-xs text-moolya-muted font-medium">Aggregating demand clusters and price signals...</p>
        </div>
      ) : error || !data ? (
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-800 rounded-2xl text-xs font-semibold">
          {error || "Failed to load Pulse."}
        </div>
      ) : (
        <div className="space-y-8">
          {/* Small Metric Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-5">
            <div className="p-6 rounded-card bg-white border border-moolya-border shadow-moolya-card space-y-2">
              <span className="text-[11px] font-bold text-moolya-muted uppercase tracking-wider">
                Shopping Requests
              </span>
              <div className="text-3xl font-extrabold text-moolya-text">
                {data.total_requests.toLocaleString("en-IN")}
              </div>
              <p className="text-xs text-moolya-muted">
                Processed natural language queries
              </p>
            </div>

            <div className="p-6 rounded-card bg-white border border-moolya-border shadow-moolya-card space-y-2">
              <span className="text-[11px] font-bold text-moolya-muted uppercase tracking-wider">
                Unmatched Requirements
              </span>
              <div className="text-3xl font-extrabold text-moolya-purple">
                {data.unmatched_requests.toLocaleString("en-IN")}
              </div>
              <p className="text-xs text-moolya-muted">
                {data.unmatched_rate_pct}% of buyers could not find their exact spec fit
              </p>
            </div>

            <div className="p-6 rounded-card bg-white border border-moolya-border shadow-moolya-card space-y-2">
              <span className="text-[11px] font-bold text-moolya-muted uppercase tracking-wider">
                Privacy Guarantee
              </span>
              <div className="text-base font-extrabold text-emerald-700 flex items-center pt-1">
                <ShieldCheck className="w-5 h-5 mr-1.5 text-emerald-600" />
                100% Anonymized
              </div>
              <p className="text-xs text-moolya-muted">
                Zero PII stored. Only aggregated product vectors and budget buckets.
              </p>
            </div>
          </div>

          {/* Demand Radar Section */}
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-extrabold text-moolya-text tracking-tight flex items-center space-x-2">
                  <Radar className="w-5 h-5 text-moolya-purple" />
                  <span>Demand Radar™: Clustered Market Gaps</span>
                </h2>
                <p className="text-xs text-moolya-muted font-medium">
                  Identified patterns where customer willingness-to-pay exists but current retailer listings fall short.
                </p>
              </div>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
              {data.recent_radar_insights.map((insight: DemandRadarInsight) => (
                <div
                  key={insight.id}
                  className="bg-white rounded-card border border-moolya-border p-6 shadow-moolya-card hover:shadow-moolya-hover transition flex flex-col justify-between space-y-4"
                >
                  <div className="space-y-3">
                    <div className="flex items-center justify-between text-xs">
                      <span className="px-2.5 py-0.5 rounded-full font-extrabold text-[10px] uppercase bg-moolya-lavender text-moolya-purple border border-moolya-border">
                        {insight.category}
                      </span>
                      <span className="text-[11px] font-bold text-moolya-muted">
                        {insight.anonymized_requests_count} shopper queries
                      </span>
                    </div>

                    <h3 className="font-extrabold text-moolya-text text-sm leading-snug">
                      {insight.cluster_name}
                    </h3>

                    <p className="text-xs text-moolya-muted line-clamp-3 leading-relaxed">
                      {insight.unmet_need_summary}
                    </p>

                    <div className="pt-2 border-t border-moolya-border/60 text-xs space-y-1.5">
                      <div className="flex justify-between">
                        <span className="text-moolya-muted">Budget Sweet Spot:</span>
                        <span className="font-bold text-moolya-text">{insight.budget_sweet_spot_inr}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-moolya-muted">Action Type:</span>
                        <span className="font-bold text-moolya-purple line-clamp-2">
                          {insight.suggested_action_type}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="pt-3 border-t border-moolya-border/60 flex items-center justify-between gap-2">
                    <Link
                      href={`/pulse/insights/${insight.id}`}
                      className="text-xs font-bold text-moolya-muted hover:text-moolya-purple flex items-center"
                    >
                      <span>Deep Dive</span>
                      <ArrowRight className="w-3.5 h-3.5 ml-1" />
                    </Link>

                    <button
                      onClick={() => handleCreateActionBrief(insight.id)}
                      disabled={generatingId === insight.id}
                      className="px-4 py-1.5 rounded-full bg-moolya-purple hover:bg-moolya-purple-hover text-white font-bold text-xs transition flex items-center space-x-1 shadow-xs"
                    >
                      <Sparkles className="w-3.5 h-3.5" />
                      <span>{generatingId === insight.id ? "Drafting..." : "Turn into Action"}</span>
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Aggregate Breakdowns */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Category Demand Share */}
            <div className="bg-white rounded-card border border-moolya-border p-6 shadow-moolya-card space-y-3">
              <h3 className="text-sm font-extrabold text-moolya-text flex items-center space-x-2">
                <PieChart className="w-4 h-4 text-moolya-purple" />
                <span>Demand by Category</span>
              </h3>
              <div className="space-y-3">
                {data.categories_demand.map((c, i) => (
                  <div key={i} className="space-y-1">
                    <div className="flex justify-between text-xs">
                      <span className="font-bold text-moolya-text capitalize">{c.category}</span>
                      <span className="text-moolya-muted font-semibold">
                        {c.count} ({c.share_pct}%)
                      </span>
                    </div>
                    <div className="w-full h-2 rounded-full bg-moolya-bg border border-moolya-border overflow-hidden">
                      <div
                        className="h-full bg-moolya-purple rounded-full"
                        style={{ width: `${c.share_pct}%` }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Buyer Objections & Reasons */}
            <div className="bg-white rounded-card border border-moolya-border p-6 shadow-moolya-card space-y-3">
              <h3 className="text-sm font-extrabold text-moolya-text flex items-center space-x-2">
                <AlertCircle className="w-4 h-4 text-moolya-purple" />
                <span>Top Buyer Objections & Drop-offs</span>
              </h3>
              <div className="space-y-2">
                {data.buyer_objection_trends.map((obj, i) => (
                  <div
                    key={i}
                    className="p-3 rounded-xl bg-moolya-bg border border-moolya-border flex items-center justify-between text-xs"
                  >
                    <span className="font-medium text-moolya-text">{obj.objection}</span>
                    <span className="px-2.5 py-0.5 rounded-full bg-moolya-lavender text-moolya-purple font-extrabold text-[10px]">
                      {obj.frequency} cases
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
