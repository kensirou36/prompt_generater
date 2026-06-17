"""Claude Vision による動画フレーム分析"""
import base64
import os
from pathlib import Path

import anthropic


def _encode_image(path: str) -> tuple[str, str]:
    """画像をbase64エンコードしてメディアタイプと共に返す"""
    with open(path, "rb") as f:
        data = base64.standard_b64encode(f.read()).decode("utf-8")
    return data, "image/jpeg"


def analyze_frames(frame_paths: list[str], focus: list[str] | None = None) -> dict:
    """
    フレーム群をClaude Visionで分析して構造化データを返す。

    Returns:
        {
          "visual_style": str,   # 映像スタイル・構図
          "motion": str,         # モーション・動き
          "story": str,          # ストーリー・構成
          "buzz_factors": str,   # バズ要因
          "overall": str,        # 総合サマリー
        }
    """
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    all_focus = focus or ["style", "motion", "story", "buzz"]

    # 画像コンテンツブロックを構築（最大10枚）
    image_blocks = []
    for i, path in enumerate(frame_paths[:10]):
        data, media_type = _encode_image(path)
        image_blocks.append({
            "type": "image",
            "source": {"type": "base64", "media_type": media_type, "data": data}
        })
        image_blocks.append({
            "type": "text",
            "text": f"[Frame {i+1}/{len(frame_paths)}]"
        })

    analysis_prompt = f"""
You are a professional video analyst and creative director. Analyze these frames from a viral/trending video.

Analyze the following aspects (respond in structured JSON):

{'''
- visual_style: Camera angles, lighting (golden hour/neon/natural/rim light etc.), color tone, depth of field, composition rules
''' if "style" in all_focus else ""}
{'''
- motion: Camera movement type (push-in/pull-out/pan/tracking/orbit/aerial/handheld/fixed), subject movement, pacing/rhythm, speed
''' if "motion" in all_focus else ""}
{'''
- story: Opening hook (first 3 seconds), narrative structure, climax moment, ending type, overall arc
''' if "story" in all_focus else ""}
{'''
- buzz_factors: Emotional triggers (surprise/joy/awe/nostalgia), relatability, trend alignment, shareability hooks, unique elements
''' if "buzz" in all_focus else ""}
- overall: One-sentence summary of WHY this video is compelling

Respond ONLY with a valid JSON object with keys: visual_style, motion, story, buzz_factors, overall.
Keep each value to 2-4 sentences max. Be specific and concrete.
"""

    message_content = image_blocks + [{"type": "text", "text": analysis_prompt}]

    response = client.messages.create(
        model="claude-opus-4-8",
        max_tokens=1500,
        messages=[{"role": "user", "content": message_content}]
    )

    import json
    text = response.content[0].text.strip()
    # JSONブロックを抽出
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0].strip()
    elif "```" in text:
        text = text.split("```")[1].split("```")[0].strip()

    return json.loads(text)
