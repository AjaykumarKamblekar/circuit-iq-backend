"""Browser-based news fetcher using browser-use for real-time web scraping"""

import asyncio
from typing import List, Dict, Optional
from datetime import datetime
from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

# Check if browser-use is available
try:
    from langchain_openai import ChatOpenAI
    from browser_use import Agent, Browser, BrowserConfig
    from playwright.async_api import async_playwright
    import os
    
    # Disable PostHog analytics to reduce noise
    os.environ["ANONYMIZED_TELEMETRY"] = "false"
    os.environ["POSTHOG_DISABLED"] = "true"
    
    BROWSER_USE_AVAILABLE = True
    logger.info("✅ browser-use available for web browsing")
except ImportError as e:
    BROWSER_USE_AVAILABLE = False
    logger.warning(f"⚠️  browser-use not available: {e}")


async def fetch_news_with_browser(symbol: str, company_name: str, limit: int = 10) -> List[Dict]:
    """
    Fetch real-time news using browser-use to browse Google News and financial sites
    
    Args:
        symbol: Stock symbol (e.g., "RELIANCE")
        company_name: Full company name (e.g., "Reliance Industries Limited")
        limit: Maximum number of articles to fetch
    
    Returns:
        List of news articles with title, summary, url, source, published_date, sentiment
    """
    
    if not BROWSER_USE_AVAILABLE:
        logger.warning("browser-use not available - returning empty news list")
        return []
    
    if not settings.OPENAI_API_KEY:
        logger.warning("OpenAI API key not configured - cannot use browser-use")
        return []
    
    try:
        logger.info(f"")
        logger.info(f"{'='*80}")
        logger.info(f"🌐 BROWSER-USE: Fetching news for {symbol} ({company_name})")
        logger.info(f"   Headless Mode: {settings.BROWSER_HEADLESS}")
        logger.info(f"{'='*80}")
        
        # Initialize ChatOpenAI for browser-use
        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.2,
        )
        
        # Configure browser with headless setting
        browser = Browser(
            config=BrowserConfig(
                headless=settings.BROWSER_HEADLESS,
                disable_security=True,  # Allow access to all sites
            )
        )
        
        # Create browser agent with simpler, more efficient prompt
        agent = Agent(
            task=f"""Go to Google News. Search "{company_name} stock news". Extract top 5 article titles, sources, and dates. Return as a simple list.""",
            llm=llm,
            browser=browser,
            max_actions_per_step=3,  # Limit actions to reduce API calls
        )
        
        logger.info(f"🤖 Starting browser agent to fetch news...")
        logger.info(f"   Browser will {'NOT be visible' if settings.BROWSER_HEADLESS else 'open and be visible'}")
        
        # Run the agent
        result = await agent.run()
        
        logger.info(f"✅ Browser agent completed")
        logger.info(f"📰 Raw result: {result[:500]}..." if len(str(result)) > 500 else f"📰 Result: {result}")
        
        # Parse the result into structured news articles
        articles = parse_browser_result(result, symbol)
        
        logger.info(f"✅ Parsed {len(articles)} news articles")
        logger.info(f"{'='*80}")
        logger.info(f"")
        
        return articles[:limit]
        
    except Exception as e:
        error_msg = str(e).lower()
        
        # Check if it's a rate limit error
        if "rate limit" in error_msg or "429" in error_msg:
            logger.warning(f"⚠️  OpenAI rate limit reached for {symbol}")
            logger.warning(f"   Tip: Wait a moment and try again, or upgrade your OpenAI plan")
        else:
            logger.error(f"❌ Error fetching news with browser-use for {symbol}: {e}")
            logger.error(f"   Error type: {type(e).__name__}")
        
        # Don't return fake news - return empty list on error (no fake data policy)
        logger.error(f"❌ Failed to fetch news for {symbol} - returning empty list")
        return []


