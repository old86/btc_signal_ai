"""
API Connector for the Korea Exchange (KRX).

This module provides a low-level client for fetching data from the KRX public
data portal. It handles the specific request patterns and data formats
required by the KRX API.
"""
import httpx
from typing import Dict, Any, Optional

from src.app_core.logger import logger
from src.app_core.utils.decorators import async_time_execution

class KRXConnector:
    """
    An asynchronous wrapper for the KRX Data Portal API.

    The KRX API often involves generating a one-time code from their website
    and using it in subsequent requests. This connector simplifies that process.
    """
    BASE_URL = "http://data.krx.co.kr/comm/bldAttendant/getJsonData.cmd"

    def __init__(self):
        # The KRX API often requires specific headers to mimic a browser request.
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Referer": "http://data.krx.co.kr/contents/MDC/MDI/mdiLoader/index.cmd?menuId=MDC0201",
        }
        self.client = httpx.AsyncClient(headers=self.headers, timeout=30.0)
        logger.info("KRXConnector initialized.")

    @async_time_execution
    async def post_request(self, form_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Makes a POST request to the KRX data endpoint.

        Args:
            form_data: A dictionary of form data to be sent in the request body.

        Returns:
            A dictionary containing the JSON response, or None if an error occurs.
        """
        bld = form_data.get("bld", "UNKNOWN_BLD")
        logger.debug(f"Requesting '{bld}' from KRX with form data.")

        try:
            response = await self.client.post(self.BASE_URL, data=form_data)
            response.raise_for_status()
            return response.json()

        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error occurred while calling KRX API: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            logger.error(f"Request error occurred while calling KRX API: {e}")
            return None
        except Exception as e:
            logger.error(f"An unexpected error occurred in KRXConnector: {e}", exc_info=True)
            return None

    async def get_stock_prices(self, trade_date: str) -> Optional[Dict[str, Any]]:
        """
        Fetches the closing prices for all stocks on a given date.

        Args:
            trade_date: The date in 'YYYYMMDD' format.

        Returns:
            The JSON response from the API.
        """
        form_data = {
            "bld": "dbms/MDC/STAT/standard/MDCSTAT01501",
            "mktId": "ALL", # 'STK' for KOSPI, 'KSQ' for KOSDAQ, 'ALL' for both
            "trdDd": trade_date,
            "share": "1",
            "money": "1",
            "csvxls_isNo": "false",
        }
        return await self.post_request(form_data)

    async def get_index_levels(self, trade_date: str) -> Optional[Dict[str, Any]]:
        """
        Fetches the levels for major indices (KOSPI, KOSDAQ) on a given date.

        Args:
            trade_date: The date in 'YYYYMMDD' format.

        Returns:
            The JSON response from the API.
        """
        form_data = {
            "bld": "dbms/MDC/STAT/standard/MDCSTAT00101",
            "idxIndCd": "0001", # '0001' for KOSPI, '1001' for KOSDAQ 100
            "trdDd": trade_date,
            "strtDd": trade_date,
            "endDd": trade_date,
            "adjStkPrc_check": "Y",
            "csvxls_isNo": "false",
        }
        return await self.post_request(form_data)

    async def close(self):
        """Closes the underlying HTTP client."""
        await self.client.aclose()
        logger.info("KRXConnector client closed.")
