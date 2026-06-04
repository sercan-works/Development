"""
Instagram Graph API Custom Tool
--------------------------------
Bu modül, CrewAI ajanlarının kullanabileceği bir `@tool` fonksiyonu sağlar.

Meta'nın Instagram Content Publishing API'si iki adımdan oluşur:
  1) POST /{ig-user-id}/media          -> bir "media container" oluştur
  2) POST /{ig-user-id}/media_publish  -> container'ı yayınla

Önemli:
  - Hesabınız bir "Instagram Business" veya "Creator" hesabı olmalı.
  - Bir Facebook Sayfası'na bağlı olmalı.
  - Erişim token'ı `instagram_basic`, `instagram_content_publish`,
    `pages_show_list`, `pages_read_engagement` izinlerine sahip olmalı.

Dokümantasyon:
  https://developers.facebook.com/docs/instagram-api/guides/content-publishing
"""

from __future__ import annotations

import os
from typing import Type

import requests
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

GRAPH_API_BASE = "https://graph.facebook.com"
REQUEST_TIMEOUT = 30  # saniye


class InstagramPublishInput(BaseModel):
    """`publish_instagram_post` aracının girdi şeması."""

    caption: str = Field(
        ...,
        description=(
            "Instagram gönderisinin metni. Caption + hashtag + CTA bu tek "
            "string içinde birleştirilmiş olmalı."
        ),
    )
    image_url: str = Field(
        ...,
        description=(
            "Yayınlanacak görselin herkese açık (publicly accessible) HTTPS "
            "URL'si. Meta bu URL'i kendi sunucusundan indirir."
        ),
    )


class InstagramPublishTool(BaseTool):
    name: str = "publish_instagram_post"
    description: str = (
        "Verilen caption ve image_url'i Meta Instagram Graph API üzerinden "
        "bağlı Instagram Business hesabında yayınlar. Başarı durumunda "
        "yayınlanan gönderinin Instagram media ID'sini döndürür."
    )
    args_schema: Type[BaseModel] = InstagramPublishInput

    def _run(self, caption: str, image_url: str) -> str:
        access_token = os.getenv("META_ACCESS_TOKEN")
        ig_user_id = os.getenv("META_INSTAGRAM_BUSINESS_ACCOUNT_ID")
        api_version = os.getenv("META_GRAPH_API_VERSION", "v21.0")

        if not access_token or not ig_user_id:
            return (
                "HATA: META_ACCESS_TOKEN veya "
                "META_INSTAGRAM_BUSINESS_ACCOUNT_ID .env dosyasında tanımlı "
                "değil. Yayınlama iptal edildi."
            )

        base_url = f"{GRAPH_API_BASE}/{api_version}/{ig_user_id}"

        # 1) Media container oluştur
        try:
            create_resp = requests.post(
                f"{base_url}/media",
                data={
                    "image_url": image_url,
                    "caption": caption,
                    "access_token": access_token,
                },
                timeout=REQUEST_TIMEOUT,
            )
            create_resp.raise_for_status()
        except requests.RequestException as exc:
            return f"HATA (media container): {exc} | Yanıt: {getattr(exc.response, 'text', '')}"

        creation_id = create_resp.json().get("id")
        if not creation_id:
            return f"HATA: Media container ID alınamadı. Yanıt: {create_resp.text}"

        # 2) Container'ı yayınla
        try:
            publish_resp = requests.post(
                f"{base_url}/media_publish",
                data={
                    "creation_id": creation_id,
                    "access_token": access_token,
                },
                timeout=REQUEST_TIMEOUT,
            )
            publish_resp.raise_for_status()
        except requests.RequestException as exc:
            return (
                f"HATA (media_publish): {exc} | Container ID: {creation_id} | "
                f"Yanıt: {getattr(exc.response, 'text', '')}"
            )

        media_id = publish_resp.json().get("id")
        if not media_id:
            return f"HATA: Yayın sonrası media ID alınamadı. Yanıt: {publish_resp.text}"

        return (
            f"BAŞARILI: Gönderi yayınlandı. Instagram Media ID: {media_id}. "
            f"Container ID: {creation_id}."
        )


# Crew tarafından import edilecek tek bir tool örneği:
publish_instagram_post = InstagramPublishTool()
