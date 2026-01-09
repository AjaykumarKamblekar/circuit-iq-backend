# CircuitIQ Backend

FastAPI-based backend for Indian stock market intelligence system with real-time NSE data and AI analysis.

## Features

- ✅ Real-time stock data from NSE India API
- ✅ Technical indicators (RSI, VWAP, SMA, volatility)
- ✅ Circuit limit proximity analysis
- ✅ OpenAI GPT-powered insights (optional)
- ✅ SQLite database for stock listings
- ✅ Pagination & search support

## Quick Start

### Prerequisites

- Python 3.11+
- pip

### Installation & Run

```bash
# Automated setup (recommended)
./run.sh

# Manual setup
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m app.main
```

Server runs at: http://localhost:8000

## Configuration

Create `.env` file:

```bash
# Required
DATABASE_URL=sqlite+aiosqlite:///./circuitiq.db

# Optional - for AI analysis
OPENAI_API_KEY=your-key-here
OPENAI_MODEL=gpt-4o-mini

# Optional - for browser news fetching
ENABLE_BROWSER_USE=false
BROWSER_HEADLESS=true

# Cache settings
MARKET_DATA_CACHE_TTL=300
```

## API Endpoints

- `GET /api/v1/stocks` - List all stocks (paginated)
- `GET /api/v1/stocks/{symbol}` - Get stock details
- `POST /api/v1/analyze/{symbol}` - AI-powered analysis
- `POST /api/v1/sync-stocks` - Sync NSE stock list

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENAI_API_KEY` | None | OpenAI API key for GPT analysis |
| `ENABLE_BROWSER_USE` | false | Enable browser-based news fetching |
| `DATABASE_URL` | sqlite+aiosqlite:///./circuitiq.db | Database connection string |
| `MARKET_DATA_CACHE_TTL` | 300 | Cache duration in seconds |

## Development

```bash
# Run with auto-reload
uvicorn app.main:app --reload --port 8000

# Run tests
pytest

# Check logs
tail -f logs/app.log
```

## Architecture

```
app/
├── api/routes/      # API endpoints
├── services/        # Business logic
├── models/          # Database models
├── schemas/         # Pydantic schemas
└── core/            # Config & logging
```

## Error Handling

The backend follows a "no fake data" policy:
- ❌ Never returns placeholder/mock data on errors
- ✅ Always returns proper error responses
- ✅ Provides structured error messages with suggestions

## Notes

- NSE data updates every 5 minutes (configurable via `MARKET_DATA_CACHE_TTL`)
- OpenAI analysis requires valid API key with credits
- Browser-use is disabled by default to avoid rate limits
- Database auto-initializes on first run

## License

Private project
