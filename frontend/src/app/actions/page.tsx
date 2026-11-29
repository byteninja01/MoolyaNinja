"use client";

import React, { useState, useEffect } from "react";
import {
  Zap,
  CheckCircle,
  Copy,
  Download,
  ShieldAlert,
  Sparkles,
  RefreshCw,
  ArrowRight,
  Clock,
  Layers,
} from "lucide-react";
import { api } from "@/lib/api";
import { ActionBriefSchema } from "@/types/api";

export default function ActionsPage() {
  const [briefs, setBriefs] = useState<ActionBriefSchema[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedBrief, setSelectedBrief] = useState<ActionBriefSchema | null>(null);
  const [updating, setUpdating] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    fetchBriefs();
  }, []);

  const fetchBriefs = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await api.getActions();
      setBriefs(res.briefs);
      if (res.briefs.length > 0 && !selectedBrief) {
        setSelectedBrief(res.briefs[0]);
      }
    } catch (e: any) {
      setError(e.message || "Failed to load action briefs.");
    } finally {
      setLoading(false);
    }
  };

  const handleUpdateStatus = async (
    id: string,
    status: string
  ) => {
    setUpdating(true);
    try {
      const updated = await api.updateActionStatus(id, status);
      setSelectedBrief(updated);
      setBriefs((prev) => prev.map((b) => (b.id === id ? updated : b)));
    } catch (e: any) {
      alert("Failed to update brief: " + e.message);
    } finally {
      setUpdating(false);
    }
  };

  const handleExportJson = async (id: string) => {
    try {
      const exported = await api.exportAction(id);
      const jsonStr = JSON.stringify(exported, null, 2);

      const blob = new Blob([jsonStr], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `tanu-action-brief-${id}.json`;
      a.click();
      URL.revokeObjectURL(url);

      fetchBriefs();
    } catch (e: any) {
      alert("Failed to export: " + e.message);
    }
  };

  const handleCopyJson = (brief: ActionBriefSchema) => {
    navigator.clipboard.writeText(JSON.stringify(brief, null, 2));
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-8 pb-20">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-moolya-border pb-5">
        <div>
          <div className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-full bg-moolya-lavender border border-moolya-border text-moolya-purple text-[11px] font-extrabold uppercase tracking-wider mb-1.5">
            <Zap className="w-3.5 h-3.5" />
            <span>Tanu Action Bridge</span>
          </div>
          <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-moolya-text">
            Turn insights into action.
          </h1>
          <p className="text-xs sm:text-sm text-moolya-muted mt-1 font-medium">
            Standardized commercial action briefs generated from Moolya Pulse demand signals for KartAI's seller-enablement agent.
          </p>
        </div>

        <button
          onClick={fetchBriefs}
          className="px-4 py-2 rounded-full bg-white border border-moolya-border hover:bg-moolya-lavender text-moolya-text font-bold text-xs transition shadow-xs flex items-center space-x-1.5 self-start sm:self-auto"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin" : ""}`} />
          <span>Refresh Briefs</span>
        </button>
      </div>

      {/* Tanu Handoff Status Pill */}
      <div className="p-4 rounded-2xl bg-moolya-lavender/60 border border-moolya-border text-xs flex items-start space-x-3">
        <ShieldAlert className="w-4 h-4 text-moolya-purple shrink-0 mt-0.5" />
        <div className="text-moolya-muted leading-relaxed">
          <span className="font-extrabold text-moolya-text">Prepared for Tanu handoff: </span>
          Briefs are formatted in standard KartAI JSON schema. They require operator review before external dispatch. No unverified autonomous actions are executed on external seller accounts.
        </div>
      </div>

      {loading ? (
        <div className="py-24 text-center space-y-4">
          <div className="w-10 h-10 border-3 border-moolya-purple border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-xs text-moolya-muted font-medium">Loading Tanu action briefs...</p>
        </div>
      ) : briefs.length === 0 ? (
        <div className="py-20 text-center space-y-3 bg-white rounded-card-lg border border-moolya-border p-8 shadow-moolya-card">
          <p className="text-sm font-extrabold text-moolya-text">No action briefs drafted yet.</p>
          <p className="text-xs text-moolya-muted font-medium">
            Visit the Moolya Pulse Demand Radar to convert unmet buyer demand signals into Tanu action briefs.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Briefs List (Left Col) */}
          <div className="space-y-3 lg:col-span-1">
            <span className="text-[11px] font-extrabold text-moolya-muted uppercase tracking-wider block mb-1">
              Drafted Briefs ({briefs.length})
            </span>
            {briefs.map((b) => {
              const isSelected = selectedBrief?.id === b.id;
              return (
                <div
                  key={b.id}
                  onClick={() => setSelectedBrief(b)}
                  className={`p-5 rounded-card border text-xs cursor-pointer transition space-y-2.5 ${isSelected
                      ? "bg-moolya-lavender/50 border-moolya-purple shadow-sm ring-1 ring-moolya-purple"
                      : "bg-white border-moolya-border hover:border-moolya-purple/40 shadow-xs"
                    }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-extrabold uppercase text-[10px] text-moolya-purple bg-white px-2.5 py-0.5 rounded-full border border-moolya-border">
                      {b.action_type.replace("_", " ")}
                    </span>
                    <span
                      className={`text-[10px] px-2.5 py-0.5 rounded-full font-bold ${b.is_approved
                          ? "bg-emerald-100 text-emerald-800"
                          : "bg-moolya-bg text-moolya-muted border border-moolya-border"
                        }`}
                    >
                      {b.status.replace(/_/g, " ")}
                    </span>
                  </div>

                  <h3 className="font-extrabold text-moolya-text text-sm line-clamp-1">{b.title}</h3>
                  <p className="text-moolya-muted line-clamp-2 text-[11px] leading-relaxed">{b.objective}</p>
                </div>
              );
            })}
          </div>

          {/* Brief Detail & Approval Panel (Right Col 2/3) */}
          {selectedBrief && (
            <div className="lg:col-span-2 bg-white rounded-card-lg border border-moolya-border p-6 sm:p-7 shadow-moolya-card space-y-6">
              {/* Header */}
              <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-3 border-b border-moolya-border/60 pb-4">
                <div>
                  <div className="flex items-center space-x-2 text-xs mb-1.5">
                    <span className="px-3 py-0.5 rounded-full font-extrabold uppercase bg-moolya-lavender text-moolya-purple border border-moolya-border text-[10px]">
                      {selectedBrief.action_type.replace(/_/g, " ")}
                    </span>
                    <span className="text-moolya-border">•</span>
                    <span className="font-bold text-moolya-muted capitalize text-[11px]">
                      Target: {String(selectedBrief.content_payload.category || "Seller review")}
                    </span>
                  </div>
                  <h2 className="text-xl font-extrabold tracking-tight text-moolya-text">{selectedBrief.title}</h2>
                </div>

                <div className="flex items-center space-x-2">
                  <button
                    onClick={() => handleCopyJson(selectedBrief)}
                    className="px-3 py-1.5 rounded-full border border-moolya-border text-moolya-muted hover:text-moolya-purple hover:bg-moolya-lavender text-xs font-bold flex items-center space-x-1 transition"
                  >
                    <Copy className="w-3.5 h-3.5" />
                    <span>{copied ? "Copied!" : "Copy JSON"}</span>
                  </button>

                  <button
                    onClick={() => handleExportJson(selectedBrief.id)}
                    className="px-4 py-1.5 rounded-full bg-moolya-purple hover:bg-moolya-purple-hover text-white font-bold text-xs flex items-center space-x-1.5 transition shadow-xs"
                  >
                    <Download className="w-3.5 h-3.5" />
                    <span>Export</span>
                  </button>
                </div>
              </div>

              {/* Demand Signal */}
              <div className="space-y-1.5 text-xs">
                <span className="font-extrabold text-moolya-muted uppercase tracking-wider text-[10px]">
                  Originating Demand Signal
                </span>
                <p className="text-moolya-text bg-moolya-bg p-3.5 rounded-xl border border-moolya-border leading-relaxed font-medium">
                  {selectedBrief.objective}
                </p>
              </div>

              {/* Recommended Action */}
              <div className="space-y-1.5 text-xs">
                <span className="font-extrabold text-moolya-muted uppercase tracking-wider text-[10px]">
                  Tanu Recommended Action Plan
                </span>
                <p className="text-moolya-text bg-moolya-lavender/40 p-3.5 rounded-xl border border-moolya-border leading-relaxed font-semibold">
                  {selectedBrief.recommended_action}
                </p>
              </div>

              {/* Channels & Expected Impact */}
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
                <div className="p-4 bg-moolya-bg rounded-2xl border border-moolya-border space-y-2">
                  <span className="font-extrabold text-moolya-muted uppercase text-[10px]">Relevant Products</span>
                  <div className="flex flex-wrap gap-1">
                    {selectedBrief.relevant_products.map((ch, i) => (
                      <span key={i} className="px-2.5 py-0.5 rounded-full bg-white border border-moolya-border text-moolya-text font-bold text-[10px]">
                        {ch}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="p-4 bg-moolya-bg rounded-2xl border border-moolya-border space-y-2">
                  <span className="font-extrabold text-moolya-muted uppercase text-[10px]">Approval</span>
                  <p className="text-moolya-text font-bold text-xs">
                    {selectedBrief.seller_approval_required ? "Seller approval required" : "Approval not required"}
                  </p>
                </div>
              </div>

              {/* Supporting Evidence & Product Details */}
              <div className="p-4 bg-moolya-bg rounded-2xl border border-moolya-border space-y-2 text-xs">
                <span className="font-extrabold text-moolya-muted uppercase text-[10px]">Supporting Evidence</span>
                <ul className="list-disc pl-5 text-moolya-text">
                  {selectedBrief.evidence.map((item, index) => <li key={index}>{item}</li>)}
                </ul>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                  {Object.entries(selectedBrief.content_payload).map(([k, v]) => (
                    <div key={k} className="p-2.5 bg-white rounded-xl border border-moolya-border">
                      <div className="text-[9px] font-bold text-moolya-muted uppercase">{k.replace(/_/g, " ")}</div>
                      <div className="font-extrabold text-moolya-text text-xs mt-0.5">{String(v)}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* Operator Approval Status Workflow */}
              <div className="pt-4 border-t border-moolya-border/60 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs">
                <div>
                  <span className="text-moolya-muted block text-[10px] uppercase font-bold">Workflow Status</span>
                  <span className="font-extrabold text-moolya-text capitalize text-sm">
                    {selectedBrief.status.replace(/_/g, " ")}
                  </span>
                </div>

                <div className="flex items-center space-x-2">
                  {selectedBrief.status.toLowerCase() !== "reviewed" && !selectedBrief.is_approved && (
                    <button
                      onClick={() => handleUpdateStatus(selectedBrief.id, "Reviewed")}
                      disabled={updating}
                      className="px-4 py-2 rounded-full border border-moolya-border hover:bg-moolya-lavender text-moolya-text font-bold transition"
                    >
                      Mark Reviewed
                    </button>
                  )}

                  {!selectedBrief.is_approved && (
                    <button
                      onClick={() => handleUpdateStatus(selectedBrief.id, "Approved")}
                      disabled={updating}
                      className="px-5 py-2 rounded-full bg-emerald-600 hover:bg-emerald-700 text-white font-bold flex items-center space-x-1.5 transition shadow-xs"
                    >
                      <CheckCircle className="w-3.5 h-3.5" />
                      <span>Approve for Tanu</span>
                    </button>
                  )}
                </div>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
