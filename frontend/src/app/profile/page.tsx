"use client";

import { useEffect, useState } from "react";
import { CreditCard, ExternalLink, Heart, Trash2 } from "lucide-react";
import { api } from "@/lib/api";
import {
  createDefaultShoppingProfile,
  getMatchingCardOffer,
  loadShoppingProfile,
  removeSavedProduct,
  saveShoppingProfile,
  ShoppingProfile,
} from "@/lib/profile";

export default function ProfilePage() {
  const [profile, setProfile] = useState<ShoppingProfile>(createDefaultShoppingProfile);
  const [cardIssuer, setCardIssuer] = useState(profile.card_issuer);
  const [cardType, setCardType] = useState<ShoppingProfile["card_type"]>(profile.card_type);
  const [isLoaded, setIsLoaded] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    try {
      const savedProfile = loadShoppingProfile();
      setProfile(savedProfile);
      setCardIssuer(savedProfile.card_issuer);
      setCardType(savedProfile.card_type);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Could not load your profile.");
    } finally {
      setIsLoaded(true);
    }
  }, []);

  const persistProfile = (nextProfile: ShoppingProfile, successMessage: string) => {
    try {
      saveShoppingProfile(nextProfile);
      setProfile(nextProfile);
      setMessage(successMessage);
      setError(null);
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : "Could not save your profile.");
      setMessage(null);
    }
  };

  const saveCardPreferences = () => {
    persistProfile(
      { ...profile, card_issuer: cardIssuer.trim(), card_type: cardType },
      "Card preference saved on this browser."
    );
  };

  const handleRemoveProduct = (productId: string) => {
    persistProfile(
      removeSavedProduct(profile, productId),
      "Product removed from your liked list."
    );
  };

  const handleResetProfile = () => {
    const defaultProfile = createDefaultShoppingProfile();
    persistProfile(defaultProfile, "Local profile reset.");
    setCardIssuer(defaultProfile.card_issuer);
    setCardType(defaultProfile.card_type);
  };

  return (
    <div className="mx-auto max-w-4xl space-y-8 pb-16">
      <header className="space-y-2">
        <div className="flex items-center gap-2 text-moolya-purple">
          <Heart className="h-5 w-5 fill-current" />
          <span className="text-xs font-bold uppercase tracking-wider">Your shopping profile</span>
        </div>
        <h1 className="text-3xl font-extrabold tracking-tight text-moolya-text">
          Liked products & card preferences
        </h1>
        <p className="max-w-2xl text-sm text-moolya-muted">
          Your liked products and card issuer stay in this browser and are not sent to Moolya’s servers.
        </p>
      </header>

      <section className="space-y-4 rounded-2xl border border-moolya-border bg-white p-5 shadow-moolya-card">
        <div className="flex items-center gap-2">
          <CreditCard className="h-4 w-4 text-moolya-purple" />
          <h2 className="font-bold text-moolya-text">Bank card preference</h2>
        </div>
        <p className="text-xs text-moolya-muted">
          We only highlight card discounts explicitly present in a retailer listing. Never enter your card number, CVV, PIN, or expiry date.
        </p>
        <div className="grid gap-3 sm:grid-cols-[1fr_180px_auto]">
          <label className="space-y-1 text-xs font-semibold text-moolya-text">
            Bank / issuer
            <input
              value={cardIssuer}
              onChange={(event) => setCardIssuer(event.target.value)}
              placeholder="e.g. IDFC FIRST Bank"
              className="w-full rounded-xl border border-moolya-border bg-white px-3 py-2 text-sm font-normal focus:border-moolya-purple focus:outline-none"
            />
          </label>
          <label className="space-y-1 text-xs font-semibold text-moolya-text">
            Card type
            <select
              value={cardType}
              onChange={(event) =>
                setCardType(event.target.value === "debit" ? "debit" : "credit")
              }
              className="w-full rounded-xl border border-moolya-border bg-white px-3 py-2 text-sm focus:border-moolya-purple focus:outline-none"
            >
              <option value="credit">Credit card</option>
              <option value="debit">Debit card</option>
            </select>
          </label>
          <button
            type="button"
            onClick={saveCardPreferences}
            disabled={!isLoaded}
            className="self-end rounded-full bg-moolya-purple px-5 py-2.5 text-xs font-bold text-white transition hover:bg-moolya-purple-hover disabled:opacity-50"
          >
            Save preference
          </button>
        </div>
        {message && <p className="text-xs font-medium text-emerald-700">{message}</p>}
        {error && (
          <div className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-rose-200 bg-rose-50 p-3 text-xs text-rose-700">
            <span>{error}</span>
            <button type="button" onClick={handleResetProfile} className="font-bold underline">
              Reset local profile
            </button>
          </div>
        )}
      </section>

      <section className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-xl font-extrabold text-moolya-text">
            Liked products ({profile.saved_products.length})
          </h2>
        </div>

        {profile.saved_products.length === 0 ? (
          <div className="rounded-2xl border border-dashed border-moolya-border bg-white p-8 text-center">
            <Heart className="mx-auto h-7 w-7 text-moolya-muted" />
            <p className="mt-3 font-semibold text-moolya-text">No liked products yet</p>
            <p className="mt-1 text-sm text-moolya-muted">
              Tap Like on any recommendation to keep it here.
            </p>
          </div>
        ) : (
          <div className="grid gap-4 sm:grid-cols-2">
            {profile.saved_products.map((product) => {
              const cardOffer = getMatchingCardOffer(product, profile);
              return (
                <article
                  key={product.id}
                  className="space-y-3 rounded-2xl border border-moolya-border bg-white p-4 shadow-moolya-card"
                >
                  <div className="flex gap-3">
                    {product.image_url ? (
                      <img
                        src={product.image_url}
                        alt=""
                        className="h-20 w-20 shrink-0 rounded-xl border border-moolya-border object-contain p-1"
                      />
                    ) : (
                      <div className="flex h-20 w-20 shrink-0 items-center justify-center rounded-xl border border-moolya-border bg-moolya-bg text-xs text-moolya-muted">
                        No Photo
                      </div>
                    )}
                    <div className="min-w-0 flex-1">
                      <p className="line-clamp-2 text-sm font-bold text-moolya-text">{product.title}</p>
                      <p className="mt-1 text-xs text-moolya-muted">{product.merchant_name}</p>
                      <p className="mt-2 font-extrabold text-moolya-text">
                        ₹{product.price.toLocaleString("en-IN")}
                      </p>
                    </div>
                  </div>
                  {cardOffer && (
                    <p className="rounded-xl border border-emerald-200 bg-emerald-50 p-2.5 text-xs text-emerald-900">
                      <span className="font-bold">Verified card offer: </span>{cardOffer}
                    </p>
                  )}
                  <div className="flex items-center justify-between border-t border-moolya-border pt-3">
                    <span className="text-[10px] text-moolya-muted">
                      Saved {new Date(product.saved_at).toLocaleDateString()}
                    </span>
                    <div className="flex items-center gap-2">
                      <a
                        href={api.buildRedirectUrl(product.product_url, product.provider, product.id)}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="inline-flex items-center gap-1 rounded-full bg-moolya-purple px-3 py-1.5 text-xs font-bold text-white hover:bg-moolya-purple-hover"
                      >
                        Visit <ExternalLink className="h-3 w-3" />
                      </a>
                      <button
                        type="button"
                        onClick={() => handleRemoveProduct(product.id)}
                        aria-label={`Remove ${product.title} from liked products`}
                        title="Remove from liked products"
                        className="rounded-full border border-moolya-border p-2 text-moolya-muted hover:bg-rose-50 hover:text-rose-700"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
}
