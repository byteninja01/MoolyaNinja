"""Demo marketplace product provider.

Supplies clearly labelled synthetic catalog items for testing, demonstrations,
and offline verification. Never claim this is live marketplace data.
"""

from datetime import datetime
from decimal import Decimal
from typing import Any, Dict, List, Optional
from rapidfuzz import fuzz

from moolya.integrations.providers.base import ProductSearchProvider
from moolya.schemas.product import NormalizedProductOffer


# 18 Clearly labelled sample product offers
DEMO_OFFERS_CATALOG: List[Dict[str, Any]] = [
    # 1. OnePlus Nord CE 4 5G (8GB / 128GB)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-OP-NCE4-128",
        "title": "OnePlus Nord CE 4 5G (Dark Chrome, 8GB RAM, 128GB Storage)",
        "brand": "OnePlus",
        "model": "Nord CE 4 5G",
        "category": "smartphone",
        "variant_attributes": {"ram": "8GB", "storage": "128GB", "color": "Dark Chrome"},
        "price": Decimal("24999.00"),
        "currency": "INR",
        "original_price": Decimal("26999.00"),
        "rating": 4.4,
        "review_count": 3420,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/oneplus_nord_ce4.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-OP-NCE4-128",
        "affiliate_url": "https://moolya.ai/redirect/DEMO-OP-NCE4-128?tag=moolya-demo-21",
        "attribute_evidence": {
            "processor": {"value": "Snapdragon 7 Gen 3", "source": "official_spec_sheet"},
            "battery": {"value": "5500mAh", "source": "official_spec_sheet"},
            "camera": {"value": "50MP Sony LYT-600 OIS + 8MP Ultrawide", "source": "official_spec_sheet"},
            "charging": {"value": "100W SuperVOOC", "source": "box_label"},
            "display": {"value": "6.7 inch 120Hz AMOLED", "source": "official_spec_sheet"},
            "ram": {"value": "8GB LPDDR4X", "source": "sku_title"},
            "storage": {"value": "128GB UFS 3.1", "source": "sku_title"},
        },
        "data_source": "demo_catalog",
        "gtin": "8901234567890",
        "ean": "8901234567890",
        "mpn": "CPH2613",
    },
    # 2. OnePlus Nord CE 4 5G (8GB / 128GB) - Merchant 2 (for multi-merchant price comparison)
    {
        "provider": "demo_partner_store",
        "provider_product_id": "PARTNER-OP-NCE4-128",
        "title": "OnePlus Nord CE 4 5G (Dark Chrome, 8GB, 128GB)",
        "brand": "OnePlus",
        "model": "Nord CE 4 5G",
        "category": "smartphone",
        "variant_attributes": {"ram": "8GB", "storage": "128GB", "color": "Dark Chrome"},
        "price": Decimal("24499.00"),
        "currency": "INR",
        "original_price": Decimal("26999.00"),
        "rating": 4.3,
        "review_count": 890,
        "shipping_cost": Decimal("99.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/oneplus_nord_ce4.jpg",
        "product_url": "https://partner-retailer.example.com/p/PARTNER-OP-NCE4-128",
        "affiliate_url": "https://moolya.ai/redirect/PARTNER-OP-NCE4-128?tag=moolya-partner-21",
        "attribute_evidence": {
            "processor": {"value": "Snapdragon 7 Gen 3", "source": "partner_api"},
            "battery": {"value": "5500mAh", "source": "partner_api"},
            "camera": {"value": "50MP Sony LYT-600 OIS", "source": "partner_api"},
            "ram": {"value": "8GB", "source": "partner_api"},
            "storage": {"value": "128GB", "source": "partner_api"},
        },
        "data_source": "demo_catalog",
        "gtin": "8901234567890",
        "ean": "8901234567890",
        "mpn": "CPH2613",
    },
    # 3. OnePlus Nord CE 4 5G (8GB / 256GB) - INCOMPATIBLE VARIANT (Must never merge with 128GB)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-OP-NCE4-256",
        "title": "OnePlus Nord CE 4 5G (Celadon Marble, 8GB RAM, 256GB Storage)",
        "brand": "OnePlus",
        "model": "Nord CE 4 5G",
        "category": "smartphone",
        "variant_attributes": {"ram": "8GB", "storage": "256GB", "color": "Celadon Marble"},
        "price": Decimal("26999.00"),
        "currency": "INR",
        "original_price": Decimal("28999.00"),
        "rating": 4.5,
        "review_count": 1210,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/oneplus_nord_ce4_green.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-OP-NCE4-256",
        "affiliate_url": None,
        "attribute_evidence": {
            "processor": {"value": "Snapdragon 7 Gen 3", "source": "official_spec_sheet"},
            "battery": {"value": "5500mAh", "source": "official_spec_sheet"},
            "camera": {"value": "50MP Sony LYT-600 OIS", "source": "official_spec_sheet"},
            "ram": {"value": "8GB", "source": "sku_title"},
            "storage": {"value": "256GB", "source": "sku_title"},
        },
        "data_source": "demo_catalog",
        "gtin": "8901234567891",
        "ean": "8901234567891",
        "mpn": "CPH2615",
    },
    # 4. Samsung Galaxy M35 5G (8GB / 128GB)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-SAM-M35-8-128",
        "title": "Samsung Galaxy M35 5G (Moonlight Blue, 8GB RAM, 128GB Storage)",
        "brand": "Samsung",
        "model": "Galaxy M35 5G",
        "category": "smartphone",
        "variant_attributes": {"ram": "8GB", "storage": "128GB", "color": "Moonlight Blue"},
        "price": Decimal("21499.00"),
        "currency": "INR",
        "original_price": Decimal("24499.00"),
        "rating": 4.2,
        "review_count": 2890,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/samsung_m35.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-SAM-M35-8-128",
        "affiliate_url": None,
        "attribute_evidence": {
            "processor": {"value": "Exynos 1380", "source": "official_spec_sheet"},
            "battery": {"value": "6000mAh", "source": "official_spec_sheet"},
            "camera": {"value": "50MP OIS Triple Camera", "source": "official_spec_sheet"},
            "display": {"value": "6.6 inch 120Hz sAMOLED", "source": "official_spec_sheet"},
            "ram": {"value": "8GB", "source": "sku_title"},
            "storage": {"value": "128GB", "source": "sku_title"},
        },
        "data_source": "demo_catalog",
        "gtin": "8806095678901",
        "ean": "8806095678901",
        "mpn": "SM-M356B",
    },
    # 5. Samsung Galaxy M35 5G (6GB / 128GB) - 6GB RAM variant
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-SAM-M35-6-128",
        "title": "Samsung Galaxy M35 5G (Daybreak Blue, 6GB RAM, 128GB Storage)",
        "brand": "Samsung",
        "model": "Galaxy M35 5G",
        "category": "smartphone",
        "variant_attributes": {"ram": "6GB", "storage": "128GB", "color": "Daybreak Blue"},
        "price": Decimal("19999.00"),
        "currency": "INR",
        "original_price": Decimal("22499.00"),
        "rating": 4.2,
        "review_count": 1820,
        "shipping_cost": None,  # Unknown shipping cost to test unknown shipping calculation!
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/samsung_m35.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-SAM-M35-6-128",
        "affiliate_url": None,
        "attribute_evidence": {
            "processor": {"value": "Exynos 1380", "source": "official_spec_sheet"},
            "battery": {"value": "6000mAh", "source": "official_spec_sheet"},
            "camera": {"value": "50MP OIS", "source": "official_spec_sheet"},
            "ram": {"value": "6GB", "source": "sku_title"},
            "storage": {"value": "128GB", "source": "sku_title"},
        },
        "data_source": "demo_catalog",
        "gtin": "8806095678902",
        "ean": "8806095678902",
        "mpn": "SM-M356B-6",
    },
    # 6. Motorola Edge 50 Fusion (8GB / 128GB)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-MOTO-E50F-128",
        "title": "Motorola Edge 50 Fusion (Marshmallow Blue, 8GB RAM, 128GB Storage)",
        "brand": "Motorola",
        "model": "Edge 50 Fusion",
        "category": "smartphone",
        "variant_attributes": {"ram": "8GB", "storage": "128GB", "color": "Marshmallow Blue"},
        "price": Decimal("22999.00"),
        "currency": "INR",
        "original_price": Decimal("25999.00"),
        "rating": 4.3,
        "review_count": 4120,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/moto_edge50.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-MOTO-E50F-128",
        "affiliate_url": None,
        "attribute_evidence": {
            "processor": {"value": "Snapdragon 7s Gen 2", "source": "official_spec_sheet"},
            "battery": {"value": "5000mAh", "source": "official_spec_sheet"},
            "camera": {"value": "50MP Sony LYT-700C OIS", "source": "official_spec_sheet"},
            "display": {"value": "6.67 inch 144Hz 3D Curved pOLED", "source": "official_spec_sheet"},
            "ram": {"value": "8GB", "source": "sku_title"},
            "storage": {"value": "128GB", "source": "sku_title"},
        },
        "data_source": "demo_catalog",
        "gtin": "8400234567893",
        "ean": "8400234567893",
        "mpn": "XT2429-1",
    },
    # 7. Realme 12 Pro 5G (8GB / 128GB)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-REALME-12P-128",
        "title": "Realme 12 Pro 5G (Submarine Blue, 8GB RAM, 128GB Storage)",
        "brand": "Realme",
        "model": "12 Pro 5G",
        "category": "smartphone",
        "variant_attributes": {"ram": "8GB", "storage": "128GB", "color": "Submarine Blue"},
        "price": Decimal("23999.00"),
        "currency": "INR",
        "original_price": Decimal("29999.00"),
        "rating": 4.1,
        "review_count": 1950,
        "shipping_cost": Decimal("40.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/realme_12_pro.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-REALME-12P-128",
        "affiliate_url": None,
        "attribute_evidence": {
            "processor": {"value": "Snapdragon 6 Gen 1", "source": "official_spec_sheet"},
            "battery": {"value": "5000mAh", "source": "official_spec_sheet"},
            "camera": {"value": "32MP Telephoto Portrait + 50MP Sony IMX882 OIS", "source": "official_spec_sheet"},
            "ram": {"value": "8GB", "source": "sku_title"},
            "storage": {"value": "128GB", "source": "sku_title"},
        },
        "data_source": "demo_catalog",
        "gtin": "6941234567894",
        "ean": "6941234567894",
        "mpn": "RMX3842",
    },
    # 8. Redmi Note 13 Pro 5G (8GB / 128GB)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-REDMI-N13P-128",
        "title": "Redmi Note 13 Pro 5G (Midnight Black, 8GB RAM, 128GB Storage)",
        "brand": "Xiaomi",
        "model": "Redmi Note 13 Pro 5G",
        "category": "smartphone",
        "variant_attributes": {"ram": "8GB", "storage": "128GB", "color": "Midnight Black"},
        "price": Decimal("24999.00"),
        "currency": "INR",
        "original_price": Decimal("28999.00"),
        "rating": 4.1,
        "review_count": 3100,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/redmi_note13pro.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-REDMI-N13P-128",
        "affiliate_url": None,
        "attribute_evidence": {
            "processor": {"value": "Snapdragon 7s Gen 2", "source": "official_spec_sheet"},
            "battery": {"value": "5100mAh", "source": "official_spec_sheet"},
            "camera": {"value": "200MP OIS Ultra-Clear", "source": "official_spec_sheet"},
            "ram": {"value": "8GB", "source": "sku_title"},
            "storage": {"value": "128GB", "source": "sku_title"},
        },
        "data_source": "demo_catalog",
        "gtin": "6934123456785",
        "ean": "6934123456785",
        "mpn": "2312DRA50I",
    },
    # 9. iQOO Z9 5G (8GB / 128GB)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-IQOO-Z9-128",
        "title": "iQOO Z9 5G (Graphene Blue, 8GB RAM, 128GB Storage)",
        "brand": "iQOO",
        "model": "Z9 5G",
        "category": "smartphone",
        "variant_attributes": {"ram": "8GB", "storage": "128GB", "color": "Graphene Blue"},
        "price": Decimal("19999.00"),
        "currency": "INR",
        "original_price": Decimal("24999.00"),
        "rating": 4.2,
        "review_count": 5200,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/iqoo_z9.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-IQOO-Z9-128",
        "affiliate_url": None,
        "attribute_evidence": {
            "processor": {"value": "Dimensity 7200 5G", "source": "official_spec_sheet"},
            "battery": {"value": "5000mAh", "source": "official_spec_sheet"},
            "camera": {"value": "50MP Sony IMX882 OIS", "source": "official_spec_sheet"},
            "ram": {"value": "8GB", "source": "sku_title"},
            "storage": {"value": "128GB", "source": "sku_title"},
        },
        "data_source": "demo_catalog",
        "gtin": "6901234567896",
        "ean": "6901234567896",
        "mpn": "I2302",
    },
    # 10. Apple iPhone 15 (128GB)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-APPLE-IPH15-128",
        "title": "Apple iPhone 15 (Black, 128GB)",
        "brand": "Apple",
        "model": "iPhone 15",
        "category": "smartphone",
        "variant_attributes": {"storage": "128GB", "color": "Black"},
        "price": Decimal("69900.00"),
        "currency": "INR",
        "original_price": Decimal("79900.00"),
        "rating": 4.6,
        "review_count": 12400,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/iphone15.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-APPLE-IPH15-128",
        "affiliate_url": None,
        "attribute_evidence": {
            "processor": {"value": "A16 Bionic", "source": "official_spec_sheet"},
            "camera": {"value": "48MP Main + 12MP Ultra Wide", "source": "official_spec_sheet"},
            "display": {"value": "6.1 inch Super Retina XDR", "source": "official_spec_sheet"},
            "storage": {"value": "128GB", "source": "sku_title"},
        },
        "data_source": "demo_catalog",
        "gtin": "194253000001",
        "ean": "194253000001",
        "mpn": "MTP03HN/A",
    },
    # 11. Samsung Galaxy S23 FE (8GB / 128GB)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-SAM-S23FE-128",
        "title": "Samsung Galaxy S23 FE 5G (Graphite, 8GB RAM, 128GB Storage)",
        "brand": "Samsung",
        "model": "Galaxy S23 FE",
        "category": "smartphone",
        "variant_attributes": {"ram": "8GB", "storage": "128GB", "color": "Graphite"},
        "price": Decimal("38999.00"),
        "currency": "INR",
        "original_price": Decimal("49999.00"),
        "rating": 4.3,
        "review_count": 3120,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/s23_fe.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-SAM-S23FE-128",
        "affiliate_url": None,
        "attribute_evidence": {
            "processor": {"value": "Exynos 2200", "source": "official_spec_sheet"},
            "battery": {"value": "4500mAh", "source": "official_spec_sheet"},
            "camera": {"value": "50MP Triple Pro-grade Camera", "source": "official_spec_sheet"},
            "ram": {"value": "8GB", "source": "sku_title"},
            "storage": {"value": "128GB", "source": "sku_title"},
        },
        "data_source": "demo_catalog",
        "gtin": "8806095678909",
        "ean": "8806095678909",
        "mpn": "SM-S711B",
    },
    # 12. Lenovo IdeaPad Slim 3 (16GB RAM / 512GB SSD)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-LENOVO-SLIM3",
        "title": "Lenovo IdeaPad Slim 3 15.6 inch FHD Laptop (AMD Ryzen 5 7520U, 16GB RAM, 512GB SSD)",
        "brand": "Lenovo",
        "model": "IdeaPad Slim 3",
        "category": "laptop",
        "variant_attributes": {"ram": "16GB", "storage": "512GB SSD", "cpu": "Ryzen 5 7520U"},
        "price": Decimal("42990.00"),
        "currency": "INR",
        "original_price": Decimal("58000.00"),
        "rating": 4.2,
        "review_count": 1450,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/lenovo_slim3.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-LENOVO-SLIM3",
        "affiliate_url": None,
        "attribute_evidence": {
            "cpu": {"value": "AMD Ryzen 5 7520U", "source": "official_spec_sheet"},
            "ram": {"value": "16GB LPDDR5", "source": "sku_title"},
            "storage": {"value": "512GB NVMe SSD", "source": "sku_title"},
            "display": {"value": "15.6 inch FHD Anti-Glare", "source": "official_spec_sheet"},
            "battery": {"value": "47Wh, Up to 7 hours", "source": "official_spec_sheet"},
        },
        "data_source": "demo_catalog",
        "gtin": "195348000101",
        "ean": "195348000101",
        "mpn": "82XQ008PIN",
    },
    # 13. ASUS TUF Gaming F15 (16GB / 512GB SSD / RTX 3050)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-ASUS-TUF-F15",
        "title": "ASUS TUF Gaming F15 15.6 inch 144Hz FHD Laptop (Intel Core i5-11400H, RTX 3050 4GB, 16GB, 512GB SSD)",
        "brand": "ASUS",
        "model": "TUF Gaming F15",
        "category": "laptop",
        "variant_attributes": {"ram": "16GB", "storage": "512GB SSD", "gpu": "RTX 3050", "cpu": "Core i5-11400H"},
        "price": Decimal("54990.00"),
        "currency": "INR",
        "original_price": Decimal("74990.00"),
        "rating": 4.4,
        "review_count": 3890,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/asus_tuf.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-ASUS-TUF-F15",
        "affiliate_url": None,
        "attribute_evidence": {
            "cpu": {"value": "Intel Core i5-11400H", "source": "official_spec_sheet"},
            "gpu": {"value": "NVIDIA GeForce RTX 3050 4GB", "source": "official_spec_sheet"},
            "ram": {"value": "16GB DDR4", "source": "sku_title"},
            "storage": {"value": "512GB SSD", "source": "sku_title"},
            "display": {"value": "15.6 inch 144Hz FHD", "source": "official_spec_sheet"},
        },
        "data_source": "demo_catalog",
        "gtin": "471108100102",
        "ean": "471108100102",
        "mpn": "FX506HC-HN089W",
    },
    # 14. Sony WH-1000XM5 Wireless Noise Cancelling Headphones
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-SONY-XM5",
        "title": "Sony WH-1000XM5 Wireless Active Noise Cancelling Over-Ear Headphones (Black)",
        "brand": "Sony",
        "model": "WH-1000XM5",
        "category": "audio_headphones",
        "variant_attributes": {"type": "Over-Ear", "color": "Black", "anc": "Yes"},
        "price": Decimal("28990.00"),
        "currency": "INR",
        "original_price": Decimal("34990.00"),
        "rating": 4.6,
        "review_count": 5120,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/sony_xm5.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-SONY-XM5",
        "affiliate_url": None,
        "attribute_evidence": {
            "anc": {"value": "Industry Leading Auto NC Optimizer", "source": "official_spec_sheet"},
            "battery": {"value": "30 Hours Battery Life", "source": "official_spec_sheet"},
            "driver": {"value": "30mm precision engineered", "source": "official_spec_sheet"},
            "microphone": {"value": "8 Microphones with AI Noise Reduction", "source": "official_spec_sheet"},
        },
        "data_source": "demo_catalog",
        "gtin": "4548736132580",
        "ean": "4548736132580",
        "mpn": "WH1000XM5/B",
    },
    # 15. OnePlus Buds Pro 2 ANC Earbuds
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-OP-BUDS-PRO2",
        "title": "OnePlus Buds Pro 2 Bluetooth Truly Wireless in Ear Earbuds with ANC (Obsidian Black)",
        "brand": "OnePlus",
        "model": "Buds Pro 2",
        "category": "audio_headphones",
        "variant_attributes": {"type": "TWS Earbuds", "color": "Obsidian Black", "anc": "Yes"},
        "price": Decimal("8999.00"),
        "currency": "INR",
        "original_price": Decimal("11999.00"),
        "rating": 4.3,
        "review_count": 2780,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/op_buds_pro2.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-OP-BUDS-PRO2",
        "affiliate_url": None,
        "attribute_evidence": {
            "anc": {"value": "48dB Smart Adaptive Noise Cancellation", "source": "official_spec_sheet"},
            "battery": {"value": "39 Hours with case", "source": "official_spec_sheet"},
            "drivers": {"value": "MelodyBoost Dual Drivers (11mm + 6mm)", "source": "official_spec_sheet"},
            "spatial_audio": {"value": "Supported with head tracking", "source": "official_spec_sheet"},
        },
        "data_source": "demo_catalog",
        "gtin": "6921815622872",
        "ean": "6921815622872",
        "mpn": "E507A",
    },
    # 16. boAt Airdopes 141
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-BOAT-AD141",
        "title": "boAt Airdopes 141 Bluetooth TWS Earbuds (Bold Black)",
        "brand": "boAt",
        "model": "Airdopes 141",
        "category": "audio_headphones",
        "variant_attributes": {"type": "TWS Earbuds", "color": "Bold Black"},
        "price": Decimal("1299.00"),
        "currency": "INR",
        "original_price": Decimal("4490.00"),
        "rating": 3.9,
        "review_count": 18900,
        "shipping_cost": Decimal("40.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/boat_141.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-BOAT-AD141",
        "affiliate_url": None,
        "attribute_evidence": {
            "battery": {"value": "42 Hours Playback", "source": "product_packaging"},
            "latency": {"value": "80ms Beast Mode", "source": "product_packaging"},
            "drivers": {"value": "8mm Drivers", "source": "product_packaging"},
        },
        "data_source": "demo_catalog",
        "gtin": "8904123456788",
        "ean": "8904123456788",
        "mpn": "AD141-BLK",
    },
    # 17. LG 43 inch 4K Ultra HD Smart LED TV
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-LG-43-4K",
        "title": "LG 43 inches 4K Ultra HD Smart LED TV (Dark Iron Gray)",
        "brand": "LG",
        "model": "43UR7500PSC",
        "category": "television",
        "variant_attributes": {"screen_size": "43 inch", "resolution": "4K Ultra HD"},
        "price": Decimal("29999.00"),
        "currency": "INR",
        "original_price": Decimal("49990.00"),
        "rating": 4.3,
        "review_count": 2150,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/lg_43.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-LG-43-4K",
        "affiliate_url": None,
        "attribute_evidence": {
            "display": {"value": "4K Ultra HD 60Hz", "source": "official_spec_sheet"},
            "processor": {"value": "a5 AI Processor Gen6", "source": "official_spec_sheet"},
            "os": {"value": "WebOS 23", "source": "official_spec_sheet"},
        },
        "data_source": "demo_catalog",
        "gtin": "880609100103",
        "ean": "880609100103",
        "mpn": "43UR7500PSC",
    },
    # 18. Samsung Galaxy Watch 6 (40mm Bluetooth)
    {
        "provider": "demo_marketplace",
        "provider_product_id": "DEMO-SAM-GW6-40",
        "title": "Samsung Galaxy Watch 6 LTE (Graphite, 40mm)",
        "brand": "Samsung",
        "model": "Galaxy Watch 6",
        "category": "smartwatch",
        "variant_attributes": {"size": "40mm", "connectivity": "LTE", "color": "Graphite"},
        "price": Decimal("19999.00"),
        "currency": "INR",
        "original_price": Decimal("33999.00"),
        "rating": 4.3,
        "review_count": 870,
        "shipping_cost": Decimal("0.00"),
        "availability": "in_stock",
        "image_url": "https://demo.moolya.ai/images/galaxy_watch6.jpg",
        "product_url": "https://demo-retailer.example.com/dp/DEMO-SAM-GW6-40",
        "affiliate_url": None,
        "attribute_evidence": {
            "sensors": {"value": "BioActive Sensor (ECG, BP, Body Comp)", "source": "official_spec_sheet"},
            "display": {"value": "Sapphire Crystal Super AMOLED", "source": "official_spec_sheet"},
            "os": {"value": "Wear OS Powered by Samsung", "source": "official_spec_sheet"},
        },
        "data_source": "demo_catalog",
        "gtin": "880609500104",
        "ean": "880609500104",
        "mpn": "SM-R935F",
    },
]


