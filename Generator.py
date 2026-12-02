import os
import re
import html
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from typing import List, Dict

RSS_FEEDS = [
    "https://www.antaranews.com/rss/ekonomi-properti.xml",
    "https://rss.tempo.co/bisnis/properti",
]

FALLBACK_NEWS = [
    {
        "title": "Permintaan Hunian Tapak di Penyangga Jabodetabek Tetap Stabil Sepanjang Tahun",
        "summary": "Akses transportasi komuter dan harga yang lebih kompetitif membuat kawasan penyangga tetap diminati pembeli rumah pertama maupun keluarga muda.",
        "source": "Property Digest",
    },
    {
        "title": "Kesiapan Dokumen Penghasilan dan Riwayat Kredit Jadi Kunci ACC KPR",
        "summary": "Perbankan menilai konsistensi arus kas bulanan, rasio cicilan terhadap pendapatan, serta biaya di luar DP sebelum menyetujui fasilitas KPR.",
        "source": "Property Digest",
    },
]

SYSTEM_PROMPT = (
    "You are a Senior Social Media Specialist for Rumah123, Indonesia's leading "
    "property platform. Write engaging, accurate, and trustworthy Instagram captions "
    "in natural Bahasa Indonesia mixed with everyday property/finance terms (KPR, DP, "
    "cicilan, SLIK OJK). Keep paragraphs scannable, include a clear CTA to Rumah123, "
    "end with a comment prompt, and add 5-7 relevant hashtags. Never fabricate facts "
    "not present in the provided news summary."
)


def strip_html(raw_text: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", raw_text or "")
    cleaned = html.unescape(cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def fetch_latest_news(limit: int = 3) -> List[Dict[str, str]]:
    collected: List[Dict[str, str]] = []
    for url in RSS_FEEDS:
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "Mozilla/5.0 (WeeklyIGGenerator/1.0)"}
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                xml_data = resp.read()
            root = ET.fromstring(xml_data)
            for item in root.findall(".//item")[:limit]:
                title = strip_html(item.findtext("title") or "")
                desc = strip_html(item.findtext("description") or "")
                if title:
                    collected.append(
                        {
                            "title": title,
                            "summary": desc[:280] if desc else title,
                            "source": url,
                        }
                    )
            if len(collected) >= limit:
                break
        except Exception:
            continue

    return collected[:limit] if collected else FALLBACK_NEWS[:limit]


def build_user_prompt(news_items: List[Dict[str, str]]) -> str:
    formatted_items = "\n".join(
        f"- [{i+1}] {n['title']}: {n['summary']}" for i, n in enumerate(news_items)
    )
    return (
        "Create one weekly Instagram post for Rumah123 based on these latest property news items:\n"
        f"{formatted_items}\n\n"
        "Requirements:\n"
        "1. Hook opening line that connects the news to homebuyers/renters.\n"
        "2. Concise takeaway points in easy-to-read paragraphs.\n"
        "3. CTA pointing to Rumah123 listings or KPR/property tools.\n"
        "4. Engaging question at the end to encourage comments.\n"
        "5. 6 relevant hashtags (#Rumah123 #InfoProperti ...)."
    )


def generate_with_gemini(system_prompt: str, user_prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not set")

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0.7,
        ),
    )
    return (response.text or "").strip()


def generate_fallback_post(news_items: List[Dict[str, str]]) -> str:
    headline = news_items[0]["title"]
    insight = news_items[0]["summary"]
    return (
        f"Update properti minggu ini: {headline}. 🏡\n\n"
        f"{insight} Buat kamu yang lagi merencanakan beli hunian atau mulai hunting "
        "rumah pertama, memahami pergerakan pasar seperti ini bisa bantu menentukan "
        "waktu dan lokasi yang lebih pas dengan budget.\n\n"
        "Cek berbagai pilihan listing rumah dan simulasi pembiayaannya langsung di "
        "aplikasi atau website Rumah123 biar keputusanmu makin terukur.\n\n"
        "Kalau kamu, lagi fokus cari hunian di area mana nih tahun ini? Tulis di kolom "
        "komentar ya! 👇\n\n"
        "#Rumah123 #InfoProperti #BeritaProperti #BeliRumah #TipsKPR #HunianIndonesia"
    )


def main() -> None:
    news = fetch_latest_news(limit=3)
    user_prompt = build_user_prompt(news)
    try:
        caption = generate_with_gemini(SYSTEM_PROMPT, user_prompt)
        mode = "gemini-2.5-flash"
    except Exception as exc:
        caption = generate_fallback_post(news)
        mode = f"fallback-template ({exc})"

    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    print(f"=== Generated at {timestamp} | Mode: {mode} ===\n")
    print(caption)


if __name__ == "__main__":
    main()