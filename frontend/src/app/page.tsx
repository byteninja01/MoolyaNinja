"use client";

import React, { useState, useRef, useEffect } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Search,
  Sparkles,
  ArrowRight,
  SlidersHorizontal,
  ExternalLink,
  ShieldCheck,
  Star,
  Clock,
  Layers,
  Store,
  Scale,
  Languages,
  CheckCircle,
  TrendingDown,
  Award,
  Mic,
  Square,
  Heart,
  CreditCard,
} from "lucide-react";
import { api } from "@/lib/api";
import { convertAudioBlobToWav } from "@/lib/audio";
import {
  createDefaultShoppingProfile,
  getMatchingCardOffer,
  isProductSaved,
  loadShoppingProfile,
  saveShoppingProfile,
  ShoppingProfile,
  toggleSavedProduct,
} from "@/lib/profile";
import { ShopperTurnResponse, ShoppingIntent, RankedProduct, GNANI_10_LANGUAGES } from "@/types/api";
import { VoiceAssistantOrb, OrbState } from "@/components/VoiceAssistantOrb";

const EXAMPLE_PROMPTS = [
  {
    label: "Hinglish Phone",
    text: "Mujhe 25 hazaar ke andar camera aur battery achhe wala phone chahiye, gaming bhi karta hoon.",
    lang: "hi-IN",
  },
  {
    label: "Dev Laptop",
    text: "Best lightweight laptop under 60k for programming and long battery life.",
    lang: "en-IN",
  },
  {
    label: "ANC Headphones",
    text: "Sony or Bose noise cancelling headphones under 20000 INR.",
    lang: "en-IN",
  },
  {
    label: "Running Shoes",
    text: "Running shoes under 3000 with good arch support and durability.",
    lang: "en-IN",
  },
];

