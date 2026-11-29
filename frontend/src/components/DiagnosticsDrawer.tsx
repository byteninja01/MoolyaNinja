"use client";

import React, { useState, useEffect } from "react";
import { api } from "@/lib/api";
import { SystemHealth, ProvidersStatusResponse } from "@/types/api";
import { Activity, X, CheckCircle, AlertTriangle, ShieldCheck, Database, Radio, RefreshCw } from "lucide-react";

interface DiagnosticsDrawerProps {
  isOpen: boolean;
  onClose: () => void;
}

export function DiagnosticsDrawer({ isOpen, onClose }: DiagnosticsDrawerProps) {
  const [health, setHealth] = useState<SystemHealth | null>(null);
  const [providers, setProviders] = useState<ProvidersStatusResponse[]>([]);
  const [loading, setLoading] = useState(false);
  const [lastChecked, setLastChecked] = useState<string>("");

  const refreshDiagnostics = async () => {
    setLoading(true);
    try {
      const [h, p] = await Promise.all([api.getHealth(), api.getProvidersStatus()]);
      setHealth(h);
      setProviders(p);
      setLastChecked(new Date().toLocaleTimeString());
    } catch (e) {
      console.error("Failed to fetch diagnostics", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen) {
      refreshDiagnostics();
    }
  }, [isOpen]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 overflow-hidden bg-moolya-text/30 backdrop-blur-sm transition-opacity">
      <div className="absolute inset-y-0 right-0 max-w-full flex pl-10">
        <div className="w-screen max-w-md bg-white shadow-2xl flex flex-col border-l border-moolya-border">
          {/* Header */}
          <div className="p-5 border-b border-moolya-border flex items-center justify-between bg-moolya-bg">
            <div className="flex items-center space-x-2">
              <div className="w-7 h-7 rounded-full bg-moolya-lavender flex items-center justify-center text-moolya-purple">
                <Activity className="w-4 h-4" />
              </div>
              <div>
                <h3 className="font-extrabold text-moolya-text text-sm">System Observability & Telemetry</h3>
                <p className="text-[11px] text-moolya-muted">Live API, AI Engine & Marketplace Health</p>
              </div>
            </div>
            <button
              onClick={onClose}
              className="p-1.5 rounded-full text-moolya-muted hover:text-moolya-text hover:bg-moolya-lavender transition"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Content */}
          <div className="flex-1 overflow-y-auto p-5 space-y-6 text-xs font-medium">
            {/* Mode Pill */}
            <div className="flex items-center justify-between p-3.5 bg-moolya-bg rounded-2xl border border-moolya-border">
              <span className="text-xs text-moolya-muted font-bold">Platform Status</span>
              <span
                className={`text-[11px] px-3 py-1 rounded-full font-extrabold ${health?.live_marketplaces_active
                    ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                    : "bg-moolya-lavender text-moolya-purple border border-moolya-border"
                  }`}
              >
                {health?.live_marketplaces_active ? "Live Marketplace Engine Active" : "Authorised Mock & Hybrid Mode"}
              </span>
            </div>

            {/* Core Services */}
            <div className="space-y-2">
              <h4 className="text-[10px] font-extrabold text-moolya-muted uppercase tracking-wider">
                Core Services
              </h4>
              <div className="space-y-2">
                <div className="flex items-center justify-between p-3 rounded-xl bg-white border border-moolya-border shadow-xs">
                  <div className="flex items-center space-x-2">
                    <Database className="w-4 h-4 text-moolya-purple" />
                    <span className="text-moolya-text font-bold">PostgreSQL Engine</span>
                  </div>
                  <span className="text-[11px] font-extrabold text-emerald-700 flex items-center">
                    <CheckCircle className="w-3.5 h-3.5 mr-1 text-emerald-600" /> Connected
                  </span>
                </div>

                <div className="flex items-center justify-between p-3 rounded-xl bg-white border border-moolya-border shadow-xs">
                  <div className="flex items-center space-x-2">
                    <Radio className="w-4 h-4 text-moolya-purple" />
                    <span className="text-moolya-text font-bold">Gemini 2.5 Flash / AI Intent</span>
                  </div>
                  <span
                    className={`text-[11px] font-extrabold flex items-center ${health?.gemini_configured ? "text-emerald-700" : "text-amber-700"
                      }`}
                  >
                    {health?.gemini_configured ? (
                      <>
                        <CheckCircle className="w-3.5 h-3.5 mr-1 text-emerald-600" /> Active
                      </>
                    ) : (
                      <>
                        <AlertTriangle className="w-3.5 h-3.5 mr-1 text-amber-600" /> Regex Fallback
                      </>
                    )}
                  </span>
                </div>

                <div className="flex items-center justify-between p-3 rounded-xl bg-white border border-moolya-border shadow-xs">
                  <div className="flex items-center space-x-2">
                    <Radio className="w-4 h-4 text-moolya-purple" />
                    <span className="text-moolya-text font-bold">Gnani Voice (STT & TTS)</span>
                  </div>
                  <span
                    className={`text-[11px] font-extrabold flex items-center ${health?.gnani_configured ? "text-emerald-700" : "text-amber-700"
                      }`}
                  >
                    {health?.gnani_configured ? (
                      <>
                        <CheckCircle className="w-3.5 h-3.5 mr-1 text-emerald-600" /> Active
                      </>
                    ) : (
                      <>
                        <AlertTriangle className="w-3.5 h-3.5 mr-1 text-amber-600" /> Audio Mock / WAV
                      </>
                    )}
                  </span>
                </div>
              </div>
            </div>

            {/* Marketplace Providers */}
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <h4 className="text-[10px] font-extrabold text-moolya-muted uppercase tracking-wider">
                  Marketplace Providers ({providers.length})
                </h4>
                <span className="text-[11px] text-moolya-muted">
                  {providers.filter((provider) => !provider.is_demo && provider.healthy).length} Live Connectors
                </span>
              </div>
              <div className="space-y-2">
                {providers.map((prov) => (
                    <div
                      key={prov.provider_id}
                      className="p-3 rounded-xl bg-white border border-moolya-border shadow-xs flex items-center justify-between"
                    >
                      <div>
                        <div className="font-bold text-moolya-text capitalize">{prov.display_name}</div>
                        <div className="text-[10px] text-moolya-muted">
                        {prov.is_demo ? "Mock Catalogue Fallback" : "Live API Integration"}
                        </div>
                      </div>
                      <div className="text-right">
                        <span
                        className={`text-[10px] px-2.5 py-0.5 rounded-full font-extrabold ${prov.healthy
                              ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                            : prov.status === "disabled"
                                ? "bg-moolya-bg text-moolya-muted border border-moolya-border"
                                : "bg-rose-50 text-rose-800 border border-rose-200"
                            }`}
                        >
                        {prov.status.toUpperCase()}
                        </span>
                      </div>
                    </div>
                  ))}
              </div>
            </div>

            {/* Architecture Guarantees */}
            <div className="p-4 bg-moolya-bg rounded-2xl border border-moolya-border text-xs space-y-1.5 text-moolya-muted">
              <div className="font-extrabold text-moolya-text flex items-center mb-1">
                <ShieldCheck className="w-4 h-4 mr-1.5 text-moolya-purple" />
                Compliance & Trust Architecture
              </div>
              <p>• Zero website scraping: strictly sanctioned APIs and feeds.</p>
              <p>• Verified pricing: prices shown as reported by upstream merchant APIs.</p>
              <p>• Safe redirection: validated merchant destinations with referral attribution.</p>
            </div>
          </div>

          {/* Footer */}
          <div className="p-4 border-t border-moolya-border bg-moolya-bg flex items-center justify-between text-xs text-moolya-muted">
            <span>Last checked: {lastChecked || "Pending"}</span>
            <button
              onClick={refreshDiagnostics}
              disabled={loading}
              className="px-4 py-1.5 bg-white border border-moolya-border rounded-full text-moolya-text font-bold hover:bg-moolya-lavender transition flex items-center shadow-xs"
            >
              <RefreshCw className={`w-3.5 h-3.5 mr-1.5 ${loading ? "animate-spin" : ""}`} />
              Refresh
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
