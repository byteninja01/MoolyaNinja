import type { ProductOffer } from "@/types/api";

export type BankCardType = "credit" | "debit";

export interface SavedProduct extends ProductOffer {
  saved_at: string;
}

export interface ShoppingProfile {
  card_issuer: string;
  card_type: BankCardType;
  saved_products: SavedProduct[];
}

const STORAGE_KEY = "moolya.shopping-profile.v1";

export function createDefaultShoppingProfile(): ShoppingProfile {
  return {
    card_issuer: "IDFC FIRST Bank",
    card_type: "credit",
    saved_products: [],
  };
}

function isSavedProduct(value: unknown): value is SavedProduct {
  if (typeof value !== "object" || value === null) return false;
  const product = value as Record<string, unknown>;
  return (
    typeof product.id === "string" &&
    typeof product.provider === "string" &&
    typeof product.provider_product_id === "string" &&
    typeof product.title === "string" &&
    typeof product.category === "string" &&
    typeof product.price === "number" &&
    Number.isFinite(product.price) &&
    typeof product.currency === "string" &&
    typeof product.merchant_name === "string" &&
    typeof product.product_url === "string" &&
    typeof product.availability === "boolean" &&
    typeof product.saved_at === "string"
  );
}

export function loadShoppingProfile(): ShoppingProfile {
  const defaultProfile = createDefaultShoppingProfile();
  if (typeof window === "undefined") return defaultProfile;

  const stored = window.localStorage.getItem(STORAGE_KEY);
  if (!stored) return defaultProfile;

  const parsed: unknown = JSON.parse(stored);
  if (typeof parsed !== "object" || parsed === null) {
    throw new Error("Saved profile data is invalid.");
  }

  const profile = parsed as Record<string, unknown>;
  if (
    typeof profile.card_issuer !== "string" ||
    (profile.card_type !== "credit" && profile.card_type !== "debit") ||
    !Array.isArray(profile.saved_products) ||
    !profile.saved_products.every(isSavedProduct)
  ) {
    throw new Error("Saved profile data is invalid.");
  }

  return {
    card_issuer: profile.card_issuer,
    card_type: profile.card_type,
    saved_products: profile.saved_products,
  };
}

export function saveShoppingProfile(profile: ShoppingProfile): void {
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(profile));
}

export function isProductSaved(profile: ShoppingProfile, productId: string): boolean {
  return profile.saved_products.some((product) => product.id === productId);
}

export function toggleSavedProduct(
  profile: ShoppingProfile,
  product: ProductOffer
): ShoppingProfile {
  if (isProductSaved(profile, product.id)) {
    return {
      ...profile,
      saved_products: profile.saved_products.filter((saved) => saved.id !== product.id),
    };
  }

  return {
    ...profile,
    saved_products: [{ ...product, saved_at: new Date().toISOString() }, ...profile.saved_products],
  };
}

export function removeSavedProduct(
  profile: ShoppingProfile,
  productId: string
): ShoppingProfile {
  return {
    ...profile,
    saved_products: profile.saved_products.filter((product) => product.id !== productId),
  };
}

export function getMatchingCardOffer(
  product: ProductOffer,
  profile: ShoppingProfile
): string | null {
  const offer = product.card_offer_text?.trim();
  const issuer = profile.card_issuer.trim();
  if (!offer || !issuer) return null;

  const normalize = (value: string) => value.toLowerCase().replace(/[^a-z0-9]/g, "");
  const normalizedOffer = normalize(offer);
  if (!normalizedOffer.includes(normalize(issuer))) return null;
  if (!normalizedOffer.includes(profile.card_type)) return null;
  return offer;
}
