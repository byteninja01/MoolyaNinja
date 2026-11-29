import {
  ShopperTurnResponse,
  SystemHealth,
  ProvidersStatusResponse,
  PulseOverviewResponse,
  DemandRadarInsight,
  ActionBriefSchema,
} from "../types/api";

const API_BASE = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");

type BackendShopperTurn = {
  turn_id: string;
  session_id: string;
  original_query: string;
  intent: {
    category: string;
    product_type?: string | null;
    budget_min?: number | null;
    budget_max?: number | null;
    currency: string;
    brand_preferences: string[];
    hard_constraints: string[];
    soft_preferences: string[];
    priorities: Record<string, number>;
    excluded_attributes: string[];
    language: string;
    search_query: string;
    clarification_requirements: string[];
  };
  total_offers_retrieved: number;
  filtered_out_count: number;
  comparison_groups: {
    same_product_merchant_comparisons: Array<{
      entity_id: string;
      title: string;
      lowest_listed_price: number;
      best_merchant: string;
      offers: Array<{
        provider: string;
        price: number;
        shipping: number | null;
        shipping_known: boolean;
        product_url: string;
      }>;
    }>;
  };
  ranked_recommendations: Array<{
    entity_id: string;
    title: string;
    brand: string;
    model: string;
    category: string;
    variant_attributes: Record<string, unknown>;
    best_offer: {
      provider: string;
      provider_product_id: string;
      product_url: string;
      price_breakdown: {
        listed_price: number;
        shipping_cost: number | null;
        effective_price: number;
      };
      card_offer_text: string | null;
      rating: number | null;
      review_count: number | null;
      availability: string | null;
      image_url: string | null;
    };
    all_merchant_offers: Array<{
      provider: string;
      provider_product_id: string;
      product_url: string;
      price_breakdown: {
        listed_price: number;
        shipping_cost: number | null;
        effective_price: number;
      };
      card_offer_text: string | null;
      rating: number | null;
      review_count: number | null;
      availability: string | null;
      image_url: string | null;
    }>;
    overall_score: number;
    priority_scores: Record<string, number>;
    match_reasons: string[];
    missing_specifications: string[];
    evidence: Record<string, unknown>;
    compatible_with_constraints: boolean;
  }>;
  explanation: string;
  retrieval_timestamps: Record<string, string>;
};

