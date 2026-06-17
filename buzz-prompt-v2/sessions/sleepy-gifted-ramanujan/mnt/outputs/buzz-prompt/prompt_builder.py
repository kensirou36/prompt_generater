"""Luma AI (Dream Machine) 向けプロンプト生成（3案 x 2クリップ = 約18秒）"""
import json
import os
import anthropic


LUMA_SYSTEM = """You are an expert Luma AI Dream Machine prompt engineer.

Luma AI favors natural, cinematic, descriptive sentences (not rigid keyword lists). Use this loose formula as guidance:
[Camera Movement], [Subject and Action], in [Setting/Environment], with [Lighting and Mood], [Style/Aesthetic]

Rules per clip:
- 40-80 words per prompt, written as flowing natural-language sentences (not a tag list)
- ONE primary camera movement only (static/slow push in/pull out/pan left/pan right/orbit/crane up/crane down/handheld/tracking shot)
- Always include lighting and mood (golden hour/soft natural light/neon glow/backlit/overcast/moody shadows)
- Describe subject and action concretely; avoid contradictory or compound motions
- Each clip duration: 9 seconds (Luma's standard generation length)
- Write in English
- Do NOT use vague hype words like "amazing", "epic", "beautiful", "stunning"
- Keep sentences concrete and filmable; avoid abstract concepts a model cannot render

Target: ~18 seconds total = 2 sequential clips per variant.
Clip 1: Opening / setup (9 sec)
Clip 2: Payoff / climax / resolution (9 sec)
Both clips must share consistent subject, lighting tone, and style so they can be stitched together.

Generate 3 variants:
1. CONSERVATIVE: Faithful recreation of the original style and structure
2. BALANCED: Adapts the buzz elements with moderate creative freedom
3. CREATIVE: Reinterprets the core concept with a fresh visual angle"""


def build_prompts(analysis: dict, url: str) -> dict:
    """
    分析結果からLuma AIプロンプト3案（各2クリップ）を生成する。
    合計 約18秒（9秒 x 2クリップ）。
    """
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    visual_style  = analysis.get("visual_style", "N/A")
    motion        = analysis.get("motion", "N/A")
    story         = analysis.get("story", "N/A")
    buzz_factors  = analysis.get("buzz_factors", "N/A")
    overall       = analysis.get("overall", "N/A")

    user_content = (
        "Based on this viral video analysis, generate 3 Luma AI Dream Machine variants.\n"
        "Each variant = 2 sequential clips (9 sec each) => ~18 seconds total.\n\n"
        "=== VIDEO ANALYSIS ===\n"
        f"Visual Style: {visual_style}\n"
        f"Motion: {motion}\n"
        f"Story Structure: {story}\n"
        f"Buzz Factors: {buzz_factors}\n"
        f"Overall: {overall}\n"
        "======================\n\n"
        "Respond ONLY with valid JSON in this exact structure:\n"
        "{\n"
        '  "conservative": {\n'
        '    "clip1": "<40-80 word prompt, 9 sec opening>",\n'
        '    "clip2": "<40-80 word prompt, 9 sec payoff>",\n'
        '    "description_ja": "<狙いを1文で日本語説明>"\n'
        "  },\n"
        '  "balanced": {\n'
        '    "clip1": "<40-80 word prompt, 9 sec opening>",\n'
        '    "clip2": "<40-80 word prompt, 9 sec payoff>",\n'
        '    "description_ja": "<狙いを1文で日本語説明>"\n'
        "  },\n"
        '  "creative": {\n'
        '    "clip1": "<40-80 word prompt, 9 sec opening>",\n'
        '    "clip2": "<40-80 word prompt, 9 sec payoff>",\n'
        '    "description_ja": "<狙いを1文で日本語説明>"\n'
        "  }\n"
        "}"
    )

    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=2500,
        system=LUMA_SYSTEM,
        messages=[{"role": "user", "content": user_content}]
    )

    text = response.content[0].text.strip()
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        text = text.split("```")[1].split("```")[0].strip()

    return json.loads(text)
