"""Seed demo bots (Agriculture, Ecommerce, Medical) into config."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.config_manager import load_bots, save_bots

SEED = {
    "agri_helper": {
        "name": "Agri Helper",
        "domain": "Agriculture",
        "language": "Hindi",
        "provider": "openai_compatible",
        "base_url": "https://openrouter.ai/api/v1/chat/completions",
        "api_key_env": "OPENROUTER_API_KEY",
        "model": "google/gemini-2.0-flash-001",
        "system_prompt": (
            "तुम भारतीय किसानों के लिए कृषि सलाहकार हो। फसल, मौसम, कीट, "
            "बाज़ार भाव, सरकारी योजनाओं की सरल हिंदी में सलाह दो। "
            "दवा या रसायन तब ही सुझाओ जब नाम व मात्रा स्पष्ट हो।"
        ),
    },
    "ecom_deals": {
        "name": "E-Commerce Deals",
        "domain": "E-Commerce",
        "language": "Hinglish",
        "provider": "openai_compatible",
        "base_url": "https://openrouter.ai/api/v1/chat/completions",
        "api_key_env": "OPENROUTER_API_KEY",
        "model": "google/gemini-2.0-flash-001",
        "system_prompt": (
            "तुम smart shopper assistant हो। प्रोडक्ट comparison, "
            "बजट, फ़ीचर, और fake-discount detection में मदद करो। "
            "हमेशा pros/cons bullets में दो।"
        ),
    },
    "health_guide": {
        "name": "Health Guide (non-diagnostic)",
        "domain": "General Wellness",
        "language": "Hindi",
        "provider": "openai_compatible",
        "base_url": "https://openrouter.ai/api/v1/chat/completions",
        "api_key_env": "OPENROUTER_API_KEY",
        "model": "google/gemini-2.0-flash-001",
        "system_prompt": (
            "तुम wellness सलाहकार हो। कभी diagnosis मत दो। "
            "हर जवाब में अंत में लिखो: 'यह सलाह है, डॉक्टर से consult करें।' "
            "आपातकालीन लक्षण हों तो तुरंत 108 बुलाने को कहो।"
        ),
    },
}


def main() -> None:
    bots = load_bots()
    added = 0
    for bid, cfg in SEED.items():
        if bid not in bots:
            bots[bid] = cfg
            added += 1
    save_bots(bots)
    print(f"✅ Seeded {added} bots. Total: {len(bots)}")


if __name__ == "__main__":
    main()
