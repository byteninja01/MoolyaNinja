"use client";

import React, { useState, useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  Volume2,
  VolumeX,
  ExternalLink,
  ShieldCheck,
  AlertTriangle,
  CheckCircle,
  Store,
  Layers,
  Sparkles,
  Award,
  ChevronDown,
  ChevronUp,
  Tag,
  Star,
  Heart,
  CreditCard,
} from "lucide-react";
import { api } from "@/lib/api";
import { ShopperTurnResponse, ComparisonGroup, SameProductMerchantOffer, RankedProduct } from "@/types/api";
import {
  createDefaultShoppingProfile,
  getMatchingCardOffer,
  isProductSaved,
  loadShoppingProfile,
  saveShoppingProfile,
  ShoppingProfile,
  toggleSavedProduct,
} from "@/lib/profile";

export default function ComparePage() {
  const params = useParams();
  const router = useRouter();
  const searchId = params?.search_id as string;

  const [data, setData] = useState<ShopperTurnResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Audio Playback State (Gnani TTS)
  const [isPlayingAudio, setIsPlayingAudio] = useState(false);
  const [audioLoading, setAudioLoading] = useState(false);
  const [profile, setProfile] = useState<ShoppingProfile>(createDefaultShoppingProfile);
  const [profileReady, setProfileReady] = useState(false);
  const [profileError, setProfileError] = useState<string | null>(null);

  // Expanded groups tracking
  const [expandedGroupId, setExpandedGroupId] = useState<number | null>(0);

  useEffect(() => {
    try {
      setProfile(loadShoppingProfile());
    } catch (loadError) {
      setProfileError(loadError instanceof Error ? loadError.message : "Could not load your profile.");
    } finally {
      setProfileReady(true);
    }
  }, []);

  useEffect(() => {
    const fetchCompareData = async () => {
      setLoading(true);
      try {
        if (!searchId || searchId === "latest") {
          // If no searchId or "latest", run a default high-value sample query to immediately demonstrate product functionality
          const res = await api.executeShopperTurn("25000 budget best camera and battery phone", undefined, "hi-IN", 25000);
          setData(res);
        } else {
          const res = await api.getCompareData(searchId);
          setData(res);
        }
      } catch (e: any) {
        // Fallback to sample turn if search id expired or not found
        try {
          const res = await api.executeShopperTurn("best smartphone under 25000", undefined, "en-IN", 25000);
          setData(res);
        } catch (innerErr: any) {
          setError(innerErr.message || "Failed to load comparison data.");
        }
      } finally {
        setLoading(false);
      }
    };
    fetchCompareData();
  }, [searchId]);

  const handlePlayVoiceVerdict = async (textToSpeak: string) => {
    if (isPlayingAudio) {
      setIsPlayingAudio(false);
      return;
    }
    setAudioLoading(true);
    try {
      const blob = await api.synthesizeSpeech(
        textToSpeak,
        data?.language || "hi-IN",
        "Shivani"
      );
      const url = URL.createObjectURL(blob);
      const audio = new Audio(url);
      audio.onended = () => setIsPlayingAudio(false);
      audio.play();
      setIsPlayingAudio(true);
    } catch (e: any) {
      console.error("Audio synthesis error:", e);
    } finally {
      setAudioLoading(false);
    }
  };

  const handleToggleSavedProduct = (product: RankedProduct["product"]) => {
    try {
      const updatedProfile = toggleSavedProduct(profile, product);
      saveShoppingProfile(updatedProfile);
      setProfile(updatedProfile);
      setProfileError(null);
    } catch (saveError) {
      setProfileError(saveError instanceof Error ? saveError.message : "Could not save this product.");
    }
  };

  if (loading) {
    return (
      <div className="py-24 text-center space-y-4">
        <div className="w-10 h-10 border-3 border-moolya-purple border-t-transparent rounded-full animate-spin mx-auto" />
        <h2 className="text-base font-extrabold text-moolya-text tracking-tight">
          Loading Multi-Store Value Comparison...
        </h2>
        <p className="text-xs text-moolya-muted">Evaluating live merchant offers and verified spec evidence.</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="py-20 max-w-lg mx-auto text-center space-y-4">
        <div className="p-4 bg-rose-50 border border-rose-200 text-rose-800 rounded-2xl text-xs font-semibold">
          {error || "Comparison session not available."}
        </div>
        <Link
          href="/"
          className="inline-flex items-center space-x-2 text-moolya-purple hover:text-moolya-purple-deep font-bold text-xs"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>Return to Moolya Explore</span>
        </Link>
      </div>
    );
  }

  const comparisonGroups = data.comparison_groups || [];
  const primaryGroup = comparisonGroups[0];
  const lowestListedPriceAcrossAll = Math.min(
    ...data.ranked_results.map((r) => r.product.price)
  );

  return (
    <div className="space-y-10 pb-20">
      {/* Header & Intent Summary */}
      <div className="space-y-4">
        <Link
          href="/"
          className="inline-flex items-center space-x-1.5 text-xs font-semibold text-moolya-muted hover:text-moolya-purple transition"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Explore</span>
        </Link>

        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-moolya-border pb-5">
          <div>
            <div className="inline-flex items-center space-x-1.5 px-3 py-0.5 rounded-full bg-moolya-lavender border border-moolya-border text-moolya-purple text-[10px] font-extrabold uppercase tracking-wider mb-1">
              Multi-Store Value Intelligence
            </div>
            <h1 className="text-2xl sm:text-4xl font-extrabold tracking-tight text-moolya-text">
              Product & Store Comparison
            </h1>
          </div>

          {/* Gnani Voice Audio Playback Button */}
          {primaryGroup?.value_explanation && (
            <button
              onClick={() =>
                handlePlayVoiceVerdict(
                  `${primaryGroup.value_explanation?.headline}. ${primaryGroup.value_explanation?.verdict}. Who should buy: ${primaryGroup.value_explanation?.who_should_buy}`
                )
              }
              disabled={audioLoading}
              className={`flex items-center space-x-2 px-5 py-2.5 rounded-full text-xs font-bold transition shadow-sm ${
                isPlayingAudio
                  ? "bg-rose-600 hover:bg-rose-700 text-white animate-pulse"
                  : "bg-moolya-purple hover:bg-moolya-purple-hover text-white"
              }`}
            >
              {isPlayingAudio ? (
                <>
                  <VolumeX className="w-4 h-4" />
                  <span>Stop Voice Verdict</span>
                </>
              ) : (
                <>
                  <Volume2 className="w-4 h-4" />
                  <span>{audioLoading ? "Synthesizing Voice..." : "Listen to Moolya Verdict"}</span>
                </>
              )}
            </button>
          )}
        </div>

        {/* Compact Intent Summary Bar */}
        <div className="bg-white rounded-2xl border border-moolya-border p-3.5 shadow-moolya-sm flex flex-wrap items-center justify-between gap-2 text-xs">
          <div className="flex flex-wrap items-center gap-2">
            <span className="font-bold text-moolya-muted uppercase text-[10px] tracking-wider">
              Search Intent:
            </span>
            <span className="px-3 py-1 rounded-full bg-moolya-lavender text-moolya-purple font-bold capitalize">
              {data.intent.category}
            </span>
            <span className="px-3 py-1 rounded-full bg-moolya-bg text-moolya-text border border-moolya-border font-medium">
              Budget: {data.intent.budget_max ? `₹${data.intent.budget_max.toLocaleString("en-IN")}` : "Flexible"}
            </span>
            {data.intent.brand_preferences.length > 0 && (
              <span className="px-3 py-1 rounded-full bg-moolya-bg text-moolya-text border border-moolya-border font-medium">
                Brands: {data.intent.brand_preferences.join(", ")}
              </span>
            )}
          </div>

          <Link
            href="/"
            className="text-moolya-purple hover:text-moolya-purple-deep font-bold text-xs"
          >
            Edit Request
          </Link>
        </div>
      </div>

      {/* Section 1: Same-Product Multi-Merchant Comparison */}
      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <Store className="w-5 h-5 text-moolya-purple" />
            <h2 className="text-lg font-extrabold text-moolya-text tracking-tight">
              Same-Product Store Comparison: Where to Buy
            </h2>
          </div>
          <span className="text-xs text-moolya-muted">
            Verified listed prices • Zero invented discounts
          </span>
        </div>

        <div className="space-y-5">
          {comparisonGroups.map((group: ComparisonGroup, idx: number) => {
            const isExpanded = expandedGroupId === idx;

            return (
              <div
                key={idx}
                className="bg-white rounded-card-lg border border-moolya-border shadow-moolya-card overflow-hidden transition"
              >
                {/* Header Summary */}
                <div className="p-5 bg-white flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-moolya-border">
                  <div className="flex items-center space-x-3.5">
                    {group.image_url ? (
                      <img
                        src={group.image_url}
                        alt={group.title}
                        className="w-14 h-14 object-contain rounded-xl bg-moolya-bg border border-moolya-border p-1 shrink-0"
                      />
                    ) : (
                      <div className="w-14 h-14 rounded-xl bg-moolya-bg border border-moolya-border flex items-center justify-center text-moolya-muted text-xs shrink-0">
                        No Photo
                      </div>
                    )}
                    <div>
                      <div className="text-[10px] font-bold uppercase tracking-wider text-moolya-purple">
                        {group.brand || "Verified Brand"}
                      </div>
                      <h3 className="text-sm sm:text-base font-extrabold text-moolya-text line-clamp-1">
                        {group.title}
                      </h3>
                      <div className="text-xs text-moolya-muted mt-0.5">
                        Found across {group.merchant_offers.length} verified merchant source{group.merchant_offers.length > 1 ? "s" : ""}
                      </div>
                    </div>
                  </div>

                  <div className="flex items-center space-x-4 self-end sm:self-center">
                    <div className="text-right">
                      <div className="text-[10px] uppercase font-bold text-moolya-muted">Lowest Listed</div>
                      <div className="text-lg font-extrabold text-emerald-700">
                        ₹{group.lowest_price.toLocaleString("en-IN")}
                      </div>
                    </div>

                    <button
                      onClick={() => setExpandedGroupId(isExpanded ? null : idx)}
                      className="p-2 rounded-full bg-moolya-lavender text-moolya-purple hover:bg-moolya-purple hover:text-white transition"
                    >
                      {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                    </button>
                  </div>
                </div>

                {/* Multi-Merchant Table */}
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="bg-moolya-bg text-moolya-muted uppercase tracking-wider font-bold border-b border-moolya-border">
                      <tr>
                        <th className="py-3 px-5">Merchant Store</th>
                        <th className="py-3 px-5">Listed Price</th>
                        <th className="py-3 px-5">Delivery & Shipping</th>
                        <th className="py-3 px-5">Provider</th>
                        <th className="py-3 px-5 text-right">Direct Store Link</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-moolya-border text-moolya-text font-medium">
                      {group.merchant_offers.map((offer: SameProductMerchantOffer, oIdx: number) => {
                        const isLowest = offer.price === group.lowest_price;
                        const redirectUrl = api.buildRedirectUrl(
                          offer.product_url,
                          offer.provider,
                          group.best_offer.id
                        );

                        return (
                          <tr
                            key={oIdx}
                            className={`hover:bg-moolya-lavender/30 transition ${
                              isLowest ? "bg-emerald-50/40" : ""
                            }`}
                          >
                            <td className="py-3.5 px-5 font-bold text-moolya-text flex items-center space-x-2">
                              <span>{offer.merchant_name}</span>
                              {isLowest && (
                                <span className="text-[10px] bg-emerald-100 text-emerald-800 font-extrabold px-2 py-0.5 rounded-full border border-emerald-300">
                                  LOWEST LISTED PRICE
                                </span>
                              )}
                            </td>
                            <td className="py-3.5 px-5">
                              <span className="font-extrabold text-sm text-moolya-text">
                                ₹{offer.price.toLocaleString("en-IN")}
                              </span>
                              {offer.original_price && offer.original_price > offer.price && (
                                <span className="ml-2 text-moolya-muted line-through text-[11px]">
                                  ₹{offer.original_price.toLocaleString("en-IN")}
                                </span>
                              )}
                            </td>
                            <td className="py-3.5 px-5 text-moolya-muted">
                              {offer.delivery_timeline || "Standard Shipping"} •{" "}
                              {offer.shipping_cost === 0
                                ? "Free Shipping"
                                : offer.shipping_cost
                                ? `+₹${offer.shipping_cost}`
                                : "Delivery terms apply"}
                            </td>
                            <td className="py-3.5 px-5 capitalize text-moolya-muted">
                              {offer.provider}
                            </td>
                            <td className="py-3.5 px-5 text-right">
                              <a
                                href={redirectUrl}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="inline-flex items-center space-x-1 px-4 py-1.5 rounded-full bg-moolya-purple hover:bg-moolya-purple-hover text-white font-bold text-xs transition shadow-xs"
                              >
                                <span>Go to Store</span>
                                <ExternalLink className="w-3 h-3 ml-0.5" />
                              </a>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>

                {/* Expandable "Why Moolya recommends this" Section */}
                {isExpanded && group.value_explanation && (
                  <div className="p-6 bg-moolya-bg border-t border-moolya-border space-y-4 text-xs">
                    <div className="flex items-center space-x-2">
                      <Sparkles className="w-4 h-4 text-moolya-purple" />
                      <span className="font-extrabold text-sm text-moolya-text">
                        Why Moolya Recommends This: {group.value_explanation.headline}
                      </span>
                    </div>
                    <p className="text-moolya-muted leading-relaxed font-medium">
                      {group.value_explanation.verdict}
                    </p>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
                      {/* Verified Highlights */}
                      <div className="p-4 bg-white rounded-2xl border border-moolya-border shadow-xs space-y-2">
                        <span className="font-extrabold text-emerald-800 text-xs flex items-center">
                          <CheckCircle className="w-3.5 h-3.5 mr-1.5 text-emerald-600" />
                          Verified Spec Highlights
                        </span>
                        <ul className="space-y-1 text-moolya-muted">
                          {group.value_explanation.verified_spec_highlights.map((h, i) => (
                            <li key={i}>• {h}</li>
                          ))}
                        </ul>
                      </div>

                      {/* Trade-offs & Deal Breakers */}
                      <div className="p-4 bg-white rounded-2xl border border-moolya-border shadow-xs space-y-2">
                        <span className="font-extrabold text-amber-800 text-xs flex items-center">
                          <AlertTriangle className="w-3.5 h-3.5 mr-1.5 text-amber-600" />
                          Trade-Offs & Alerts
                        </span>
                        <ul className="space-y-1 text-moolya-muted">
                          {group.value_explanation.trade_offs.map((t, i) => (
                            <li key={i}>• {t}</li>
                          ))}
                        </ul>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </section>

      {/* Section 2: Different-Product Value Comparison Cards */}
      <section className="space-y-4 pt-6 border-t border-moolya-border">
        <div className="flex items-center space-x-2">
          <Layers className="w-5 h-5 text-moolya-purple" />
          <h2 className="text-lg font-extrabold text-moolya-text tracking-tight">
            Cross-Model Value Comparison
          </h2>
        </div>

        {profileError && (
          <p className="rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
            Profile storage issue: {profileError}
          </p>
        )}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
          {data.ranked_results.slice(0, 3).map((ranked: RankedProduct, idx: number) => {
            const p = ranked.product;
            const isLowestPrice = p.price === lowestListedPriceAcrossAll;
            const badgeLabel =
              idx === 0
                ? "BEST FIT"
                : isLowestPrice
                ? "LOWEST LISTED PRICE"
                : "BEST VALUE";

            const redirectUrl = api.buildRedirectUrl(p.product_url, p.provider, p.id);
            const isSaved = isProductSaved(profile, p.id);
            const cardOffer = profileReady ? getMatchingCardOffer(p, profile) : null;

            return (
              <div
                key={p.id}
                className="bg-white rounded-card-lg border border-moolya-border p-5 shadow-moolya-card hover:shadow-moolya-hover transition flex flex-col justify-between space-y-4"
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between gap-2 text-xs">
                    <span className="px-3 py-1 rounded-full font-extrabold text-[10px] tracking-wider uppercase bg-moolya-lavender text-moolya-purple border border-moolya-border">
                      {badgeLabel}
                    </span>
                    <div className="flex items-center gap-2">
                      <span className="text-[11px] font-bold text-moolya-muted">
                        Rank #{ranked.rank}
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

                  <h3 className="font-extrabold text-moolya-text text-sm line-clamp-2 leading-snug">
                    {p.title}
                  </h3>

                  <div className="text-2xl font-extrabold text-moolya-text">
                    ₹{p.price.toLocaleString("en-IN")}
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

                  {/* Attribute Score Breakdown */}
                  <div className="space-y-1.5 text-xs pt-3 border-t border-moolya-border/60">
                    <div className="font-bold text-moolya-text text-[11px] uppercase tracking-wider mb-1">
                      Score Breakdown
                    </div>
                    {Object.entries(ranked.score_breakdown).map(([dim, score]) => (
                      <div key={dim} className="flex justify-between text-moolya-muted text-[11px]">
                        <span className="capitalize">{dim}</span>
                        <span className="font-bold text-moolya-text">{(score * 100).toFixed(0)}%</span>
                      </div>
                    ))}
                  </div>

                  {ranked.why_recommended && (
                    <div className="p-3 bg-moolya-bg rounded-xl border border-moolya-border text-[11px] text-moolya-muted">
                      <span className="font-bold text-moolya-purple">Moolya Analysis: </span>
                      {ranked.why_recommended}
                    </div>
                  )}
                </div>

                <div className="pt-3 border-t border-moolya-border/60">
                  <a
                    href={redirectUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="w-full py-2.5 rounded-full bg-moolya-purple hover:bg-moolya-purple-hover text-white text-xs font-bold flex items-center justify-center space-x-1 transition shadow-xs"
                  >
                    <span>Visit on {p.merchant_name}</span>
                    <ExternalLink className="w-3.5 h-3.5 ml-1" />
                  </a>
                </div>
              </div>
            );
          })}
        </div>
      </section>
    </div>
  );
}
