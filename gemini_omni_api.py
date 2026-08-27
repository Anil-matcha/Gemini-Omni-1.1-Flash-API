"""A small Python client for the Gemini Omni video generation API."""

import os
import time
from typing import Any, Dict, Iterable, Optional

import requests
from dotenv import load_dotenv

load_dotenv()


class GeminiOmniAPI:
    """Submit Gemini Omni video jobs and retrieve their asynchronous results."""

    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None):
        self.api_key = api_key or os.getenv("MUAPI_API_KEY")
        if not self.api_key:
            raise ValueError("An API key is required. Set MUAPI_API_KEY or pass api_key.")
        self.base_url = (base_url or os.getenv("GEMINI_OMNI_API_BASE_URL") or "https://api.muapi.ai/api/v1").rstrip("/")
        self.headers = {"x-api-key": self.api_key, "Content-Type": "application/json"}

    def text_to_video(
        self, prompt: str, *, duration: int = 8, resolution: str = "1080p",
        aspect_ratio: str = "16:9", audio_ids: Optional[Iterable[str]] = None,
        character_ids: Optional[Iterable[str]] = None, seed: int = 0,
    ) -> Dict[str, Any]:
        """Generate a video with synchronized audio from a text prompt."""
        payload: Dict[str, Any] = {
            "prompt": prompt, "duration": duration, "resolution": resolution,
            "aspect_ratio": aspect_ratio, "seed": seed,
        }
        if audio_ids:
            payload["audio_ids"] = list(audio_ids)
        if character_ids:
            payload["character_ids"] = list(character_ids)
        return self._post("gemini-omni-text-to-video", payload)

    def image_to_video(
        self, prompt: str, image_urls: Iterable[str], *, duration: int = 8,
        resolution: str = "1080p", aspect_ratio: str = "16:9",
        audio_ids: Optional[Iterable[str]] = None,
        character_ids: Optional[Iterable[str]] = None, seed: int = 0,
    ) -> Dict[str, Any]:
        """Animate 1-7 reference images with a text motion prompt."""
        payload: Dict[str, Any] = {
            "prompt": prompt, "image_urls": list(image_urls), "duration": duration,
            "resolution": resolution, "aspect_ratio": aspect_ratio, "seed": seed,
        }
        if audio_ids:
            payload["audio_ids"] = list(audio_ids)
        if character_ids:
            payload["character_ids"] = list(character_ids)
        return self._post("gemini-omni-image-to-video", payload)

    def video_edit(
        self, prompt: str, *, video_url: Optional[str] = None,
        image_urls: Optional[Iterable[str]] = None, trim_start: int = 0,
        trim_end: int = 10, duration: int = 8, resolution: str = "1080p",
        aspect_ratio: str = "16:9", audio_ids: Optional[Iterable[str]] = None,
        character_ids: Optional[Iterable[str]] = None, seed: int = 0,
    ) -> Dict[str, Any]:
        """Restyle, relight, or rewrite a source clip with a text edit prompt.
        Provide video_url and/or image_urls; trim_end must be within 10s of trim_start."""
        payload: Dict[str, Any] = {
            "prompt": prompt, "trim_start": trim_start, "trim_end": trim_end,
            "duration": duration, "resolution": resolution,
            "aspect_ratio": aspect_ratio, "seed": seed,
        }
        if video_url:
            payload["video_url"] = video_url
        if image_urls:
            payload["image_urls"] = list(image_urls)
        if audio_ids:
            payload["audio_ids"] = list(audio_ids)
        if character_ids:
            payload["character_ids"] = list(character_ids)
        return self._post("gemini-omni-video-edit", payload)

    def create_audio_profile(self, name: str, preset_voice: str, *, style_description: Optional[str] = None) -> Dict[str, Any]:
        """Create a reusable voice profile from one of the preset voices. Returns an audioId
        to pass in audio_ids on subsequent video generations."""
        payload: Dict[str, Any] = {"name": name, "preset_voice": preset_voice}
        if style_description:
            payload["style_description"] = style_description
        return self._post("gemini-omni-audio", payload)

    def create_character_profile(self, name: str, image_url: str, *, description: Optional[str] = None) -> Dict[str, Any]:
        """Create a reusable character profile from one reference image. Returns a characterId
        to pass in character_ids on subsequent video generations."""
        payload: Dict[str, Any] = {"name": name, "image_url": image_url}
        if description:
            payload["description"] = description
        return self._post("gemini-omni-character", payload)

    def upload_file(self, file_path: str) -> Dict[str, Any]:
        """Upload a local reference asset for a subsequent generation request."""
        with open(file_path, "rb") as file_data:
            response = requests.post(
                f"{self.base_url}/upload_file", headers={"x-api-key": self.api_key},
                files={"file": file_data}, timeout=120,
            )
        response.raise_for_status()
        return response.json()

    def get_result(self, request_id: str) -> Dict[str, Any]:
        """Retrieve the current state and output of a generation job."""
        response = requests.get(f"{self.base_url}/predictions/{request_id}/result", headers=self.headers, timeout=30)
        response.raise_for_status()
        return response.json()

    def wait_for_completion(self, request_id: str, poll_interval: int = 5, timeout: int = 900) -> Dict[str, Any]:
        """Poll a job until it completes, fails, or reaches the timeout."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            result = self.get_result(request_id)
            status = result.get("status", "").lower()
            if status in {"completed", "succeeded", "success"}:
                return result
            if status in {"failed", "error", "cancelled"}:
                raise RuntimeError(f"Gemini Omni generation {status}: {result.get('error', result)}")
            time.sleep(poll_interval)
        raise TimeoutError(f"Timed out waiting for Gemini Omni job {request_id}.")

    def _post(self, path: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        response = requests.post(f"{self.base_url}/{path}", json=payload, headers=self.headers, timeout=120)
        response.raise_for_status()
        return response.json()