def parse_browser_result(result: str, symbol: str) -> List[Dict]:
    """
    Parse the browser agent result into structured news articles
    
    This is a simple parser - in production, you might want to make the agent
    return JSON directly or use more sophisticated parsing.
    """
    articles = []
    
    try:
        # Simple heuristic parsing
        # Look for article-like structures in the result
        lines = str(result).split('\n')
        
        current_article = {}
        
        for line in lines:
            line = line.strip()
            if not line:
                if current_article and 'title' in current_article:
                    # Complete article found
                    articles.append({
                        'title': current_article.get('title', 'News Article'),
                        'summary': current_article.get('summary', 'Summary not available'),
                        'url': current_article.get('url', '#'),
                        'source': current_article.get('source', 'Unknown Source'),
                        'published_date': current_article.get('published_date', datetime.now().isoformat()),
                        'sentiment': current_article.get('sentiment', 'neutral'),
                    })
                    current_article = {}
                continue
            
            # Simple keyword detection
            lower_line = line.lower()
            if 'title:' in lower_line or 'headline:' in lower_line:
                current_article['title'] = line.split(':', 1)[1].strip()
            elif 'summary:' in lower_line or 'description:' in lower_line:
                current_article['summary'] = line.split(':', 1)[1].strip()
            elif 'url:' in lower_line or 'link:' in lower_line:
                current_article['url'] = line.split(':', 1)[1].strip()
            elif 'source:' in lower_line or 'publisher:' in lower_line:
                current_article['source'] = line.split(':', 1)[1].strip()
            elif 'date:' in lower_line or 'published:' in lower_line:
                current_article['published_date'] = line.split(':', 1)[1].strip()
            elif 'sentiment:' in lower_line:
                sentiment = line.split(':', 1)[1].strip().lower()
                if 'positive' in sentiment or 'bullish' in sentiment:
                    current_article['sentiment'] = 'positive'
                elif 'negative' in sentiment or 'bearish' in sentiment:
                    current_article['sentiment'] = 'negative'
                else:
                    current_article['sentiment'] = 'neutral'
        
        # Don't forget the last article
        if current_article and 'title' in current_article:
            articles.append({
                'title': current_article.get('title', 'News Article'),
                'summary': current_article.get('summary', 'Summary not available'),
                'url': current_article.get('url', '#'),
                'source': current_article.get('source', 'Unknown Source'),
                'published_date': current_article.get('published_date', datetime.now().isoformat()),
                'sentiment': current_article.get('sentiment', 'neutral'),
            })
        
        # If parsing failed, create a summary article from the raw result
        if not articles and result:
            articles.append({
                'title': f'News Summary for {symbol}',
                'summary': str(result)[:500],  # First 500 chars
                'url': '#',
                'source': 'Browser Agent',
                'published_date': datetime.now().isoformat(),
                'sentiment': 'neutral',
            })
        
        logger.info(f"📊 Parsed {len(articles)} articles from browser result")
        
    except Exception as e:
        logger.error(f"Error parsing browser result: {e}")
        # Return at least one article with the raw result
        articles.append({
            'title': f'Market News for {symbol}',
            'summary': str(result)[:300] if result else 'No news available',
            'url': '#',
            'source': 'Browser Agent',
            'published_date': datetime.now().isoformat(),
            'sentiment': 'neutral',
        })
    
    return articles


async def fetch_stock_analysis_with_browser(
    symbol: str, 
    company_name: str,
    current_price: float,
    change_percent: float
) -> Dict:
    """
    Use browser to fetch comprehensive stock analysis from financial websites
    
    Args:
        symbol: Stock symbol
        company_name: Full company name
        current_price: Current stock price
        change_percent: Price change percentage
    
    Returns:
        Dict with analyst ratings, target prices, recommendations, etc.
    """
    
    if not BROWSER_USE_AVAILABLE:
        logger.warning("browser-use not available - returning empty analysis")
        return {}
    
    if not settings.OPENAI_API_KEY:
        logger.warning("OpenAI API key not configured - cannot use browser-use")
        return {}
    
    try:
        logger.info(f"🌐 BROWSER-USE: Fetching stock analysis for {symbol}")
        logger.info(f"   Headless Mode: {settings.BROWSER_HEADLESS}")
        
        # Initialize ChatOpenAI for browser-use with higher rate limits
        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            api_key=settings.OPENAI_API_KEY,
            temperature=0.2,
            max_retries=2,
            request_timeout=60,
        )
        
        # Configure browser with headless setting
        browser = Browser(
            config=BrowserConfig(
                headless=settings.BROWSER_HEADLESS,
                disable_security=True,
            )
        )
        
        # Create browser agent
        agent = Agent(
            task=f"""
            Find comprehensive stock analysis for {company_name} (NSE: {symbol}).
            Current Price: ₹{current_price}, Change: {change_percent:+.2f}%
            
            Please browse financial websites (MoneyControl, Economic Times, Screener.in, etc.) and find:
            1. Analyst ratings and recommendations (Buy/Hold/Sell)
            2. Target price estimates
            3. Key financial metrics (P/E ratio, Market Cap, etc.)
            4. Recent corporate actions or announcements
            5. Institutional holdings or recent trades
            6. Industry comparison or peer performance
            
            Summarize the findings in a clear, structured format.
            Focus on recent data (last 30 days if possible).
            """,
            llm=llm,
            browser=browser,
        )
        
        logger.info(f"🤖 Starting browser agent for stock analysis...")
        
        # Run the agent
        result = await agent.run()
        
        logger.info(f"✅ Browser agent completed stock analysis")
        
        return {
            'analysis_summary': str(result),
            'fetched_at': datetime.now().isoformat(),
            'source': 'Browser Agent',
        }
        
    except Exception as e:
        logger.error(f"❌ Error fetching stock analysis with browser-use: {e}")
        return {}
