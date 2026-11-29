export type PriorityWeights = Record<string, number>;

export interface GnaniLanguage {
  code: string;
  name: string;
  script: string;
}

export const GNANI_10_LANGUAGES: GnaniLanguage[] = [
  { code: "hi-IN", name: "Hindi", script: "हिंदी" },
  { code: "en-IN", name: "English (India)", script: "English" },
  { code: "ta-IN", name: "Tamil", script: "தமிழ்" },
  { code: "te-IN", name: "Telugu", script: "తెలుగు" },
  { code: "kn-IN", name: "Kannada", script: "ಕನ್ನಡ" },
  { code: "bn-IN", name: "Bengali", script: "বাংলা" },
  { code: "mr-IN", name: "Marathi", script: "मराठी" },
  { code: "gu-IN", name: "Gujarati", script: "ગુજરાતી" },
  { code: "ml-IN", name: "Malayalam", script: "മലയാളം" },
  { code: "pa-IN", name: "Punjabi", script: "ਪੰਜਾਬੀ" },
];

export interface ShoppingIntent {
  raw_query: string;
  category: string;
  product_type?: string | null;
  budget_min?: number | null;
  budget_max?: number | null;
  currency: string;
  brand_preferences: string[];
  hard_constraints: string[];
  soft_preferences: string[];
  priorities: PriorityWeights;
  excluded_attributes: string[];
  language: string;
  normalized_search_query: string;
  clarification_needed: boolean;
  clarification_question?: string | null;
}

export interface ProductOffer {
  id: string;
  provider: string;
  provider_product_id: string;
  title: string;
  brand?: string | null;
  model?: string | null;
  category: string;
  price: number;
  currency: string;
  original_price?: number | null;
  discount_percentage?: number | null;
  card_offer_text?: string | null;
  rating?: number | null;
  review_count?: number | null;
  merchant_name: string;
  product_url: string;
  image_url?: string | null;
  availability: boolean;
  shipping_cost?: number | null;
  delivery_timeline?: string | null;
  variant_attributes: Record<string, string>;
  specifications: Record<string, string>;
  is_sponsored: boolean;
  retrieved_at: string;
  score?: number;
}

export interface SameProductMerchantOffer {
  merchant_name: string;
  provider: string;
  price: number;
  original_price?: number | null;
  product_url: string;
  availability: boolean;
  shipping_cost?: number | null;
  delivery_timeline?: string | null;
  rating?: number | null;
  review_count?: number | null;
  retrieved_at: string;
}

export interface ValueExplanation {
  headline: string;
  verdict: string;
  verified_spec_highlights: string[];
  trade_offs: string[];
  deal_breaker_alerts: string[];
  who_should_buy: string;
  who_should_avoid: string;
  merchant_spread_summary: string;
  confidence_score: number;
  explanation_language: string;
}

export interface ComparisonGroup {
  model_identity: string;
  brand?: string | null;
  title: string;
  category: string;
  image_url?: string | null;
  specifications: Record<string, string>;
  best_offer: ProductOffer;
  merchant_offers: SameProductMerchantOffer[];
  lowest_price: number;
  highest_price: number;
  merchant_spread_pct: number;
  composite_score: number;
  budget_fit: boolean;
  value_explanation?: ValueExplanation | null;
}

export interface RankedProduct {
  rank: number;
  product: ProductOffer;
  composite_score: number;
  budget_fit: boolean;
  score_breakdown: Record<string, number>;
  why_recommended?: string | null;
  drawbacks?: string[] | null;
  spec_highlights?: Record<string, string> | null;
}

export interface ShopperTurnResponse {
  session_id: string;
  search_id: string;
  intent: ShoppingIntent;
  clarification_needed: boolean;
  clarification_prompt?: string | null;
  total_candidates_found: number;
  offers_scanned: number;
  filtered_out_count: number;
  ranked_results: RankedProduct[];
  comparison_groups: ComparisonGroup[];
  summary: string;
  search_latency_ms: number;
  language: string;
}

export interface ProviderHealth {
  name: string;
  status: "ready" | "unavailable" | "disabled" | "degraded";
  enabled: boolean;
  circuit_breaker_open: boolean;
  consecutive_failures: number;
  last_used?: string | null;
  last_error?: string | null;
  live_mode: boolean;
}

export interface ProvidersStatusResponse {
  provider_id: string;
  display_name: string;
  status: string;
  healthy: boolean;
  is_demo?: boolean;
  total_sample_offers?: number;
  error?: string;
}

export interface SystemHealth {
  status: string;
  app_name: string;
  environment: string;
  live_marketplaces_active: boolean;
  active_providers: string[];
  active_providers_count: number;
  model_configured: string;
  serpapi_configured: boolean;
  amazon_configured: boolean;
  flipkart_configured: boolean;
  meesho_configured: boolean;
  gnani_configured: boolean;
  gemini_configured: boolean;
}

export interface DemandRadarInsight {
  id: string;
  cluster_name: string;
  category: string;
  anonymized_requests_count: number;
  unmet_need_summary: string;
  budget_sweet_spot_inr: string;
  common_priorities: string[];
  why_existing_catalog_fails: string;
  suggested_action_type: string;
  sample_evidence: string[];
  time_period: string;
  aggregation_threshold_met?: boolean;
}

export interface PulseOverviewResponse {
  source_context: "context_a_moolya_demand" | "context_b_storefront_intelligence";
  data_nature: "real_database" | "illustrative_demo_dataset";
  total_requests: number;
  unmatched_requests: number;
  unmatched_rate_pct: number;
  categories_demand: { category: string; count: number; share_pct: number }[];
  budget_distribution: { range_inr: string; count: number }[];
  top_missed_opportunities: { query_pattern: string; volume: number; primary_objection: string }[];
  buyer_objection_trends: { objection: string; frequency: number }[];
  recent_radar_insights: DemandRadarInsight[];
}

export interface ActionBriefSchema {
  id: string;
  source_insight_id: string;
  action_type: string;
  title: string;
  objective: string;
  evidence: string[];
  recommended_action: string;
  relevant_products: string[];
  content_payload: Record<string, any>;
  seller_approval_required: boolean;
  is_approved: boolean;
  status: string;
  created_at: string;
}