export default function HomePage() {
  const router = useRouter();
  const [query, setQuery] = useState("");
  const [shopperResponse, setShopperResponse] = useState<ShopperTurnResponse | null>(null);
  const [selectedLang, setSelectedLang] = useState("hi-IN");
  const [budgetMax, setBudgetMax] = useState<number | undefined>(undefined);
  const [orbState, setOrbState] = useState<OrbState>("idle");
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [showIntentEditor, setShowIntentEditor] = useState(false);
  const [profile, setProfile] = useState<ShoppingProfile>(createDefaultShoppingProfile);
  const [profileReady, setProfileReady] = useState(false);
  const [profileError, setProfileError] = useState<string | null>(null);

  useEffect(() => {
    try {
      setProfile(loadShoppingProfile());
    } catch (error) {
      setProfileError(error instanceof Error ? error.message : "Could not load your profile.");
    } finally {
      setProfileReady(true);
    }
  }, []);

  const handleToggleSavedProduct = (product: RankedProduct["product"]) => {
    try {
      const updatedProfile = toggleSavedProduct(profile, product);
      saveShoppingProfile(updatedProfile);
      setProfile(updatedProfile);
      setProfileError(null);
    } catch (error) {
      setProfileError(error instanceof Error ? error.message : "Could not save this product.");
    }
  };

  // Audio Recording & 10s Speech Rule State
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const [recordingSeconds, setRecordingSeconds] = useState(0);
  const recordingTimerRef = useRef<NodeJS.Timeout | null>(null);
  const autoStopTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  // Clean up recording timers
  const clearRecordingTimers = () => {
    if (recordingTimerRef.current) {
      clearInterval(recordingTimerRef.current);
      recordingTimerRef.current = null;
    }
    if (autoStopTimeoutRef.current) {
      clearTimeout(autoStopTimeoutRef.current);
      autoStopTimeoutRef.current = null;
    }
  };

  // Stop recording explicitly
  const stopVoiceRecording = () => {
    clearRecordingTimers();
    if (mediaRecorderRef.current && mediaRecorderRef.current.state === "recording") {
      mediaRecorderRef.current.stop();
    }
    setRecordingSeconds(0);
  };

  // Start recording with 10-second hard limit
  const startVoiceRecording = async () => {
    try {
      setErrorMessage(null);
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      audioChunksRef.current = [];
      const supportedMimeType = [
        "audio/webm;codecs=opus",
        "audio/webm",
        "audio/mp4",
      ].find((mimeType) => MediaRecorder.isTypeSupported(mimeType));
      const mediaRecorder = new MediaRecorder(
        stream,
        supportedMimeType ? { mimeType: supportedMimeType } : undefined
      );
      mediaRecorderRef.current = mediaRecorder;

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunksRef.current.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        clearRecordingTimers();
        const audioBlob = new Blob(audioChunksRef.current, {
          type: mediaRecorder.mimeType || "audio/webm",
        });
        stream.getTracks().forEach((t) => t.stop());
        await processVoiceAudio(audioBlob);
      };

      mediaRecorder.start();
      setOrbState("listening");
      setRecordingSeconds(0);

      // 1-second interval timer
      const interval = setInterval(() => {
        setRecordingSeconds((prev) => {
          if (prev >= 9) {
            clearInterval(interval);
            return 10;
          }
          return prev + 1;
        });
      }, 1000);
      recordingTimerRef.current = interval;

      // Enforce 10s rule: automatic stop at 10 seconds
      const timeout = setTimeout(() => {
        stopVoiceRecording();
      }, 10000);
      autoStopTimeoutRef.current = timeout;
    } catch (e: any) {
      console.warn("Microphone not available:", e);
      setErrorMessage("Microphone permission unavailable in this browser; you can type in the search bar.");
      setOrbState("error");
    }
  };

  const handleToggleVoice = () => {
    if (orbState === "listening") {
      stopVoiceRecording();
    } else {
      startVoiceRecording();
    }
  };

  const processVoiceAudio = async (blob: Blob) => {
    setOrbState("transcribing");
    try {
      const wavBlob = await convertAudioBlobToWav(blob);
      const res = await api.transcribeAudio(wavBlob, selectedLang);
      setQuery(res.transcript);
      await executeSearch(res.transcript, undefined, res.detected_language);
    } catch (e: any) {
      setErrorMessage(e.message || "Voice transcription failed");
      setOrbState("error");
    }
  };

  const executeSearch = async (
    searchQuery: string,
    overrideBudget?: number,
    lang?: string
  ) => {
    if (!searchQuery.trim()) return;
    setErrorMessage(null);
    setOrbState("processing");

    try {
      const res = await api.executeShopperTurn(
        searchQuery,
        shopperResponse?.session_id,
        lang || selectedLang,
        overrideBudget
      );

      setShopperResponse(res);
      setOrbState("idle");
      setBudgetMax(res.intent.budget_max ?? undefined);
    } catch (e: any) {
      setErrorMessage(e.message || "Search failed");
      setOrbState("error");
    }
  };

  return (
    <div className="space-y-12 pb-20">
      {/* 1. Concise Centred Hero */}
      <section className="text-center max-w-3xl mx-auto pt-6 sm:pt-10 space-y-4">
        {/* Small Badge */}
        <div className="inline-flex items-center space-x-2 px-3.5 py-1 rounded-full bg-moolya-lavender border border-moolya-border text-moolya-purple text-[11px] font-bold tracking-wider uppercase">
          <Sparkles className="w-3.5 h-3.5" />
          <span>India-First · Voice-Powered Shopping</span>
        </div>

        {/* Main Heading */}
        <h1 className="text-4xl sm:text-6xl font-extrabold tracking-tight text-moolya-text leading-[1.1]">
          Find what fits.{" "}
          <span className="text-moolya-purple block sm:inline">
            Know what it's worth.
          </span>
        </h1>

        {/* Subtitle */}
        <p className="text-sm sm:text-base text-moolya-muted font-medium max-w-xl mx-auto">
          One request. Multiple stores. One smarter buying decision.
        </p>

        {/* Main Search Component Container */}
        <div id="search" className="pt-4 max-w-2xl mx-auto">
          <div className="bg-white rounded-2xl sm:rounded-full border border-moolya-border p-2 sm:p-2.5 shadow-moolya-card transition-all focus-within:ring-2 focus-within:ring-moolya-purple/30 focus-within:border-moolya-purple">
            <div className="flex flex-col sm:flex-row items-center space-y-2 sm:space-y-0 sm:space-x-2">
              <div className="flex items-center w-full px-3">
                <Search className="w-5 h-5 text-moolya-muted shrink-0 mr-2.5" />
                <input
                  id="moolya-main-search"
                  type="text"
                  value={query}
                  onChange={(e) => setQuery(e.target.value)}
                  onKeyDown={(e) => e.key === "Enter" && executeSearch(query)}
                  placeholder="Tell Moolya what you're looking for..."
                  className="w-full text-moolya-text placeholder-moolya-muted text-sm font-medium focus:outline-none bg-transparent"
                />
              </div>

              <div className="flex items-center space-x-2 w-full sm:w-auto justify-end px-2 sm:px-0">
                {/* 10-Language Selector */}
                <select
                  value={selectedLang}
                  onChange={(e) => setSelectedLang(e.target.value)}
                  className="text-xs bg-moolya-bg border border-moolya-border text-moolya-text font-bold rounded-full px-3 py-2 focus:outline-none"
                >
                  {GNANI_10_LANGUAGES.map((lang) => (
                    <option key={lang.code} value={lang.code}>
                      {lang.name} ({lang.script})
                    </option>
                  ))}
                </select>

                {/* Voice Input / Stop Button */}
                {orbState === "listening" ? (
                  <button
                    onClick={stopVoiceRecording}
                    className="px-4 py-2.5 rounded-full bg-rose-600 hover:bg-rose-700 text-white font-extrabold text-xs shadow-sm transition animate-pulse flex items-center space-x-1.5"
                    title="Stop recording (10s max)"
                  >
                    <Square className="w-3.5 h-3.5 fill-white" />
                    <span>Stop ({10 - recordingSeconds}s)</span>
                  </button>
                ) : (
                  <button
                    onClick={startVoiceRecording}
                    className="p-2.5 rounded-full bg-moolya-lavender hover:bg-moolya-purple hover:text-white text-moolya-purple transition shadow-xs flex items-center justify-center"
                    title="Speak to Moolya (10s max speech)"
                  >
                    <Mic className="w-4 h-4" />
                  </button>
                )}

                {/* Primary Purple Search Action */}
                <button
                  onClick={() => executeSearch(query)}
                  disabled={!query.trim() || orbState === "processing"}
                  className="px-5 py-2.5 rounded-full bg-moolya-purple hover:bg-moolya-purple-hover text-white font-bold text-xs shadow-sm transition disabled:opacity-50 disabled:cursor-not-allowed shrink-0 flex items-center space-x-1"
                >
                  <span>Search</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          </div>

          {/* Prompt Pills */}
          <div className="flex flex-wrap items-center justify-center gap-1.5 pt-3 text-xs">
            <span className="text-moolya-muted text-[11px] font-medium mr-1">Try:</span>
            {EXAMPLE_PROMPTS.map((p, idx) => (
              <button
                key={idx}
                onClick={() => {
                  setQuery(p.text);
                  setSelectedLang(p.lang);
                  executeSearch(p.text, undefined, p.lang);
                }}
                className="px-3 py-1 rounded-full bg-white hover:bg-moolya-lavender text-moolya-muted hover:text-moolya-purple border border-moolya-border text-[11px] font-medium transition shadow-xs"
              >
                {p.label}
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* 2. Featured Functionality Layout (Asymmetrical) */}
      <section className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-stretch">
        {/* Left: Large Moolya Voice Assistant Card (5 cols) */}
        <div className="lg:col-span-5">
          <VoiceAssistantOrb
            state={orbState}
            transcript={query}
            language={selectedLang}
            onLanguageChange={setSelectedLang}
            recordingSeconds={recordingSeconds}
            verdictPreview={shopperResponse?.summary}
            errorMessage={errorMessage}
            onToggleRecording={handleToggleVoice}
            onStopRecording={stopVoiceRecording}
          />
        </div>

        {/* Right: Four Smaller Rounded Feature Cards (7 cols: 2x2 grid) */}
        <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-4">
          {/* Feature 1: Cross-store discovery */}
          <div className="bg-white rounded-card border border-moolya-border p-5 shadow-moolya-card hover:shadow-moolya-hover transition space-y-3 flex flex-col justify-between group">
            <div className="space-y-2">
              <div className="w-9 h-9 rounded-2xl bg-moolya-lavender text-moolya-purple flex items-center justify-center group-hover:scale-105 transition-transform">
                <Store className="w-5 h-5" />
              </div>
              <h3 className="font-extrabold text-moolya-text text-sm tracking-tight">
                Cross-store discovery
              </h3>
              <p className="text-xs text-moolya-muted leading-relaxed">
                Connects across Amazon, Flipkart, and Google Shopping partners. Provider-independent with zero website scraping.
              </p>
            </div>
            <div className="pt-2 border-t border-moolya-border/60 flex items-center justify-between text-[11px] font-semibold text-moolya-purple">
              <span>Sanctioned APIs</span>
              <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>

          {/* Feature 2: Real price comparison */}
          <div className="bg-white rounded-card border border-moolya-border p-5 shadow-moolya-card hover:shadow-moolya-hover transition space-y-3 flex flex-col justify-between group">
            <div className="space-y-2">
              <div className="w-9 h-9 rounded-2xl bg-emerald-50 text-emerald-600 flex items-center justify-center group-hover:scale-105 transition-transform">
                <TrendingDown className="w-5 h-5" />
              </div>
              <h3 className="font-extrabold text-moolya-text text-sm tracking-tight">
                Real price comparison
              </h3>
              <p className="text-xs text-moolya-muted leading-relaxed">
                Uncovers multi-merchant price spreads and isolates the lowest verified listed price without fabricating hidden discounts.
              </p>
            </div>
            <div className="pt-2 border-t border-moolya-border/60 flex items-center justify-between text-[11px] font-semibold text-emerald-700">
              <span>Verified Spread</span>
              <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>

          {/* Feature 3: Value intelligence */}
          <div className="bg-white rounded-card border border-moolya-border p-5 shadow-moolya-card hover:shadow-moolya-hover transition space-y-3 flex flex-col justify-between group">
            <div className="space-y-2">
              <div className="w-9 h-9 rounded-2xl bg-indigo-50 text-indigo-600 flex items-center justify-center group-hover:scale-105 transition-transform">
                <Scale className="w-5 h-5" />
              </div>
              <h3 className="font-extrabold text-moolya-text text-sm tracking-tight">
                Value intelligence
              </h3>
              <p className="text-xs text-moolya-muted leading-relaxed">
                Audits real hardware specifications (SoC, sensor sizes, battery capacity) rather than accepting marketing jargon.
              </p>
            </div>
            <div className="pt-2 border-t border-moolya-border/60 flex items-center justify-between text-[11px] font-semibold text-indigo-600">
              <span>Auditable Specs</span>
              <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>

          {/* Feature 4: Indian language support */}
          <div className="bg-white rounded-card border border-moolya-border p-5 shadow-moolya-card hover:shadow-moolya-hover transition space-y-3 flex flex-col justify-between group">
            <div className="space-y-2">
              <div className="w-9 h-9 rounded-2xl bg-violet-50 text-violet-600 flex items-center justify-center group-hover:scale-105 transition-transform">
                <Languages className="w-5 h-5" />
              </div>
              <h3 className="font-extrabold text-moolya-text text-sm tracking-tight">
                Indic voice support
              </h3>
              <p className="text-xs text-moolya-muted leading-relaxed">
                Native Gnani Speech-to-Text and Text-to-Speech tuned for Indian linguistic expressions and local accents.
              </p>
            </div>
            <div className="pt-2 border-t border-moolya-border/60 flex items-center justify-between text-[11px] font-semibold text-violet-700">
              <span>Gnani Indic Engine</span>
              <ArrowRight className="w-3.5 h-3.5 group-hover:translate-x-1 transition-transform" />
            </div>
          </div>
        </div>
      </section>

      {/* 3. Live Product Results Section (Rendered when search executes) */}
      {shopperResponse && (
        <section className="space-y-6 pt-6">
          {/* Intent Summary Bar */}
          <div className="bg-white rounded-2xl border border-moolya-border p-4 shadow-moolya-card flex flex-wrap items-center justify-between gap-3 text-xs">
            <div className="flex flex-wrap items-center gap-2">
              <span className="font-bold text-moolya-muted uppercase tracking-wider text-[10px]">
                Understood Intent:
              </span>
              <span className="px-3 py-1 rounded-full bg-moolya-lavender text-moolya-purple font-bold capitalize">
                Category: {shopperResponse.intent.category}
              </span>
              <span className="px-3 py-1 rounded-full bg-moolya-bg text-moolya-text border border-moolya-border font-medium">
                Budget: {shopperResponse.intent.budget_max ? `₹${shopperResponse.intent.budget_max.toLocaleString("en-IN")}` : "Flexible"}
              </span>
              {shopperResponse.intent.brand_preferences.length > 0 && (
                <span className="px-3 py-1 rounded-full bg-moolya-bg text-moolya-text border border-moolya-border font-medium">
                  Brands: {shopperResponse.intent.brand_preferences.join(", ")}
                </span>
              )}
            </div>

            <div className="flex items-center space-x-3">
              <button
                onClick={() => setShowIntentEditor(!showIntentEditor)}
                className="text-moolya-purple hover:text-moolya-purple-deep font-semibold flex items-center space-x-1"
              >
                <SlidersHorizontal className="w-3.5 h-3.5" />
                <span>{showIntentEditor ? "Close Filters" : "Adjust Filters"}</span>
              </button>

              <Link
                href={`/compare/${shopperResponse.search_id}`}
                className="px-4 py-1.5 rounded-full bg-moolya-text text-white hover:bg-moolya-purple font-bold text-xs transition shadow-xs flex items-center space-x-1"
              >
                <span>Deep Compare</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </Link>
            </div>
          </div>

          {/* Filter Adjustment Drawer */}
          {showIntentEditor && (
            <div className="p-4 rounded-2xl bg-moolya-lavender/50 border border-moolya-border text-xs space-y-3">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div>
                  <label className="block text-moolya-text font-bold mb-1">Max Budget (₹ INR)</label>
                  <input
                    type="number"
                    value={budgetMax || ""}
                    onChange={(e) => setBudgetMax(e.target.value ? Number(e.target.value) : undefined)}
                    placeholder="e.g. 25000"
                    className="w-full px-3 py-2 rounded-xl border border-moolya-border bg-white text-moolya-text focus:outline-none"
                  />
                </div>
                <div>
                  <label className="block text-moolya-text font-bold mb-1">Search Keywords</label>
                  <input
                    type="text"
                    disabled
                    value={shopperResponse.intent.normalized_search_query}
                    className="w-full px-3 py-2 rounded-xl border border-moolya-border bg-white/60 text-moolya-muted"
                  />
                </div>
              </div>
              <div className="flex justify-end pt-1">
                <button
                  onClick={() => executeSearch(query, budgetMax)}
                  className="px-4 py-2 rounded-full bg-moolya-purple hover:bg-moolya-purple-hover text-white font-bold transition"
                >
                  Apply & Re-evaluate
                </button>
              </div>
            </div>
          )}

          {/* Results Grid */}
          <div className="space-y-3">
            {profileError && (
              <p className="rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
                Profile storage issue: {profileError}
              </p>
            )}
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-extrabold text-moolya-text tracking-tight">
                Recommended Products ({shopperResponse.ranked_results.length})
              </h2>
              <span className="text-xs text-moolya-muted">
                Request time: {shopperResponse.search_latency_ms}ms • Non-sponsored ranking
              </span>
            </div>

            {shopperResponse.ranked_results.length === 0 ? (
              <div className="rounded-2xl border border-moolya-border bg-white p-8 text-center shadow-moolya-card">
                <h3 className="font-bold text-moolya-text">No matching products found</h3>
                <p className="mt-2 text-sm text-moolya-muted">
                  {shopperResponse.offers_scanned > 0
                    ? `${shopperResponse.offers_scanned} offers were checked, but none matched all your requirements. Try increasing your budget or simplifying the search.`
                    : "No offers were returned for this search. Try a broader query or check the provider connections in Diagnostics."}
                </p>
                {shopperResponse.filtered_out_count > 0 && (
                  <p className="mt-2 text-xs text-moolya-muted">
                    {shopperResponse.filtered_out_count} candidates did not meet the search constraints.
                  </p>
                )}
              </div>
            ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
              {shopperResponse.ranked_results.map((rankedItem: RankedProduct, idx: number) => {
                const p = rankedItem.product;
                const isLive = p.provider !== "demo_marketplace";
                const redirectUrl = api.buildRedirectUrl(p.product_url, p.provider, p.id);
                const isSaved = isProductSaved(profile, p.id);
                const cardOffer = profileReady ? getMatchingCardOffer(p, profile) : null;

                // Distinct recommendation badge
                const badgeLabel =
                  idx === 0
                    ? "BEST FIT"
                    : p.price === Math.min(...shopperResponse.ranked_results.map((r) => r.product.price))
                    ? "LOWEST LISTED PRICE"
                    : "BEST VALUE";

                return (
                  <div
                    key={p.id}
                    className="bg-white rounded-card border border-moolya-border p-5 shadow-moolya-card hover:shadow-moolya-hover transition flex flex-col justify-between space-y-4"
                  >
                    <div className="space-y-3">
                      {/* Top Badges */}
                      <div className="flex items-center justify-between gap-2 text-xs">
                        <span className="px-2.5 py-0.5 rounded-full font-extrabold text-[10px] tracking-wider uppercase bg-moolya-lavender text-moolya-purple border border-moolya-border">
                          {badgeLabel}
                        </span>
                        <div className="flex items-center gap-2">
                          <span
                            className={`text-[10px] px-2 py-0.5 rounded-full font-medium ${
                              isLive
                                ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                                : "bg-moolya-bg text-moolya-muted border border-moolya-border"
                            }`}
                          >
                            {isLive ? "Live Offer" : "Demo Data"}
                          </span>
                          <button
                            type="button"
                            onClick={() => handleToggleSavedProduct(p)}
                            disabled={!profileReady || Boolean(profileError)}
                            aria-pressed={isSaved}
                            aria-label={isSaved ? `Remove ${p.title} from liked products` : `Like ${p.title}`}
                            title={isSaved ? "Remove from profile" : "Save to profile"}
                            className={`inline-flex items-center gap-1 rounded-full border px-2 py-1 text-[10px] font-semibold transition disabled:cursor-not-allowed disabled:opacity-50 ${
                              isSaved
                                ? "border-rose-200 bg-rose-50 text-rose-700"
                                : "border-moolya-border text-moolya-muted hover:bg-moolya-lavender hover:text-moolya-purple"
                            }`}
                          >
                            <Heart className={`h-3.5 w-3.5 ${isSaved ? "fill-current" : ""}`} />
                            {isSaved ? "Liked" : "Like"}
                          </button>
                        </div>
                      </div>
                      {/* Image & Details */}
                      <div className="flex space-x-3.5">
                        {p.image_url ? (
                          <img
                            src={p.image_url}
                            alt={p.title}
                            className="w-20 h-20 object-contain rounded-xl border border-moolya-border p-1 bg-white shrink-0"
                          />
                        ) : (
                          <div className="w-20 h-20 rounded-xl bg-moolya-bg border border-moolya-border flex items-center justify-center text-moolya-muted text-xs shrink-0">
                            No Photo
                          </div>
                        )}
                        <div>
                          <div className="text-[10px] font-bold text-moolya-muted uppercase tracking-wider">
                            {p.brand || "Verified Brand"}
                          </div>
                          <h3 className="text-sm font-bold text-moolya-text line-clamp-2 leading-snug">
                            {p.title}
                          </h3>
                          <div className="text-xs text-moolya-muted mt-1 flex items-center">
                            <span className="font-semibold text-moolya-text">{p.merchant_name}</span>
                            {p.rating && (
                              <span className="ml-2 flex items-center text-amber-500 font-bold text-[11px]">
                                <Star className="w-3 h-3 fill-amber-400 text-amber-400 mr-0.5" />
                                {p.rating.toFixed(1)}
                              </span>
                            )}
                          </div>
                        </div>
                      </div>

                      {/* Price Row */}
                      <div className="pt-2 border-t border-moolya-border/60 flex items-baseline justify-between">
                        <div>
                          <span className="text-xl font-extrabold text-moolya-text">
                            ₹{p.price.toLocaleString("en-IN")}
                          </span>
                          {p.original_price && p.original_price > p.price && (
                            <span className="ml-2 text-xs text-moolya-muted line-through">
                              ₹{p.original_price.toLocaleString("en-IN")}
                            </span>
                          )}
                        </div>
                        {rankedItem.budget_fit ? (
                          <span className="text-[10px] text-emerald-800 bg-emerald-50 px-2 py-0.5 rounded-full font-bold">
                            Within Budget
                          </span>
                        ) : (
                          <span className="text-[10px] text-rose-800 bg-rose-50 px-2 py-0.5 rounded-full font-bold">
                            Over Budget
                          </span>
                        )}
                      </div>

                      {cardOffer && (
                        <div className="flex items-start gap-2 rounded-xl border border-emerald-200 bg-emerald-50 p-2.5 text-[11px] text-emerald-900">
                          <CreditCard className="mt-0.5 h-3.5 w-3.5 shrink-0" />
                          <div>
                            <span className="font-bold">
                              Verified {profile.card_issuer} {profile.card_type} card offer
                            </span>
                            <p className="mt-0.5">{cardOffer}</p>
                          </div>
                        </div>
                      )}

                      {/* Why Moolya Recommends this */}
                      {rankedItem.why_recommended && (
                        <div className="p-2.5 rounded-xl bg-moolya-bg border border-moolya-border text-[11px] text-moolya-muted">
                          <span className="font-bold text-moolya-purple">Moolya Analysis: </span>
                          {rankedItem.why_recommended}
                        </div>
                      )}
                    </div>

                    {/* Footer Action: Outbound Redirect */}
                    <div className="pt-3 border-t border-moolya-border/60 flex items-center justify-between">
                      <span className="text-[10px] text-moolya-muted flex items-center">
                        <Clock className="w-3 h-3 mr-1" />
                        {p.retrieved_at
                          ? new Date(p.retrieved_at).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })
                          : "Offer retrieved"}
                      </span>
                      <a
                        href={redirectUrl}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="px-3.5 py-1.5 rounded-full bg-moolya-purple hover:bg-moolya-purple-hover text-white text-xs font-bold flex items-center space-x-1 transition shadow-xs"
                      >
                        <span>Visit {p.merchant_name}</span>
                        <ExternalLink className="w-3 h-3 ml-0.5" />
                      </a>
                    </div>
                  </div>
                );
              })}
            </div>
            )}
          </div>
        </section>
      )}
    </div>
  );
}
