"""MCP server exposing the Gemini Omni Python client as agent tools."""

import json
from typing import Optional

from mcp.server.fastmcp import FastMCP
from gemini_omni_api import GeminiOmniAPI

mcp = FastMCP("Gemini Omni 1.1 Flash API Server")


def _api() -> GeminiOmniAPI:
    return GeminiOmniAPI()


@mcp.tool()
def text_to_video(
    prompt: str, duration: int = 8, resolution: str = "1080p",
    aspect_ratio: str = "16:9", audio_ids: Optional[list[str]] = None,
    character_ids: Optional[list[str]] = None, seed: int = 0,
) -> str:
    """Generate a Gemini Omni video with synchronized audio from a descriptive text prompt."""
    return json.dumps(
        _api().text_to_video(
            prompt, duration=duration, resolution=resolution, aspect_ratio=aspect_ratio,
            audio_ids=audio_ids, character_ids=character_ids, seed=seed,
        ),
        indent=2,
    )


@mcp.tool()
def image_to_video(
    prompt: str, image_urls: list[str], duration: int = 8, resolution: str = "1080p",
    aspect_ratio: str = "16:9", audio_ids: Optional[list[str]] = None,
    character_ids: Optional[list[str]] = None, seed: int = 0,
) -> str:
    """Animate 1-7 reference image URLs into a Gemini Omni video with synchronized audio."""
    return json.dumps(
        _api().image_to_video(
            prompt, image_urls, duration=duration, resolution=resolution,
            aspect_ratio=aspect_ratio, audio_ids=audio_ids, character_ids=character_ids, seed=seed,
        ),
        indent=2,
    )


@mcp.tool()
def video_edit(
    prompt: str, video_url: Optional[str] = None, image_urls: Optional[list[str]] = None,
    trim_start: int = 0, trim_end: int = 10, duration: int = 8, resolution: str = "1080p",
    aspect_ratio: str = "16:9", audio_ids: Optional[list[str]] = None,
    character_ids: Optional[list[str]] = None, seed: int = 0,
) -> str:
    """Restyle, relight, or rewrite a source video clip from a text edit prompt."""
    return json.dumps(
        _api().video_edit(
            prompt, video_url=video_url, image_urls=image_urls, trim_start=trim_start,
            trim_end=trim_end, duration=duration, resolution=resolution,
            aspect_ratio=aspect_ratio, audio_ids=audio_ids, character_ids=character_ids, seed=seed,
        ),
        indent=2,
    )


@mcp.tool()
def create_audio_profile(name: str, preset_voice: str, style_description: Optional[str] = None) -> str:
    """Create a reusable Gemini Omni voice profile from a preset voice."""
    return json.dumps(_api().create_audio_profile(name, preset_voice, style_description=style_description), indent=2)


@mcp.tool()
def create_character_profile(name: str, image_url: str, description: Optional[str] = None) -> str:
    """Create a reusable Gemini Omni character profile from a reference image."""
    return json.dumps(_api().create_character_profile(name, image_url, description=description), indent=2)


@mcp.tool()
def get_task_status(request_id: str) -> str:
    """Get the status and outputs for a Gemini Omni generation job."""
    return json.dumps(_api().get_result(request_id), indent=2)


if __name__ == "__main__":
    mcp.run()