function mapShopperTurn(turn: BackendShopperTurn, responseTimeMs: number): ShopperTurnResponse {
  const rankedResults = turn.ranked_recommendations.map((item, index) => {
    const toProduct = (offer: BackendShopperTurn["ranked_recommendations"][number]["best_offer"]) => ({
      id: item.entity_id,
      provider: offer.provider,
      provider_product_id: offer.provider_product_id,
      title: item.title,
      brand: item.brand,
      model: item.model,
      category: item.category,
      price: Number(offer.price_breakdown.listed_price),
      currency: turn.intent.currency,
      rating: offer.rating,
      review_count: offer.review_count,
      merchant_name: offer.provider,
      product_url: offer.product_url,
      card_offer_text: offer.card_offer_text,
      image_url: offer.image_url,
      availability: offer.availability === "in_stock",
      shipping_cost: offer.price_breakdown.shipping_cost,
      variant_attributes: Object.fromEntries(
        Object.entries(item.variant_attributes).map(([key, value]) => [key, String(value)])
      ),
      specifications: Object.fromEntries(
        Object.entries(item.evidence).map(([key, value]) => [key, typeof value === "string" ? value : JSON.stringify(value)])
      ),
      is_sponsored: false,
      retrieved_at: turn.retrieval_timestamps[offer.provider] || "",
    });

    return {
      rank: index + 1,
      product: toProduct(item.best_offer),
      composite_score: item.overall_score / 100,
      budget_fit: item.compatible_with_constraints,
      score_breakdown: item.priority_scores,
      why_recommended: item.match_reasons.join("; "),
      drawbacks: item.missing_specifications,
      spec_highlights: undefined,
    };
  });

  const comparisonGroups = turn.comparison_groups.same_product_merchant_comparisons.flatMap((group) => {
    const ranked = turn.ranked_recommendations.find((item) => item.entity_id === group.entity_id);
    if (!ranked) return [];
    const product = rankedResults.find((item) => item.product.id === group.entity_id)?.product;
    if (!product) return [];
    const merchantOffers = group.offers.map((offer) => ({
      merchant_name: offer.provider,
      provider: offer.provider,
      price: offer.price,
      product_url: offer.product_url,
      availability: true,
      shipping_cost: offer.shipping,
      retrieved_at: turn.retrieval_timestamps[offer.provider] || "",
    }));
    const prices = merchantOffers.map((offer) => offer.price);
    return [{
      model_identity: group.entity_id,
      brand: ranked.brand,
      title: group.title,
      category: ranked.category,
      image_url: product.image_url,
      specifications: product.specifications,
      best_offer: product,
      merchant_offers: merchantOffers,
      lowest_price: group.lowest_listed_price,
      highest_price: Math.max(...prices),
      merchant_spread_pct: group.lowest_listed_price
        ? ((Math.max(...prices) - group.lowest_listed_price) / group.lowest_listed_price) * 100
        : 0,
      composite_score: ranked.overall_score,
      budget_fit: ranked.compatible_with_constraints,
      value_explanation: null,
    }];
  });

  return {
    session_id: turn.session_id,
    search_id: turn.turn_id,
    intent: {
      raw_query: turn.original_query,
      category: turn.intent.category,
      product_type: turn.intent.product_type,
      budget_min: turn.intent.budget_min,
      budget_max: turn.intent.budget_max,
      currency: turn.intent.currency,
      brand_preferences: turn.intent.brand_preferences,
      hard_constraints: turn.intent.hard_constraints,
      soft_preferences: turn.intent.soft_preferences,
      priorities: turn.intent.priorities,
      excluded_attributes: turn.intent.excluded_attributes,
      language: turn.intent.language,
      normalized_search_query: turn.intent.search_query,
      clarification_needed: turn.intent.clarification_requirements.length > 0,
      clarification_question: turn.intent.clarification_requirements[0] || null,
    },
    clarification_needed: turn.intent.clarification_requirements.length > 0,
    clarification_prompt: turn.intent.clarification_requirements[0] || null,
    total_candidates_found: rankedResults.length,
    offers_scanned: turn.total_offers_retrieved,
    filtered_out_count: turn.filtered_out_count,
    ranked_results: rankedResults,
    comparison_groups: comparisonGroups,
    summary: turn.explanation,
    search_latency_ms: responseTimeMs,
    language: turn.intent.language,
  };
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE}${path}`;
  const headers = {
    "Content-Type": "application/json",
    ...options.headers,
  };

  const response = await fetch(url, { ...options, headers });
  if (!response.ok) {
    const errorText = await response.text();
    let detail = errorText;
    try {
      const parsed = JSON.parse(errorText);
      detail = parsed.detail || errorText;
    } catch {
      // Keep plain text
    }
    throw new Error(`API Error [${response.status}] ${path}: ${detail}`);
  }
  return response.json();
}

export const api = {
  // Shopper
  executeShopperTurn: async (
    query: string,
    sessionId?: string,
    language = "en-IN",
    budgetMax?: number
  ): Promise<ShopperTurnResponse> => {
    const startedAt = performance.now();
    const turn = await request<BackendShopperTurn>("/api/v1/shopper/turn", {
      method: "POST",
      body: JSON.stringify({
        query,
        session_id: sessionId,
        language,
        budget_max: budgetMax,
      }),
    });
    const response = mapShopperTurn(turn, Math.round(performance.now() - startedAt));
    window.sessionStorage.setItem(`moolya-turn:${response.search_id}`, JSON.stringify(response));
    return response;
  },

  getCompareData: async (searchId: string): Promise<ShopperTurnResponse> => {
    const cachedTurn = window.sessionStorage.getItem(`moolya-turn:${searchId}`);
    if (cachedTurn) {
      return JSON.parse(cachedTurn) as ShopperTurnResponse;
    }

    const search = await request<{ raw_query: string; session_id: string | null }>(
      `/api/v1/shopper/search/${encodeURIComponent(searchId)}`
    );
    return api.executeShopperTurn(search.raw_query, search.session_id || undefined);
  },

  // Voice
  transcribeAudio: async (
    audioBlob: Blob,
    language = "hi-IN"
  ): Promise<{ transcript: string; detected_language: string; filename: string; size_bytes: number; provider: string }> => {
    const formData = new FormData();
    const extension = audioBlob.type.includes("mp4")
      ? "m4a"
      : audioBlob.type.includes("ogg")
        ? "ogg"
        : audioBlob.type.includes("wav")
          ? "wav"
          : "webm";
    formData.append("audio", audioBlob, `recording.${extension}`);
    formData.append("language", language);

    const response = await fetch(`${API_BASE}/api/v1/voice/transcribe`, {
      method: "POST",
      body: formData,
    });
    if (!response.ok) {
      const errorText = await response.text();
      let detail = errorText;
      try {
        detail = JSON.parse(errorText).detail || errorText;
      } catch {
        // Keep plain text errors from the server.
      }
      throw new Error(`Transcription failed (${response.status}): ${detail}`);
    }
    return response.json();
  },

  synthesizeSpeech: async (
    text: string,
    language = "hi-IN",
    voice = "Shivani"
  ): Promise<Blob> => {
    const response = await fetch(`${API_BASE}/api/v1/voice/speak`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, language, voice }),
    });
    if (!response.ok) {
      throw new Error(`Speech synthesis failed with status ${response.status}`);
    }
    return response.blob();
  },

  // Observability & Diagnostics
  getHealth: async (): Promise<SystemHealth> => {
    const health = await request<{
      status: string;
      app_name: string;
      app_env: string;
      active_providers: string[];
      active_providers_count: number;
      model_configured: string;
      serpapi_configured: boolean;
      amazon_configured: boolean;
      flipkart_configured: boolean;
      meesho_configured: boolean;
      gnani_configured: boolean;
      gemini_configured: boolean;
    }>("/health");
    return {
      ...health,
      environment: health.app_env,
      live_marketplaces_active: health.active_providers.some((provider) => provider !== "demo_marketplace"),
    };
  },

  getProvidersStatus: async (): Promise<ProvidersStatusResponse[]> => {
    return request<ProvidersStatusResponse[]>("/api/v1/providers/status");
  },

  // Pulse & Radar
  getPulseOverview: async (
    context: "context_a" | "context_b" = "context_a"
  ): Promise<PulseOverviewResponse> => {
    const backendContext = context === "context_b"
      ? "connected_seller_storefront"
      : "aggregated_moolya_shopping_intent";
    const [overview, radar] = await Promise.all([
      request<{
        total_requests: number;
        unmatched_requests: number;
        top_categories: Array<{ category: string; requests: number; share_pct: number }>;
        budget_distribution: Array<{ range: string; count: number }>;
        top_product_opportunities: Array<{ title: string; demand_score: number }>;
        explicit_purchase_objections: Array<{ objection: string; count: number }>;
        data_context: string;
        is_demo_dataset: boolean;
      }>(`/api/v1/pulse/overview?context=${backendContext}`),
      api.getRadarInsights(),
    ]);
    return {
      source_context: context === "context_b"
        ? "context_b_storefront_intelligence"
        : "context_a_moolya_demand",
      data_nature: overview.is_demo_dataset ? "illustrative_demo_dataset" : "real_database",
      total_requests: overview.total_requests,
      unmatched_requests: overview.unmatched_requests,
      unmatched_rate_pct: overview.total_requests
        ? Number(((overview.unmatched_requests / overview.total_requests) * 100).toFixed(1))
        : 0,
      categories_demand: overview.top_categories.map((item) => ({
        category: item.category,
        count: item.requests,
        share_pct: item.share_pct,
      })),
      budget_distribution: overview.budget_distribution.map((item) => ({
        range_inr: item.range,
        count: item.count,
      })),
      top_missed_opportunities: overview.top_product_opportunities.map((item) => ({
        query_pattern: item.title,
        volume: item.demand_score,
        primary_objection: "",
      })),
      buyer_objection_trends: overview.explicit_purchase_objections.map((item) => ({
        objection: item.objection,
        frequency: item.count,
      })),
      recent_radar_insights: radar.insights,
    };
  },

  getRadarInsights: async (category?: string): Promise<{ total: number; insights: DemandRadarInsight[] }> => {
    const query = category ? `?category=${encodeURIComponent(category)}` : "";
    const response = await request<{ total_eligible_signals: number; insights: Array<{
      id: string;
      title: string;
      category: string;
      budget_preference: string;
      anonymized_requests_count: number;
      time_period: string;
      common_preferences: string[];
      unmet_reason: string;
      supporting_evidence: string[];
      suggested_action: string;
      aggregation_threshold_met: boolean;
    }> }>(`/api/v1/pulse/insights${query}`);
    const insights = response.insights
      .filter((insight) => !category || insight.category === category)
      .map((insight) => ({
        id: insight.id,
        cluster_name: insight.title,
        category: insight.category,
        anonymized_requests_count: insight.anonymized_requests_count,
        unmet_need_summary: insight.unmet_reason,
        budget_sweet_spot_inr: insight.budget_preference,
        common_priorities: insight.common_preferences,
        why_existing_catalog_fails: insight.unmet_reason,
        sample_evidence: insight.supporting_evidence,
        suggested_action_type: insight.suggested_action,
        time_period: insight.time_period,
        aggregation_threshold_met: insight.aggregation_threshold_met,
      }));
    return { total: insights.length, insights };
  },

  getRadarInsightById: async (id: string): Promise<DemandRadarInsight> => {
    const insight = await request<{
      id: string;
      title: string;
      category: string;
      budget_preference: string;
      anonymized_requests_count: number;
      time_period: string;
      common_preferences: string[];
      unmet_reason: string;
      supporting_evidence: string[];
      suggested_action: string;
      aggregation_threshold_met: boolean;
    }>(`/api/v1/pulse/insights/${encodeURIComponent(id)}`);
    return {
      id: insight.id,
      cluster_name: insight.title,
      category: insight.category,
      anonymized_requests_count: insight.anonymized_requests_count,
      unmet_need_summary: insight.unmet_reason,
      budget_sweet_spot_inr: insight.budget_preference,
      common_priorities: insight.common_preferences,
      why_existing_catalog_fails: insight.unmet_reason,
      suggested_action_type: insight.suggested_action,
      sample_evidence: insight.supporting_evidence,
      time_period: insight.time_period,
      aggregation_threshold_met: insight.aggregation_threshold_met ?? true,
    };
  },

  // Actions
  getActions: async (status?: string): Promise<{ total: number; briefs: ActionBriefSchema[] }> => {
    const allBriefs = await request<ActionBriefSchema[]>("/api/v1/actions");
    const briefs = status
      ? allBriefs.filter((brief) => brief.status.toLowerCase() === status.toLowerCase())
      : allBriefs;
    return { total: briefs.length, briefs };
  },

  generateActionFromInsight: async (insightId: string): Promise<ActionBriefSchema> => {
    return request<ActionBriefSchema>("/api/v1/actions/generate", {
      method: "POST",
      body: JSON.stringify({ insight_id: insightId }),
    });
  },

  updateActionStatus: async (
    id: string,
    status: string
  ): Promise<ActionBriefSchema> => {
    const updates = status === "Approved"
      ? { status, is_approved: true }
      : { status };
    return request<ActionBriefSchema>(`/api/v1/actions/${id}`, {
      method: "PATCH",
      body: JSON.stringify(updates),
    });
  },

  exportAction: async (id: string): Promise<{ export_timestamp: string; brief: ActionBriefSchema }> => {
    return request<{ export_timestamp: string; brief: ActionBriefSchema }>(`/api/v1/actions/${id}/export`);
  },

  // Redirect Link Helper
  buildRedirectUrl: (targetUrl: string, merchant: string, productId: string): string => {
    const params = new URLSearchParams({
      url: targetUrl,
      provider: merchant,
      entity_id: productId,
    });
    return `${API_BASE}/api/v1/shopper/redirect?${params.toString()}`;
  },
};
