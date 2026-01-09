"""Initialize stock database on startup"""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.stock import Stock
from app.services.nse_api_client import NSE_SYMBOLS, fetch_stock_from_nse
from app.core.logging import get_logger
import asyncio

logger = get_logger(__name__)


async def initialize_stocks(db: AsyncSession) -> None:
    """Initialize stock database with NSE symbols on first run"""
    
    try:
        # Check if stocks already exist
        result = await db.execute(select(Stock))
        existing_stocks = result.scalars().all()
        
        if len(existing_stocks) >= len(NSE_SYMBOLS):
            logger.info(f"Database already has {len(existing_stocks)} stocks, skipping initialization")
            return
        
        logger.info(f"Initializing database with {len(NSE_SYMBOLS)} NSE stocks...")
        
        # Fetch basic info for each stock
        for symbol in NSE_SYMBOLS:
            try:
                # Check if stock already exists
                result = await db.execute(select(Stock).where(Stock.symbol == symbol))
                existing = result.scalar_one_or_none()
                
                if existing:
                    logger.info(f"Stock {symbol} already exists, skipping")
                    continue
                
                # Fetch from NSE
                logger.info(f"Fetching {symbol} from NSE...")
                stock_data = await fetch_stock_from_nse(symbol)
                
                if stock_data:
                    # Create stock record
                    stock = Stock(
                        symbol=stock_data["symbol"],
                        name=stock_data["name"],
                        sector=stock_data.get("sector", "Unknown"),
                        current_price=stock_data["current_price"],
                        previous_close=stock_data["previous_close"],
                        volume=stock_data["volume"],
                        volume_avg_20d=stock_data.get("volume_avg_20d", 0),
                    )
                    db.add(stock)
                    await db.commit()
                    logger.info(f"✓ Added {symbol} to database")
                else:
                    # Add with minimal info
                    stock = Stock(
                        symbol=symbol,
                        name=f"{symbol} Ltd",
                        sector="Unknown",
                        current_price=0.0,
                        previous_close=0.0,
                        volume=0,
                        volume_avg_20d=0,
                    )
                    db.add(stock)
                    await db.commit()
                    logger.warning(f"Added {symbol} with placeholder data")
                
                # Rate limiting
                await asyncio.sleep(0.5)
                
            except Exception as e:
                logger.error(f"Error initializing stock {symbol}: {e}")
                continue
        
        logger.info("Stock database initialization complete!")
        
    except Exception as e:
        logger.error(f"Error during stock initialization: {e}")
        raise


async def get_all_stocks_from_db(db: AsyncSession, limit: int = 50, offset: int = 0):
    """Get all stocks from database"""
    result = await db.execute(
        select(Stock)
        .order_by(Stock.symbol)
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all()


async def get_stock_from_db(db: AsyncSession, symbol: str):
    """Get a stock from database by symbol"""
    result = await db.execute(
        select(Stock).where(Stock.symbol == symbol)
    )
    return result.scalar_one_or_none()


async def update_stock_in_db(db: AsyncSession, symbol: str, stock_data: dict):
    """Update stock data in database"""
    result = await db.execute(
        select(Stock).where(Stock.symbol == symbol)
    )
    stock = result.scalar_one_or_none()
    
    if stock:
        stock.name = stock_data.get("name", stock.name)
        stock.sector = stock_data.get("sector", stock.sector)
        stock.current_price = stock_data["current_price"]
        stock.previous_close = stock_data["previous_close"]
        stock.volume = stock_data["volume"]
        stock.volume_avg_20d = stock_data.get("volume_avg_20d", stock.volume_avg_20d)
        await db.commit()
        logger.info(f"Updated {symbol} in database")
    else:
        # Create new stock
        stock = Stock(
            symbol=stock_data["symbol"],
            name=stock_data["name"],
            sector=stock_data.get("sector", "Unknown"),
            current_price=stock_data["current_price"],
            previous_close=stock_data["previous_close"],
            volume=stock_data["volume"],
            volume_avg_20d=stock_data.get("volume_avg_20d", 0),
        )
        db.add(stock)
        await db.commit()
        logger.info(f"Created {symbol} in database")
