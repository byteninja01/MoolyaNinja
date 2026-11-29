"""Google Gemini client integration for structured shopping intent extraction."""

import json
import re
import time
from decimal import Decimal
from typing import Any, Dict, Optional

from moolya.core.config import settings
from moolya.core.errors import IntentExtractionError
from moolya.core.logging import logger
from moolya.integrations.gemini.prompts import (
    INTENT_EXTRACTION_SYSTEM_PROMPT,
    INTENT_EXTRACTION_USER_PROMPT,
)
from moolya.schemas.intent import ShoppingIntent


class GeminiIntentClient:
    """Client for extracting shopping intent using Google Gemini API."""

    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        self.api_key = api_key or settings.GEMINI_API_KEY
        self.model_name = model_name or settings.GEMINI_MODEL
        self._client = None

        if self.api_key:
            try:
                from google import genai

                self._client = genai.Client(api_key=self.api_key)
                logger.info(f"Gemini client initialized with model: {self.model_name}")
            except Exception as e:
                logger.warning(f"Failed to initialize Google GenAI SDK client: {e}")
                self._client = None
        else:
            logger.info("No GEMINI_API_KEY configured. Running in offline/heuristic mode.")

    def extract_intent(self, query: str, preferred_currency: str = "INR") -> tuple[ShoppingIntent, float, str]:
        """Extract structured ShoppingIntent from natural language query.

        Returns (ShoppingIntent, latency_ms, model_name_used).
        """
        start_time = time.perf_counter()

        # If Gemini client is active and configured, use it
        if self._client:
            try:
                from google.genai import types

                prompt = INTENT_EXTRACTION_USER_PROMPT.format(
                    query=query,
                    currency=preferred_currency,
                )

                response = self._client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=INTENT_EXTRACTION_SYSTEM_PROMPT,
                        response_mime_type="application/json",
                        temperature=settings.GEMINI_TEMPERATURE,
                    ),
                )

                latency_ms = (time.perf_counter() - start_time) * 1000.0

                # Validate and parse response
                if not response.text:
                    raise IntentExtractionError("Empty response received from Gemini model.")

                intent_data = json.loads(response.text)
                intent = ShoppingIntent.model_validate(intent_data)
                return intent, latency_ms, self.model_name
            except Exception as e:
                logger.error(f"Gemini extraction call failed: {e}. Falling back to heuristic parser.")
                # Fall back to heuristic parser below

        # Heuristic fallback parser (offline/testing/fallback)
        intent = self._heuristic_extract(query, preferred_currency)
        latency_ms = (time.perf_counter() - start_time) * 1000.0
        return intent, latency_ms, "heuristic-rule-engine-v1"

    def _heuristic_extract(self, query: str, currency: str = "INR") -> ShoppingIntent:
        """Deterministic NLP/heuristic parser for Indian shopping queries.

        Supports English, Hindi, and Hinglish queries.
        Handles number idioms (hazaar, k, lakh, etc.) and feature priorities.
        Never invents missing preferences.
        """
        q = query.lower()

        # 1. Detect language
        has_devanagari = bool(re.search(r"[\u0900-\u097F]", query))
        hinglish_words = ["mujhe", "chahiye", "andar", "achha", "achhe", "wala", "wali", "hazaar", "rupaye", "bhi", "karta", "hoon", "nahi"]
        is_hinglish = any(re.search(rf"\b{w}\b", q) for w in hinglish_words)

        if has_devanagari:
            language = "hi-IN"
        elif is_hinglish:
            language = "hinglish"
        else:
            language = "en-IN"

        # 2. Category detection
        category = "general"
        product_type = None

        if any(w in q for w in ["phone", "smartphone", "mobile", "fon", "फोन", "मोबाइल", "फ़ोन"]):
            category = "smartphone"
            if "android" in q or "एंड्रॉइड" in q:
                product_type = "android smartphone"
            elif "iphone" in q or "apple" in q or "आईफोन" in q:
                product_type = "ios smartphone"
            else:
                product_type = "smartphone"
        elif any(w in q for w in ["laptop", "computer", "pc", "notebook", "लैपटॉप"]):
            category = "laptop"
            if "gaming" in q or "गेमिंग" in q:
                product_type = "gaming laptop"
            elif "student" in q or "study" in q:
                product_type = "student laptop"
            else:
                product_type = "laptop"
        elif any(w in q for w in ["earbuds", "earphone", "headphones", "headset", "tws", "ईयरबड्स", "हेडफोन"]):
            category = "audio_headphones"
            product_type = "earbuds" if "earbuds" in q or "tws" in q or "ईयरबड्स" in q else "headphones"
        elif any(w in q for w in ["tv", "television", "smart tv", "टीवी"]):
            category = "television"
            product_type = "smart television"
        elif any(w in q for w in ["watch", "smartwatch", "घड़ी"]):
            category = "smartwatch"
            product_type = "smartwatch"

        # 3. Budget extraction (hazaar, k, lakh, plain numbers)
        budget_max = None
        budget_min = None
        hard_constraints = []

        # Patterns for upper bound
        # e.g., "25 hazaar ke andar", "under 25000", "25k budget", "below 30k", "25000 tak", "30000 रुपये के अंदर"
        max_patterns = [
            r"(\d+(?:\.\d+)?)\s*(?:hazaar|hazar|हज़ार|हजार)\s*(?:ke\s*andar|के\s*अंदर|tak|तक)?",
            r"(?:under|below|less than|within|ke andar|के अंदर|tak|तक)\s*(?:rs\.?|inr|₹|रुपये|रुपए)?\s*(\d+(?:\.\d+)?)\s*(k|hazaar|hazar|lakh|हज़ार|हजार|लाख)?",
            r"(?:rs\.?|inr|₹|रुपये|रुपए)?\s*(\d+(?:\.\d+)?)\s*(k|hazaar|hazar|lakh|हज़ार|हजार|लाख)\s*(?:ke\s*andar|के\s*अंदर|tak|तक|budget|price)?",
            r"(?:budget|price)\s*(?:of|is|:)?\s*(?:rs\.?|inr|₹|रुपये|रुपए)?\s*(\d{4,7})",
            r"(\d{4,7})\s*(?:rs\.?|inr|₹|रुपये|रुपए)?\s*(?:ke\s*andar|के\s*अंदर|tak|तक)",
            r"(\d{4,7})\s*(?:के\s*अंदर|tak|तक)",
        ]

        for pat in max_patterns:
            m = re.search(pat, q)
            if m:
                val_str = m.group(1)
                unit = m.group(2) if len(m.groups()) > 1 else None
                try:
                    val = float(val_str)
                    if not unit:
                        if "hazaar" in m.group(0) or "hazar" in m.group(0):
                            val *= 1000
                    elif unit in ["k", "hazaar", "hazar"]:
                        val *= 1000
                    elif unit == "lakh":
                        val *= 100000

                    budget_max = Decimal(str(int(val)))
                    hard_constraints.append("budget_max")
                    break
                except (ValueError, TypeError):
                    pass

        # 4. Brand preferences
        popular_brands = [
            "Samsung", "Apple", "OnePlus", "Xiaomi", "Redmi", "Realme", "Google",
            "Motorola", "Nothing", "Vivo", "Oppo", "Sony", "Boat", "Dell", "HP",
            "Lenovo", "Asus", "Acer", "LG"
        ]
        brand_preferences = []
        for b in popular_brands:
            if re.search(rf"\b{b.lower()}\b", q):
                brand_preferences.append(b)

        # 5. Priorities & Soft preferences
        priorities: Dict[str, float] = {}
        soft_preferences: list[str] = []

        # Camera
        if any(w in q for w in ["camera", "cam", "photo", "selfie", "कैमरा", "फोटो"]):
            priorities["camera"] = 0.40
            soft_preferences.append("good_camera")

        # Battery
        if any(w in q for w in ["battery", "backup", "charging", "बैटरी", "चार्जिंग"]):
            priorities["battery"] = 0.35
            soft_preferences.append("long_battery")

        # Performance / Gaming
        if any(w in q for w in ["gaming", "game", "performance", "fast", "speed", "processor", "गेमिंग"]):
            priorities["performance"] = 0.25
            soft_preferences.append("high_performance")

        # Display
        if any(w in q for w in ["display", "screen", "amoled", "oled", "120hz", "डिस्प्ले", "स्क्रीन"]):
            priorities["display"] = 0.20
            soft_preferences.append("high_refresh_display")

        # Sound / ANC
        if any(w in q for w in ["anc", "noise cancellation", "bass", "sound", "audio"]):
            priorities["sound"] = 0.30
            soft_preferences.append("good_sound_quality")

        # Normalize priorities to sum to 1.0 if any
        if priorities:
            total = sum(priorities.values())
            priorities = {k: round(v / total, 2) for k, v in priorities.items()}
            # Adjust rounding to exact 1.0
            diff = 1.0 - sum(priorities.values())
            if diff != 0 and priorities:
                first_key = next(iter(priorities))
                priorities[first_key] = round(priorities[first_key] + diff, 2)

        # 6. Excluded attributes
        excluded = []
        if "refurbished nahi" in q or "no refurbished" in q or "not refurbished" in q:
            excluded.append("refurbished")
        if "chinese nahi" in q or "no chinese" in q:
            excluded.append("chinese_brands")

        # 7. Search query synthesis
        brand_str = f"{brand_preferences[0]} " if brand_preferences else ""
        type_str = product_type or category
        budget_str = f" under {int(budget_max)}" if budget_max else ""
        search_query = f"{brand_str}{type_str}{budget_str}".strip()

        # 8. Clarification requirements
        clarifications = []
        if category == "general":
            clarifications.append("What type of product are you looking to purchase?")
        if not budget_max and not budget_min:
            clarifications.append("Do you have a preferred budget or price range?")

        return ShoppingIntent(
            category=category,
            product_type=product_type,
            budget_min=budget_min,
            budget_max=budget_max,
            currency=currency,
            brand_preferences=brand_preferences,
            hard_constraints=hard_constraints,
            soft_preferences=soft_preferences,
            priorities=priorities,
            excluded_attributes=excluded,
            language=language,
            search_query=search_query,
            clarification_requirements=clarifications,
        )


intent_client = GeminiIntentClient()
