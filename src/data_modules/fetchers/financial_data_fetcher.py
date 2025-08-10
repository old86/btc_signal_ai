"""
Fundamental Financial Data Fetcher.

This module provides high-level functions to fetch financial statements,
such as income statements, balance sheets, and cash flow statements.
"""
from typing import Optional, Dict, Any
import pandas as pd

from src.app_core.logger import logger
from src.data_modules.connectors import AlphaVantageConnector

class FinancialDataFetcher:
    """
    A high-level fetcher for company financial statements.
    """
    def __init__(self):
        self.av_connector = AlphaVantageConnector()
        logger.info("FinancialDataFetcher initialized.")

    async def _fetch_statement(
        self,
        function_name: str,
        symbol: str
    ) -> Optional[pd.DataFrame]:
        """
        A generic internal method to fetch and parse a financial statement.

        Args:
            function_name: The Alpha Vantage API function name.
            symbol: The stock symbol.

        Returns:
            A pandas DataFrame containing the financial statement, or None on error.
        """
        logger.info(f"Fetching {function_name} for {symbol}.")
        params = {"function": function_name, "symbol": symbol}
        raw_data = await self.av_connector.get_request(params)

        if not raw_data:
            logger.error(f"Could not fetch {function_name} for {symbol}.")
            return None

        # The data is typically split into 'annualReports' and 'quarterlyReports'.
        # We will focus on annual reports for this skeleton.
        report_key = "annualReports"
        if report_key not in raw_data:
            logger.warning(f"No '{report_key}' found in the response for {symbol}.")
            return None

        try:
            df = pd.DataFrame(raw_data[report_key])
            # The API returns 'None' as a string, which needs to be replaced.
            df.replace("None", pd.NA, inplace=True)
            # Convert fiscalDateEnding to datetime
            df['fiscalDateEnding'] = pd.to_datetime(df['fiscalDateEnding'])

            # Convert all other columns to numeric, coercing errors
            for col in df.columns:
                if col != 'fiscalDateEnding' and col != 'reportedCurrency':
                    df[col] = pd.to_numeric(df[col], errors='coerce')

            logger.info(f"Successfully fetched and parsed {function_name} for {symbol}.")
            return df

        except Exception as e:
            logger.error(f"Failed to process {function_name} data for {symbol}: {e}", exc_info=True)
            return None

    async def fetch_income_statement(self, symbol: str) -> Optional[pd.DataFrame]:
        """Fetches the annual income statement for a given symbol."""
        return await self._fetch_statement("INCOME_STATEMENT", symbol)

    async def fetch_balance_sheet(self, symbol: str) -> Optional[pd.DataFrame]:
        """Fetches the annual balance sheet for a given symbol."""
        return await self._fetch_statement("BALANCE_SHEET", symbol)

    async def fetch_cash_flow(self, symbol: str) -> Optional[pd.DataFrame]:
        """Fetches the annual cash flow statement for a given symbol."""
        return await self._fetch_statement("CASH_FLOW", symbol)

    async def fetch_company_overview(self, symbol: str) -> Optional[Dict[str, Any]]:
        """
        Fetches the company overview/profile data.

        Args:
            symbol: The stock symbol.

        Returns:
            A dictionary of company profile data, or None on error.
        """
        logger.info(f"Fetching company overview for {symbol}.")
        return await self.av_connector.get_company_overview(symbol)

    async def close_connectors(self):
        """Closes the underlying connector."""
        await self.av_connector.close()
        logger.info("Connector in FinancialDataFetcher has been closed.")