class DemoMarketplaceProvider(ProductSearchProvider):
    """Demo marketplace provider supplying clearly labelled sample products.

    Implements the standard ProductSearchProvider interface for fidelity.
    """

    def __init__(self, offers_catalog: Optional[List[Dict[str, Any]]] = None):
        catalog = offers_catalog or DEMO_OFFERS_CATALOG
        self._offers: List[NormalizedProductOffer] = [
            NormalizedProductOffer(**offer) for offer in catalog
        ]

    @property
    def provider_id(self) -> str:
        return "demo_marketplace"

    @property
    def display_name(self) -> str:
        return "Demo Marketplace (Sample Catalog)"

    async def search_products(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[NormalizedProductOffer]:
        """Search demo products using keyword matching and fuzzy similarity."""
        filters = filters or {}
        q = query.lower()

        results: List[NormalizedProductOffer] = []
        for offer in self._offers:
            # 1. Category filter
            if "category" in filters and filters["category"]:
                target_cat = filters["category"].lower()
                if offer.category.lower() != target_cat:
                    continue

            # 2. Brand filter
            if "brand" in filters and filters["brand"]:
                target_brand = filters["brand"].lower()
                if offer.brand.lower() != target_brand:
                    continue

            # 3. Price filter
            if "max_price" in filters and filters["max_price"] is not None:
                if offer.price > Decimal(str(filters["max_price"])):
                    continue
            if "min_price" in filters and filters["min_price"] is not None:
                if offer.price < Decimal(str(filters["min_price"])):
                    continue

            # 4. Text query matching (fuzzy and substring)
            searchable_text = f"{offer.title} {offer.brand} {offer.model} {offer.category}".lower()
            tokens = [t for t in q.split() if len(t) > 2]

            # If empty query, return all matching filters
            if not q.strip():
                results.append(offer)
                continue

            # Check if any token appears in searchable text or fuzzy score is adequate
            token_match = any(token in searchable_text for token in tokens)
            fuzzy_score = fuzz.partial_ratio(q, searchable_text)

            if token_match or fuzzy_score >= 60.0:
                results.append(offer)

        return results

    async def get_product_details(self, product_id: str) -> Optional[NormalizedProductOffer]:
        """Fetch offer by provider_product_id."""
        for offer in self._offers:
            if offer.provider_product_id == product_id:
                return offer
        return None

    async def get_provider_status(self) -> Dict[str, Any]:
        """Report provider health and offer count."""
        return {
            "provider_id": self.provider_id,
            "display_name": self.display_name,
            "status": "operational",
            "is_demo": True,
            "total_sample_offers": len(self._offers),
            "healthy": True,
        }
