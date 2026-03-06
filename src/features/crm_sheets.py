"""
CRM via Google Sheets — Store customer data and order history.

Automatically logs:
  - New customer contact info
  - Conversation summaries
  - Order inquiries
  - Follow-up actions

Setup:
  1. Create a Google Cloud project
  2. Enable Google Sheets API
  3. Create a Service Account and download credentials JSON
  4. Share your Google Sheet with the service account email
  5. Set GOOGLE_CREDENTIALS_PATH and CRM_SHEET_ID in .env

Upsell value: +Rp 500,000
"""

import os
import json
from datetime import datetime
from typing import Dict, List, Optional
from dotenv import load_dotenv

load_dotenv()


class CRMIntegration:
    """
    Google Sheets CRM integration for customer data management.

    Worksheets created automatically:
      - "Customers" : Customer contact info
      - "Conversations" : Chat logs and summaries
      - "Inquiries" : Product/service inquiries
      - "Orders" : Order tracking
    """

    HEADERS = {
        "Customers": ["Timestamp", "User ID", "Name", "Username", "Phone", "Language", "Notes"],
        "Conversations": ["Timestamp", "User ID", "Message", "Response", "Session Length"],
        "Inquiries": ["Timestamp", "User ID", "Product", "Inquiry Type", "Status"],
        "Orders": ["Timestamp", "User ID", "Order ID", "Items", "Total", "Status"],
    }

    def __init__(self):
        self.credentials_path = os.getenv("GOOGLE_CREDENTIALS_PATH")
        self.sheet_id = os.getenv("CRM_SHEET_ID")
        self._client = None
        self._sheet = None
        self._initialized = False

        if self.credentials_path and self.sheet_id:
            self._try_connect()

    def _try_connect(self) -> None:
        """Attempt to connect to Google Sheets."""
        try:
            import gspread
            from google.oauth2.service_account import Credentials

            scopes = [
                "https://spreadsheets.google.com/feeds",
                "https://www.googleapis.com/auth/drive",
            ]
            creds = Credentials.from_service_account_file(
                self.credentials_path, scopes=scopes
            )
            self._client = gspread.authorize(creds)
            self._sheet = self._client.open_by_key(self.sheet_id)
            self._ensure_worksheets()
            self._initialized = True
            print("✅ Google Sheets CRM connected.")
        except ImportError:
            print("⚠️ gspread not installed. Run: pip install gspread google-auth")
        except FileNotFoundError:
            print(f"⚠️ Google credentials not found at: {self.credentials_path}")
        except Exception as e:
            print(f"⚠️ CRM connection failed: {e}")

    def _ensure_worksheets(self) -> None:
        """Create required worksheets if they don't exist."""
        existing = [ws.title for ws in self._sheet.worksheets()]
        for sheet_name, headers in self.HEADERS.items():
            if sheet_name not in existing:
                ws = self._sheet.add_worksheet(sheet_name, rows=1000, cols=len(headers))
                ws.append_row(headers)

    def log_customer(
        self,
        user_id: str,
        name: str,
        username: str = "",
        phone: str = "",
        language: str = "en",
        notes: str = "",
    ) -> bool:
        """
        Log or update a customer record.

        Args:
            user_id: Unique identifier (Telegram user_id, etc.)
            name: Customer's full name.
            username: Platform username (@handle).
            phone: Phone number if available.
            language: Detected language code.
            notes: Additional notes.

        Returns:
            True if logged successfully.
        """
        if not self._initialized:
            return False

        try:
            ws = self._sheet.worksheet("Customers")
            # Check if customer exists (by user_id in column B)
            records = ws.get_all_values()
            for i, row in enumerate(records[1:], start=2):  # Skip header
                if len(row) > 1 and row[1] == str(user_id):
                    return True  # Customer already exists, skip

            ws.append_row([
                datetime.now().isoformat(),
                str(user_id),
                name,
                username,
                phone,
                language,
                notes,
            ])
            return True
        except Exception as e:
            print(f"CRM log_customer error: {e}")
            return False

    def log_inquiry(
        self,
        user_id: str,
        product: str,
        inquiry_type: str = "general",
        status: str = "open",
    ) -> bool:
        """
        Log a product or service inquiry.

        Args:
            user_id: Customer identifier.
            product: Product or service mentioned.
            inquiry_type: Type (price, stock, shipping, etc.)
            status: open, resolved, escalated.
        """
        if not self._initialized:
            return False

        try:
            ws = self._sheet.worksheet("Inquiries")
            ws.append_row([
                datetime.now().isoformat(),
                str(user_id),
                product,
                inquiry_type,
                status,
            ])
            return True
        except Exception as e:
            print(f"CRM log_inquiry error: {e}")
            return False

    def log_conversation(
        self,
        user_id: str,
        message: str,
        response: str,
        session_length: int = 0,
    ) -> bool:
        """Log a conversation exchange."""
        if not self._initialized:
            return False

        try:
            ws = self._sheet.worksheet("Conversations")
            ws.append_row([
                datetime.now().isoformat(),
                str(user_id),
                message[:500],
                response[:500],
                session_length,
            ])
            return True
        except Exception as e:
            print(f"CRM log_conversation error: {e}")
            return False

    def get_customer_info(self, user_id: str) -> Optional[Dict]:
        """Retrieve stored customer information."""
        if not self._initialized:
            return None

        try:
            ws = self._sheet.worksheet("Customers")
            records = ws.get_all_records()
            for record in records:
                if str(record.get("User ID", "")) == str(user_id):
                    return record
        except Exception:
            pass
        return None

    @property
    def is_connected(self) -> bool:
        """Check if CRM is properly connected."""
        return self._initialized
