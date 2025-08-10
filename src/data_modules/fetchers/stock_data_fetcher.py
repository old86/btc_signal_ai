"""
Stock Data Fetcher.

This module provides high-level functions to fetch stock price and volume data
from various sources. It uses the low-level connectors and is responsible for
parsing the raw API responses into a clean, unified format.
"""
from typing import Optional, List
import pandas as pd

from src.app_core.logger import logger
from src.data_modules.connectors import AlphaVantageConnector, KRXConnector
# from src.database.schemas import StockDataCreate # Example schema for data structure

class StockDataFetcher:
    """
    A high-level fetcher for historical and real-time stock data.
    """
    def __init__(self):
        self.av_connector = AlphaVantageConnector()
        self.krx_connector = KRXConnector()
        logger.info("StockDataFetcher initialized.")

    async def fetch_daily_us_stock(
        self,
        symbol: str,
        output_size: str = "compact"
    ) -> Optional[pd.DataFrame]:
        """
        Fetches daily adjusted time series data for a US stock from Alpha Vantage.

        Args:
            symbol: The stock symbol (e.g., 'AAPL').
            output_size: 'compact' for 100 days, 'full' for full history.

        Returns:
            A pandas DataFrame with columns [date, open, high, low, close, volume, adjusted_close, dividend_amount, split_coefficient],
            or None if fetching fails.
        """
        logger.info(f"Fetching daily data for US stock: {symbol}")
        raw_data = await self.av_connector.get_daily_adjusted(symbol, output_size)

        if not raw_data or "Time Series (Daily)" not in raw_data:
            logger.error(f"Could not fetch or parse daily data for {symbol}.")
            return None

        try:
            df = pd.DataFrame.from_dict(raw_data["Time Series (Daily)"], orient='index')
            df.index = pd.to_datetime(df.index)
            df.rename(columns={
                "1. open": "open",
                "2. high": "high",
                "3. low": "low",
                "4. close": "close",
                "5. adjusted close": "adjusted_close",
                "6. volume": "volume",
                "7. dividend amount": "dividend_amount",
                "8. split coefficient": "split_coefficient",
            }, inplace=True)

            # Convert columns to numeric types
            for col in df.columns:
                df[col] = pd.to_numeric(df[col])

            df.sort_index(ascending=True, inplace=True)
            df.reset_index(inplace=True)
            df.rename(columns={'index': 'date'}, inplace=True)

            logger.info(f"Successfully fetched and parsed {len(df)} data points for {symbol}.")
            return df

        except Exception as e:
            logger.error(f"Failed to process data for {symbol}: {e}", exc_info=True)
            return None

    async def fetch_daily_kr_stocks(self, trade_date: str) -> Optional[pd.DataFrame]:
        """
        Fetches daily closing prices for all Korean stocks from KRX.

        Args:
            trade_date: The date in 'YYYYMMDD' format.

        Returns:
            A pandas DataFrame with columns [code, name, price, volume, ...], or None.
        """
        logger.info(f"Fetching daily data for all KRX stocks on {trade_date}")
        raw_data = await self.krx_connector.get_stock_prices(trade_date)

        if not raw_data or "OutBlock_1" not in raw_data:
            logger.error("Could not fetch or parse KRX stock data.")
            return None

        try:
            df = pd.DataFrame(raw_data["OutBlock_1"])
            # The column names from KRX can be cryptic. Renaming is crucial.
            # Example renaming, actual names may vary.
            df.rename(columns={
                "ISU_SRT_CD": "code",
                "ISU_ABBRV": "name",
                "TDD_CLSPRC": "price",
                "ACC_TRDVOL": "volume",
                "ACC_TRDVAL": "value",
                "MKTCAP": "market_cap",
            }, inplace=True)

            logger.info(f"Successfully fetched {len(df)} KRX stock records for {trade_date}.")
            return df

        except Exception as e:
            logger.error(f"Failed to process KRX data: {e}", exc_info=True)
            return None

    async def close_connectors(self):
        """Closes all underlying connectors."""
        await self.av_connector.close()
        await self.krx_connector.close()
        logger.info("All connectors in StockDataFetcher have been closed.")
