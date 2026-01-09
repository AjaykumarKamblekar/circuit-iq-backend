"""NSE Securities Sync Service"""

import aiohttp
import csv
from io import StringIO
from typing import List, Dict
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.stock import Stock
from app.core.logging import get_logger

logger = get_logger(__name__)

NSE_SECURITIES_URL = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"

# NSE India headers to avoid blocking
NSE_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Cache-Control": "max-age=0",
}


async def fetch_nse_securities() -> List[Dict]:
    """
    Fetch all securities available for trading from NSE
    Returns list of dictionaries with stock info
    """
    try:
        logger.info("Fetching securities list from NSE...")
        
        async with aiohttp.ClientSession() as session:
            async with session.get(NSE_SECURITIES_URL, headers=NSE_HEADERS, timeout=30) as response:
                if response.status != 200:
                    logger.error(f"Failed to fetch NSE securities: HTTP {response.status}")
                    return []
                
                content = await response.text()
                
                # Parse CSV
                securities = []
                csv_reader = csv.DictReader(StringIO(content))
                
                for row in csv_reader:
                    # CSV columns: SYMBOL, NAME OF COMPANY, SERIES, DATE OF LISTING, PAID UP VALUE, MARKET LOT, ISIN NUMBER, FACE VALUE
                    symbol = row.get('SYMBOL', '').strip()
                    name = row.get('NAME OF COMPANY', '').strip()
                    series = row.get(' SERIES', '').strip()  # Note: might have leading space
                    isin = row.get(' ISIN NUMBER', '').strip()
                    
                    # Only include EQ series (equity)
                    if symbol and name and series == 'EQ':
                        securities.append({
                            'symbol': symbol,
                            'name': name,
                            'series': series,
                            'isin': isin,
                        })
                
                logger.info(f"Successfully fetched {len(securities)} securities from NSE")
                return securities
                
    except Exception as e:
        logger.error(f"Error fetching NSE securities: {e}")
        return []


async def sync_stocks_to_db(db: AsyncSession, securities: List[Dict]) -> Dict:
    """
    Sync fetched securities to database
    Returns stats: added, updated, total
    """
    stats = {
        'total_fetched': len(securities),
        'added': 0,
        'updated': 0,
        'skipped': 0,
        'errors': 0,
    }
    
    try:
        for security in securities:
            try:
                symbol = security['symbol']
                name = security['name']
                
                # Check if stock exists
                result = await db.execute(
                    select(Stock).where(Stock.symbol == symbol)
                )
                existing_stock = result.scalar_one_or_none()
                
                if existing_stock:
                    # Update name if changed
                    if existing_stock.name != name:
                        existing_stock.name = name
                        stats['updated'] += 1
                        logger.debug(f"Updated {symbol}: {name}")
                    else:
                        stats['skipped'] += 1
                else:
                    # Add new stock
                    new_stock = Stock(
                        symbol=symbol,
                        name=name,
                        sector='Unknown',  # Will be updated when fetching details
                        current_price=0.0,
                        previous_close=0.0,
                        volume=0,
                        volume_avg_20d=0,
                    )
                    db.add(new_stock)
                    stats['added'] += 1
                    logger.debug(f"Added new stock: {symbol}")
                
                # Commit in batches of 100
                if (stats['added'] + stats['updated']) % 100 == 0:
                    await db.commit()
                    
            except Exception as e:
                logger.error(f"Error processing {security.get('symbol')}: {e}")
                stats['errors'] += 1
                continue
        
        # Final commit
        await db.commit()
        
        logger.info(f"Sync complete: Added {stats['added']}, Updated {stats['updated']}, Skipped {stats['skipped']}, Errors {stats['errors']}")
        return stats
        
    except Exception as e:
        logger.error(f"Error syncing stocks to database: {e}")
        await db.rollback()
        raise


async def sync_nse_securities(db: AsyncSession) -> Dict:
    """
    Main function to fetch and sync NSE securities
    """
    logger.info("Starting NSE securities sync...")
    
    # Fetch from NSE
    securities = await fetch_nse_securities()
    
    if not securities:
        return {
            'success': False,
            'message': 'Failed to fetch securities from NSE',
            'stats': {}
        }
    
    # Sync to database
    stats = await sync_stocks_to_db(db, securities)
    
    return {
        'success': True,
        'message': f'Successfully synced {stats["total_fetched"]} securities',
        'stats': stats
    }


async def get_stock_count(db: AsyncSession) -> int:
    """Get total count of stocks in database"""
    result = await db.execute(select(Stock))
    return len(result.scalars().all())
