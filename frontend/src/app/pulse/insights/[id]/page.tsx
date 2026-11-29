"use client";

import React, { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  Radar,
  Sparkles,
  ShieldCheck,
  Target,
  FileText,
  AlertCircle,
} from "lucide-react";
import { api } from "@/lib/api";
import { DemandRadarInsight } from "@/types/api";

export default function RadarInsightDetailPage() {
  const params = useParams();
  const router = useRouter();
  const id = params?.id as string;

  const [insight, setInsight] = useState<DemandRadarInsight | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [creatingAction, setCreatingAction] = useState(false);

  useEffect(() => {
    if (!id) return;
    const fetchInsight = async () => {
      setLoading(true);
      try {
        const res = await api.getRadarInsightById(id);
        setInsight(res);
      } catch (e: any) {
        setError(e.message || "Failed to load radar insight");
      } finally {
        setLoading(false);
      }
    };
    fetchInsight();
  }, [id]);

  const handleTurnIntoAction = async () => {
    if (!insight) return;
    setCreatingAction(true);
    try {
      await api.generateActionFromInsight(insight.id);
      router.push("/actions");
    } catch (e: any) {
      alert("Error: " + e.message);
    } finally {
      setCreatingAction(false);
    }
  };

  if (loading) {
    return (
      <div className="py-24 text-center space-y-4">
        <div className="w-10 h-10 border-3 border-moolya-purple border-t-transparent rounded-full animate-spin mx-auto" />
        <p className="text-xs text-moolya-muted font-medium">Loading Demand Radar intelligence details...</p>
      </div>
    );
  }

  if (error || !insight) {
    return (
      <div className="py-20 max-w-md mx-auto text-center space-y-4">
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-800 rounded-2xl text-xs font-semibold">
          {error || "Insight not found."}
        </div>
        <Link
          href="/pulse"
          className="inline-flex items-center space-x-1 text-xs text-moolya-purple font-bold"
        >
          <ArrowLeft className="w-3.5 h-3.5 mr-1" />
          <span>Return to Demand Radar</span>
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-4xl mx-auto space-y-8 pb-20">
      {/* Back button */}
      <div>
        <Link
          href="/pulse"
          className="inline-flex items-center space-x-1.5 text-xs text-moolya-muted hover:text-moolya-purple transition mb-3 font-semibold"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Demand Radar</span>
        </Link>

        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-moolya-border pb-5">
          <div>
            <div className="flex items-center space-x-2">
              <span className="px-3 py-0.5 rounded-full font-extrabold text-[10px] uppercase bg-moolya-lavender text-moolya-purple border border-moolya-border">
                {insight.category}
              </span>
              <span className="text-xs text-moolya-muted font-medium">
                {insight.anonymized_requests_count} Anonymized User Queries
              </span>
            </div>
            <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-moolya-text mt-2">
              {insight.cluster_name}
            </h1>
          </div>

          <button
            onClick={handleTurnIntoAction}
            disabled={creatingAction}
            className="px-5 py-2.5 rounded-full bg-moolya-purple hover:bg-moolya-purple-hover text-white font-bold text-xs transition flex items-center space-x-2 shadow-xs self-start sm:self-auto"
          >
            <Sparkles className="w-4 h-4" />
            <span>{creatingAction ? "Generating Brief..." : "Create Tanu Action Brief"}</span>
          </button>
        </div>
      </div>

      {/* Main Details Grid */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Left col: 2/3 */}
        <div className="md:col-span-2 space-y-6">
          {/* Customer Demand Signal */}
          <div className="bg-white rounded-card-lg border border-moolya-border p-6 shadow-moolya-card space-y-3">
            <h2 className="text-sm font-extrabold text-moolya-text flex items-center space-x-2">
              <Target className="w-4 h-4 text-moolya-purple" />
              <span>Customer Demand Signal & Problem Definition</span>
            </h2>
            <p className="text-xs text-moolya-muted leading-relaxed font-medium">
              {insight.unmet_need_summary}
            </p>
          </div>

          {/* Why Current Marketplace Offerings Fail */}
          <div className="bg-white rounded-card-lg border border-moolya-border p-6 shadow-moolya-card space-y-3">
            <h2 className="text-sm font-extrabold text-moolya-text flex items-center space-x-2">
              <AlertCircle className="w-4 h-4 text-moolya-purple" />
              <span>Why Existing Products Fail Customer Criteria</span>
            </h2>
            <p className="text-xs text-moolya-muted leading-relaxed font-medium">
              {insight.why_existing_catalog_fails}
            </p>
          </div>

          {/* Real Anonymized Query Evidence */}
          <div className="bg-white rounded-card-lg border border-moolya-border p-6 shadow-moolya-card space-y-3">
            <h2 className="text-sm font-extrabold text-moolya-text flex items-center space-x-2">
              <FileText className="w-4 h-4 text-moolya-purple" />
              <span>Sample Anonymized Query Evidence</span>
            </h2>
            <div className="space-y-2">
              {insight.sample_evidence.map((sample, idx) => (
                <div
                  key={idx}
                  className="p-3 bg-moolya-bg rounded-xl border border-moolya-border text-xs text-moolya-text font-mono"
                >
                  "{sample}"
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right col: 1/3 Summary */}
        <div className="space-y-6">
          <div className="bg-white rounded-card-lg border border-moolya-border p-6 shadow-moolya-card space-y-4 text-xs">
            <h3 className="font-extrabold text-moolya-muted uppercase tracking-wider text-[10px]">
              Insight Metadata
            </h3>

            <div>
              <span className="text-moolya-muted block">Budget Sweet Spot:</span>
              <span className="font-extrabold text-moolya-text text-base">
                {insight.budget_sweet_spot_inr}
              </span>
            </div>

            <div>
              <span className="text-moolya-muted block">Demand Window:</span>
              <span className="font-bold text-emerald-700 text-sm">{insight.time_period}</span>
            </div>

            <div>
              <span className="text-moolya-muted block mb-1">Common Priorities:</span>
              <div className="flex flex-wrap gap-1">
                {insight.common_priorities.map((p, i) => (
                  <span
                    key={i}
                    className="px-2.5 py-0.5 rounded-full bg-moolya-lavender text-moolya-purple font-bold text-[10px]"
                  >
                    {p}
                  </span>
                ))}
              </div>
            </div>

            <div className="pt-3 border-t border-moolya-border/60">
              <span className="text-moolya-muted block mb-1">Suggested Execution:</span>
              <span className="font-bold text-moolya-purple">{insight.suggested_action_type}</span>
            </div>
          </div>

          {/* Tanu Handoff Explainer */}
          <div className="p-5 rounded-2xl bg-moolya-lavender/60 border border-moolya-border text-xs space-y-2">
            <span className="font-extrabold text-moolya-purple flex items-center">
              <Sparkles className="w-3.5 h-3.5 mr-1" />
              Tanu Commercial Handoff
            </span>
            <p className="text-[11px] text-moolya-muted leading-normal">
              Clicking "Create Tanu Action Brief" synthesizes this market gap into an executable brief for Tanu (KartAI seller agent).
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
