"""
Order Tracking — Integrate with Indonesian courier services.

Supports:
  - JNE (jne.co.id)
  - J&T Express
  - SiCepat
  - Anteraja
  - ID Express

Uses free tracking APIs where available, with fallback to manual lookup.

Upsell value: +Rp 500,000
"""

import os
import json
import requests
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path


class OrderTracker:
    """
    Track shipments from Indonesian courier services.

    For production, integrate with:
      - binderbyte.com (aggregated tracking API, has free tier)
      - raja-ongkir.com (shipping cost + tracking)
      - Direct courier APIs
    """

    COURIER_INFO = {
        "jne": {
            "name": "JNE Express",
            "tracking_url": "https://www.jne.co.id/id/tracking/trace",
            "prefix_patterns": ["JNE", "JNTR"],
        },
        "jnt": {
            "name": "J&T Express",
            "tracking_url": "https://www.jet.co.id/track",
            "prefix_patterns": ["JP", "JT"],
        },
        "sicepat": {
            "name": "SiCepat",
            "tracking_url": "https://www.sicepat.com/checkAwb",
            "prefix_patterns": ["SCP", "SICP"],
        },
        "anteraja": {
            "name": "Anteraja",
            "tracking_url": "https://anteraja.id/tracking",
            "prefix_patterns": ["ANT"],
        },
        "pos": {
            "name": "Pos Indonesia",
            "tracking_url": "https://www.posindonesia.co.id/id/tracking",
            "prefix_patterns": ["POS"],
        },
    }

    def __init__(self, api_key: str = None):
        """
        Initialize order tracker.

        Args:
            api_key: Optional BinderByte or similar aggregator API key.
                     Get free key at: https://api.binderbyte.com
        """
        self.api_key = api_key or os.getenv("TRACKING_API_KEY", "")
        self.base_url = "https://api.binderbyte.com/v1/track"

        # Local order database
        self.orders_file = Path("./data/sample_orders.json")

    def detect_courier(self, tracking_number: str) -> Optional[str]:
        """
        Detect the courier from a tracking number.

        Args:
            tracking_number: The AWB/tracking number.

        Returns:
            Courier code (e.g., "jne") or None if unknown.
        """
        tn_upper = tracking_number.upper()
        for courier_code, info in self.COURIER_INFO.items():
            for prefix in info["prefix_patterns"]:
                if tn_upper.startswith(prefix):
                    return courier_code
        return None

    def track_shipment(self, tracking_number: str, courier: str = None) -> dict:
        """
        Track a shipment by tracking number.

        Args:
            tracking_number: AWB or tracking number.
            courier: Courier code. Auto-detected if not provided.

        Returns:
            Dict with tracking status and history.
        """
        # Auto-detect courier
        if not courier:
            courier = self.detect_courier(tracking_number)

        if not courier:
            return {
                "success": False,
                "message": (
                    f"Could not detect courier for tracking number '{tracking_number}'. "
                    "Please specify the courier (JNE, J&T, SiCepat, etc.)"
                ),
            }

        # Try API if key available
        if self.api_key:
            result = self._track_via_api(tracking_number, courier)
            if result.get("success"):
                return result

        # Fallback to formatted message with tracking URL
        return self._get_tracking_instructions(tracking_number, courier)

    def _track_via_api(self, tracking_number: str, courier: str) -> dict:
        """Track via BinderByte API."""
        try:
            response = requests.get(
                self.base_url,
                params={
                    "api_key": self.api_key,
                    "courier": courier,
                    "awb": tracking_number,
                },
                timeout=10,
            )
            data = response.json()

            if data.get("status") == 200:
                summary = data.get("data", {}).get("summary", {})
                history = data.get("data", {}).get("history", [])
                courier_info = self.COURIER_INFO.get(courier, {})

                return {
                    "success": True,
                    "tracking_number": tracking_number,
                    "courier": courier_info.get("name", courier.upper()),
                    "status": summary.get("status", "Unknown"),
                    "description": summary.get("desc", ""),
                    "origin": summary.get("origin", ""),
                    "destination": summary.get("destination", ""),
                    "date": summary.get("date", ""),
                    "history": history[:5],  # Last 5 events
                }
        except Exception:
            pass

        return {"success": False}

    def _get_tracking_instructions(self, tracking_number: str, courier: str) -> dict:
        """Return tracking URL if API is not available."""
        courier_info = self.COURIER_INFO.get(courier, {})
        tracking_url = courier_info.get("tracking_url", "#")

        return {
            "success": True,
            "tracking_number": tracking_number,
            "courier": courier_info.get("name", courier.upper()),
            "status": "Check online",
            "message": (
                f"Track your {courier_info.get('name', courier.upper())} shipment:\n"
                f"AWB: {tracking_number}\n"
                f"Track at: {tracking_url}"
            ),
            "manual": True,
        }

    def format_tracking_result(self, result: dict) -> str:
        """Format tracking result as a readable message."""
        if not result.get("success"):
            return f"❌ {result.get('message', 'Tracking failed. Please try again.')}"

        if result.get("manual"):
            return (
                f"📦 **Shipment Tracking**\n\n"
                f"Courier: {result['courier']}\n"
                f"AWB: `{result['tracking_number']}`\n\n"
                f"🔗 {result.get('message', '')}"
            )

        lines = [
            f"📦 **Shipment Status: {result['status'].upper()}**\n",
            f"Courier: {result['courier']}",
            f"AWB: `{result['tracking_number']}`",
        ]

        if result.get("origin"):
            lines.append(f"From: {result['origin']}")
        if result.get("destination"):
            lines.append(f"To: {result['destination']}")
        if result.get("date"):
            lines.append(f"Last Update: {result['date']}")
        if result.get("description"):
            lines.append(f"\n📍 {result['description']}")

        history = result.get("history", [])
        if history:
            lines.append("\n📋 **Recent Updates:**")
            for event in history[:3]:
                date = event.get("date", "")
                desc = event.get("desc", "")
                lines.append(f"  • {date}: {desc}")

        return "\n".join(lines)
