"""NSE India Official API Client - Using internal NSE endpoints"""

import aiohttp
import asyncio
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from app.core.logging import get_logger

logger = get_logger(__name__)


class NSEClient:
    """Client for NSE India internal APIs"""
    
    BASE_URL = "https://www.nseindia.com"
    
    # NSE requires specific headers to avoid blocking
    HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Referer': 'https://www.nseindia.com/',
        'Origin': 'https://www.nseindia.com',
        'Connection': 'keep-alive',
    }
    
    def __init__(self):
        self.session: Optional[aiohttp.ClientSession] = None
        self.cookies: Optional[Dict] = None
        self._session_lock = asyncio.Lock()
    
    async def _ensure_session(self):
        """Ensure session is initialized with cookies"""
        async with self._session_lock:
            if self.session is None or self.session.closed:
                logger.info("🔵 NSE API CALL #0: Session Initialization")
                logger.info(f"   URL: {self.BASE_URL}")
                
                connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)
                timeout = aiohttp.ClientTimeout(total=30, connect=10)
                self.session = aiohttp.ClientSession(
                    connector=connector,
                    timeout=timeout,
                    headers=self.HEADERS
                )
                
                # Get cookies by visiting the homepage
                try:
                    async with self.session.get(self.BASE_URL) as response:
                        logger.info(f"   Response Status: {response.status}")
                        
                        if response.status == 200:
                            self.cookies = {k: v.value for k, v in response.cookies.items()}
                            logger.info(f"   ✅ SUCCESS: NSE session initialized with {len(self.cookies)} cookies")
                        elif response.status == 403:
                            # NSE sometimes returns 403, but still sets cookies
                            self.cookies = {k: v.value for k, v in response.cookies.items()}
                            if self.cookies:
                                logger.info(f"   ⚠️  Got 403 but received {len(self.cookies)} cookies - continuing")
                            else:
                                logger.warning(f"   ❌ FAILED: NSE returned 403 with no cookies")
                        else:
                            logger.warning(f"   ❌ FAILED: NSE homepage returned status {response.status}")
                except Exception as e:
                    logger.error(f"   ❌ ERROR: Failed to initialize NSE session: {e}")
    
    async def close(self):
        """Close the session"""
        if self.session and not self.session.closed:
            await self.session.close()
    
    async def get_quote(self, symbol: str) -> Optional[Dict]:
        """Get real-time quote for a symbol
        
        Endpoint: https://www.nseindia.com/api/quote-equity?symbol=RELIANCE
        """
        await self._ensure_session()
        
        url = f"{self.BASE_URL}/api/quote-equity"
        params = {"symbol": symbol}
        
        logger.info(f"🔵 NSE API CALL #1: Quote Data")
        logger.info(f"   URL: {url}")
        logger.info(f"   Params: {params}")
        
        try:
            async with self.session.get(url, params=params, cookies=self.cookies) as response:
                logger.info(f"   Response Status: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"   ✅ SUCCESS: Received quote data for {symbol}")
                    logger.info(f"   Price: ₹{data.get('priceInfo', {}).get('lastPrice', 'N/A')}")
                    return data
                else:
                    logger.warning(f"   ❌ FAILED: NSE quote API returned {response.status} for {symbol}")
                    return None
        except Exception as e:
            logger.error(f"   ❌ ERROR fetching quote for {symbol}: {e}")
            return None
    
    async def get_historical_data(self, symbol: str, days: int = 90) -> Optional[List[Dict]]:
        """Get historical data for a symbol
        
        Note: NSE provides limited historical data through their public API.
        For extensive historical data, you may need to use their paid services.
        """
        await self._ensure_session()
        
        # NSE historical data endpoint (limited)
        url = f"{self.BASE_URL}/api/historical/cm/equity"
        
        to_date = datetime.now()
        from_date = to_date - timedelta(days=days)
        
        params = {
            "symbol": symbol,
            "series": "EQ",
            "from": from_date.strftime("%d-%m-%Y"),
            "to": to_date.strftime("%d-%m-%Y"),
        }
        
        logger.info(f"🔵 NSE API CALL #2: Historical Data ({days} days)")
        logger.info(f"   URL: {url}")
        logger.info(f"   Params: {params}")
        
        try:
            async with self.session.get(url, params=params, cookies=self.cookies) as response:
                logger.info(f"   Response Status: {response.status}")
                
                if response.status == 200:
                    data = await response.json()
                    historical_records = data.get("data", [])
                    logger.info(f"   ✅ SUCCESS: Received {len(historical_records)} historical records for {symbol}")
                    return historical_records
                else:
                    logger.warning(f"   ❌ FAILED: NSE historical API returned {response.status} for {symbol}")
                    return None
        except Exception as e:
            logger.error(f"   ❌ ERROR fetching historical data for {symbol}: {e}")
            return None
    
    async def get_market_status(self) -> Optional[Dict]:
        """Get current market status"""
        await self._ensure_session()
        
        url = f"{self.BASE_URL}/api/marketStatus"
        
        try:
            async with self.session.get(url, cookies=self.cookies) as response:
                if response.status == 200:
                    return await response.json()
                return None
        except Exception as e:
            logger.error(f"Error fetching market status: {e}")
            return None
    
    async def get_indices(self) -> Optional[Dict]:
        """Get major indices data (NIFTY 50, NIFTY BANK, etc.)"""
        await self._ensure_session()
        
        url = f"{self.BASE_URL}/api/allIndices"
        
        try:
            async with self.session.get(url, cookies=self.cookies) as response:
                if response.status == 200:
                    return await response.json()
                return None
        except Exception as e:
            logger.error(f"Error fetching indices: {e}")
            return None


# Global NSE client instance
_nse_client: Optional[NSEClient] = None


async def get_nse_client() -> NSEClient:
    """Get or create global NSE client instance"""
    global _nse_client
    
    if _nse_client is None:
        _nse_client = NSEClient()
    
    return _nse_client


async def fetch_stock_from_nse(symbol: str) -> Optional[Dict]:
    """Fetch stock data from NSE API
    
    Returns:
        Dict with stock data including:
        - symbol, name, sector
        - current_price, previous_close, change_percent
        - volume, open, high, low
        - historical_data (list of OHLCV dicts)
    """
    logger.info(f"")
    logger.info(f"{'='*80}")
    logger.info(f"🚀 FETCHING NSE DATA FOR: {symbol}")
    logger.info(f"{'='*80}")
    
    client = await get_nse_client()
    
    try:
        # Get current quote
        quote_data = await client.get_quote(symbol)
        
        if not quote_data:
            logger.warning(f"No quote data for {symbol}")
            return None
        
        # Extract price info
        price_info = quote_data.get("priceInfo", {})
        metadata = quote_data.get("metadata", {})
        security_info = quote_data.get("securityInfo", {})
        
        current_price = float(price_info.get("lastPrice", 0))
        previous_close = float(price_info.get("previousClose", 0) or price_info.get("close", 0))
        
        if current_price == 0 or previous_close == 0:
            logger.warning(f"Invalid price data for {symbol}")
            return None
        
        change_percent = ((current_price - previous_close) / previous_close) * 100
        
        # Get historical data for technical indicators
        historical_raw = await client.get_historical_data(symbol, days=90)
        historical_data = []
        
        if historical_raw:
            for item in historical_raw:
                try:
                    historical_data.append({
                        "date": item.get("CH_TIMESTAMP", ""),
                        "open": float(item.get("CH_OPENING_PRICE", 0)),
                        "high": float(item.get("CH_TRADE_HIGH_PRICE", 0)),
                        "low": float(item.get("CH_TRADE_LOW_PRICE", 0)),
                        "close": float(item.get("CH_CLOSING_PRICE", 0)),
                        "volume": int(item.get("CH_TOT_TRADED_QTY", 0)),
                    })
                except (ValueError, KeyError) as e:
                    continue
        
        # If no historical data, create dummy entry for current day
        if not historical_data:
            historical_data = [{
                "date": datetime.now().strftime("%Y-%m-%d"),
                "open": float(price_info.get("open", current_price)),
                "high": float(price_info.get("intraDayHighLow", {}).get("max", current_price)),
                "low": float(price_info.get("intraDayHighLow", {}).get("min", current_price)),
                "close": current_price,
                "volume": int(quote_data.get("preOpenMarket", {}).get("totalTradedVolume", 0)),
            }]
        
        # Calculate 20-day average volume
        volumes = [h["volume"] for h in historical_data if h["volume"] > 0]
        volume_avg_20d = int(sum(volumes[-20:]) / len(volumes[-20:])) if len(volumes) >= 20 else (volumes[-1] if volumes else 0)
        
        result = {
            "symbol": symbol,
            "name": security_info.get("longName") or metadata.get("companyName") or symbol,
            "sector": metadata.get("industry", "Unknown"),
            "current_price": current_price,
            "previous_close": previous_close,
            "change_percent": round(change_percent, 2),
            "volume": int(quote_data.get("preOpenMarket", {}).get("totalTradedVolume", 0)),
            "volume_avg_20d": volume_avg_20d,
            "open": float(price_info.get("open", current_price)),
            "high": float(price_info.get("intraDayHighLow", {}).get("max", current_price)),
            "low": float(price_info.get("intraDayHighLow", {}).get("min", current_price)),
            "historical_data": historical_data,
        }
        
        logger.info(f"")
        logger.info(f"✅ SUCCESSFULLY FETCHED NSE DATA FOR {symbol}")
        logger.info(f"   Company: {result['name']}")
        logger.info(f"   Sector: {result['sector']}")
        logger.info(f"   Current Price: ₹{current_price}")
        logger.info(f"   Previous Close: ₹{previous_close}")
        logger.info(f"   Change: {change_percent:+.2f}%")
        logger.info(f"   Historical Records: {len(historical_data)}")
        logger.info(f"{'='*80}")
        logger.info(f"")
        
        return result
        
    except Exception as e:
        logger.error(f"Error fetching NSE data for {symbol}: {e}")
        return None


async def fetch_multiple_stocks_from_nse(symbols: List[str], delay: float = 0.5) -> List[Dict]:
    """Fetch multiple stocks from NSE with rate limiting
    
    Args:
        symbols: List of NSE symbols
        delay: Delay between requests in seconds (default 0.5s = 2 requests/sec)
    """
    results = []
    
    for i, symbol in enumerate(symbols):
        logger.info(f"Fetching {symbol} ({i+1}/{len(symbols)})")
        
        stock_data = await fetch_stock_from_nse(symbol)
        
        if stock_data:
            results.append(stock_data)
        
        # Add delay between requests to avoid rate limiting
        if i < len(symbols) - 1:
            await asyncio.sleep(delay)
    
    logger.info(f"Successfully fetched {len(results)}/{len(symbols)} stocks from NSE")
    return results


# NSE stock symbols (without .NS suffix)
NSE_SYMBOLS = [
    "RELIANCE",
    "TCS",
    "HDFCBANK",
    "INFY",
    "ICICIBANK",
    "HINDUNILVR",
    "ITC",
    "SBIN",
    "BHARTIARTL",
    "KOTAKBANK",
    "LT",
    "AXISBANK",
    "ASIANPAINT",
    "MARUTI",
    "WIPRO",
    "ULTRACEMCO",
    "SUNPHARMA",
    "TITAN",
    "BAJFINANCE",
    "NESTLEIND",
    "HCLTECH",
    "POWERGRID",
    "NTPC",
    "M&M",
    "TATAMOTORS",
]
