"""MCP (Model Context Protocol) Server Implementation.

This module implements a simple MCP server using FastMCP, providing:
- Market data operations using yfinance
- Basic stock analysis tools

The server follows the Model Context Protocol specification as defined at:
https://modelcontextprotocol.io/
"""

import os
from datetime import datetime
import json
import logging
from pathlib import Path
from pydantic import Field
from mcp.server.fastmcp import FastMCP
from typing import Any, Dict, List, Optional
from datetime import datetime, timedelta

import yfinance as yf
import pandas as pd
import numpy as np

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create the FastMCP server
mcp = FastMCP("MCP Securities Analysis")

@mcp.tool()
def get_stock_price(symbol: str = Field(description="The stock symbol to get price for.")) -> str:
    """Get current stock price and basic information."""
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        
        result = {
            "symbol": symbol,
            "current_price": info.get("currentPrice", "N/A"),
            "previous_close": info.get("previousClose", "N/A"),
            "market_cap": info.get("marketCap", "N/A"),
            "volume": info.get("volume", "N/A"),
            "company_name": info.get("longName", "N/A")
        }
        
        return json.dumps(result, indent=2)
    except Exception as e:
        return f"Error getting stock price for {symbol}: {str(e)}"

@mcp.tool()
def get_stock_history(symbol: str = Field(description="The stock symbol to get history for."),
                     period: str = Field(description="Period for history (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max)", default="1mo")) -> str:
    """Get historical stock data."""
    try:
        stock = yf.Ticker(symbol)
        hist = stock.history(period=period)
        
        # Convert to JSON serializable format
        result = {
            "symbol": symbol,
            "period": period,
            "data": hist.to_dict('records')
        }
        
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error getting stock history for {symbol}: {str(e)}"

@mcp.tool()
def get_company_info(symbol: str = Field(description="The stock symbol to get company info for.")) -> str:
    """Get detailed company information."""
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        
        # Extract key company information
        company_info = {
            "symbol": symbol,
            "company_name": info.get("longName", "N/A"),
            "business_summary": info.get("longBusinessSummary", "N/A"),
            "industry": info.get("industry", "N/A"),
            "sector": info.get("sector", "N/A"),
            "employees": info.get("fullTimeEmployees", "N/A"),
            "website": info.get("website", "N/A"),
            "headquarters": {
                "city": info.get("city", "N/A"),
                "state": info.get("state", "N/A"),
                "country": info.get("country", "N/A")
            }
        }
        
        return json.dumps(company_info, indent=2)
    except Exception as e:
        return f"Error getting company info for {symbol}: {str(e)}"

@mcp.tool()
def calculate_simple_moving_average(symbol: str = Field(description="The stock symbol"),
                                   period: int = Field(description="Number of days for moving average", default=20)) -> str:
    """Calculate simple moving average for a stock."""
    try:
        stock = yf.Ticker(symbol)
        hist = stock.history(period="1y")
        
        # Calculate simple moving average
        hist[f'SMA_{period}'] = hist['Close'].rolling(window=period).mean()
        
        # Get recent data
        recent_data = hist.tail(10)[['Close', f'SMA_{period}']].to_dict('records')
        
        result = {
            "symbol": symbol,
            "sma_period": period,
            "recent_data": recent_data
        }
        
        return json.dumps(result, indent=2, default=str)
    except Exception as e:
        return f"Error calculating SMA for {symbol}: {str(e)}"

def main():
    """Main entry point for the MCP server."""
    logger.info("MCP Server - Stock Research (Simplified)")
    logger.info("=========================================")
    
    # Run the server using stdio transport
    mcp.run(transport='stdio')

if __name__ == "__main__":
    main()