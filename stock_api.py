"""
Stock API Handler - Real-time Stock Data Management
Supports Alpha Vantage API with fallback data
"""

import requests
from datetime import datetime, timedelta
import random

class StockAPI:
    """Handle stock data fetching and caching"""

    def __init__(self):
        self.api_key = 'demo'  # Replace with your Alpha Vantage API key
        self.base_url = 'https://www.alphavantage.co/query'
        self.price_cache = {}
        self.last_fetch_time = {}
        self.cache_duration = timedelta(minutes=1)

        # Stock database with real companies
        self.stock_database = {
            # Top US Stocks
            'AAPL': {'name': 'Apple Inc.', 'exchange': 'NASDAQ', 'region': 'US', 'currency': '$', 'sector': 'Technology'},
            'GOOGL': {'name': 'Alphabet Inc. Class A', 'exchange': 'NASDAQ', 'region': 'US', 'currency': '$', 'sector': 'Technology'},
            'MSFT': {'name': 'Microsoft Corporation', 'exchange': 'NASDAQ', 'region': 'US', 'currency': '$', 'sector': 'Technology'},
            'AMZN': {'name': 'Amazon.com Inc.', 'exchange': 'NASDAQ', 'region': 'US', 'currency': '$', 'sector': 'Consumer'},
            'TSLA': {'name': 'Tesla Inc.', 'exchange': 'NASDAQ', 'region': 'US', 'currency': '$', 'sector': 'Automotive'},
            'NVDA': {'name': 'NVIDIA Corporation', 'exchange': 'NASDAQ', 'region': 'US', 'currency': '$', 'sector': 'Technology'},
            'META': {'name': 'Meta Platforms Inc.', 'exchange': 'NASDAQ', 'region': 'US', 'currency': '$', 'sector': 'Technology'},
            'NFLX': {'name': 'Netflix Inc.', 'exchange': 'NASDAQ', 'region': 'US', 'currency': '$', 'sector': 'Entertainment'},
            'JPM': {'name': 'JPMorgan Chase & Co.', 'exchange': 'NYSE', 'region': 'US', 'currency': '$', 'sector': 'Finance'},
            'V': {'name': 'Visa Inc.', 'exchange': 'NYSE', 'region': 'US', 'currency': '$', 'sector': 'Finance'},
            'WMT': {'name': 'Walmart Inc.', 'exchange': 'NYSE', 'region': 'US', 'currency': '$', 'sector': 'Retail'},
            'DIS': {'name': 'The Walt Disney Company', 'exchange': 'NYSE', 'region': 'US', 'currency': '$', 'sector': 'Entertainment'},

            # Top Indian Stocks - Nifty 50
            'RELIANCE.NS': {'name': 'Reliance Industries Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Energy'},
            'TCS.NS': {'name': 'Tata Consultancy Services Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'IT'},
            'HDFCBANK.NS': {'name': 'HDFC Bank Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Banking'},
            'INFY.NS': {'name': 'Infosys Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'IT'},
            'ICICIBANK.NS': {'name': 'ICICI Bank Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Banking'},
            'HINDUNILVR.NS': {'name': 'Hindustan Unilever Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'FMCG'},
            'ITC.NS': {'name': 'ITC Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'FMCG'},
            'SBIN.NS': {'name': 'State Bank of India', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Banking'},
            'BHARTIARTL.NS': {'name': 'Bharti Airtel Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Telecom'},
            'KOTAKBANK.NS': {'name': 'Kotak Mahindra Bank Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Banking'},
            'LT.NS': {'name': 'Larsen & Toubro Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Engineering'},
            'AXISBANK.NS': {'name': 'Axis Bank Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Banking'},
            'ASIANPAINT.NS': {'name': 'Asian Paints Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Consumer'},
            'MARUTI.NS': {'name': 'Maruti Suzuki India Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Automotive'},
            'SUNPHARMA.NS': {'name': 'Sun Pharmaceutical Industries', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Pharma'},
            'TITAN.NS': {'name': 'Titan Company Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Consumer'},
            'WIPRO.NS': {'name': 'Wipro Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'IT'},
            'TATAMOTORS.NS': {'name': 'Tata Motors Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Automotive'},
            'TATASTEEL.NS': {'name': 'Tata Steel Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'Steel'},
            'TECHM.NS': {'name': 'Tech Mahindra Ltd.', 'exchange': 'NSE', 'region': 'IN', 'currency': '₹', 'sector': 'IT'},
        }

        # Base prices for fallback
        self.base_prices = {
            'AAPL': 178.45, 'GOOGL': 142.80, 'MSFT': 415.26, 'AMZN': 178.35,
            'TSLA': 248.50, 'NVDA': 875.28, 'META': 485.50, 'NFLX': 625.40,
            'JPM': 186.75, 'V': 275.80, 'WMT': 168.92, 'DIS': 108.35,
            'RELIANCE.NS': 2867.50, 'TCS.NS': 3845.60, 'INFY.NS': 1542.80,
            'HDFCBANK.NS': 1685.30, 'ICICIBANK.NS': 1145.75, 'HINDUNILVR.NS': 2645.80,
            'ITC.NS': 445.85, 'SBIN.NS': 785.90, 'BHARTIARTL.NS': 1598.40,
            'KOTAKBANK.NS': 1865.75, 'LT.NS': 3542.60, 'AXISBANK.NS': 1244.40,
            'ASIANPAINT.NS': 2902.20, 'MARUTI.NS': 12485.50, 'SUNPHARMA.NS': 1685.75,
            'TITAN.NS': 3542.85, 'WIPRO.NS': 465.20, 'TATAMOTORS.NS': 965.80,
            'TATASTEEL.NS': 142.50, 'TECHM.NS': 1685.40
        }

    def get_stock_info(self, symbol):
        """Get stock information"""
        symbol = symbol.upper()
        return self.stock_database.get(symbol)

    def search_stocks(self, query):
        """Search stocks by symbol or name"""
        query = query.lower()
        results = []

        for symbol, info in self.stock_database.items():
            if (query in symbol.lower() or 
                query in info['name'].lower() or 
                query in info['sector'].lower()):
                results.append({
                    'symbol': symbol,
                    'name': info['name'],
                    'exchange': info['exchange'],
                    'sector': info['sector'],
                    'currency': info['currency']
                })

        return results[:10]  # Limit to 10 results

    def get_current_price(self, symbol):
        """Get current stock price with caching"""
        symbol = symbol.upper()

        # Check if stock exists
        if symbol not in self.stock_database:
            return None

        # Check cache
        now = datetime.now()
        if symbol in self.price_cache:
            if now - self.last_fetch_time.get(symbol, datetime.min) < self.cache_duration:
                return self.price_cache[symbol]

        # Try to fetch from API
        try:
            price_data = self._fetch_from_api(symbol)
            if price_data:
                self.price_cache[symbol] = price_data
                self.last_fetch_time[symbol] = now
                return price_data
        except Exception as e:
            print(f"API Error for {symbol}: {e}")

        # Fallback to simulated data
        price_data = self._generate_fallback_price(symbol)
        self.price_cache[symbol] = price_data
        self.last_fetch_time[symbol] = now
        return price_data

    def _fetch_from_api(self, symbol):
        """Fetch price from Alpha Vantage API"""
        try:
            # Remove NSE suffix for API call
            api_symbol = symbol.replace('.NS', '')

            params = {
                'function': 'GLOBAL_QUOTE',
                'symbol': api_symbol,
                'apikey': self.api_key
            }

            response = requests.get(self.base_url, params=params, timeout=5)
            data = response.json()

            if 'Global Quote' in data and '05. price' in data['Global Quote']:
                quote = data['Global Quote']
                return {
                    'price': float(quote['05. price']),
                    'change': float(quote['09. change']),
                    'changePercent': float(quote['10. change percent'].replace('%', '')),
                    'volume': int(quote['06. volume']),
                    'lastUpdated': quote['07. latest trading day']
                }
        except Exception as e:
            print(f"API fetch error: {e}")

        return None

    def _generate_fallback_price(self, symbol):
        """Generate realistic fallback price data"""
        stock = self.stock_database[symbol]
        base_price = self.base_prices.get(symbol, 100.0)

        # Simulate price volatility
        volatility = 0.015 if stock['region'] == 'IN' else 0.02
        change = (random.random() - 0.5) * base_price * volatility
        current_price = base_price + change

        return {
            'price': round(current_price, 2),
            'change': round(change, 2),
            'changePercent': round((change / base_price) * 100, 2),
            'volume': random.randint(1000000, 10000000),
            'lastUpdated': datetime.now().strftime('%Y-%m-%d')
        }

    def clear_cache(self):
        """Clear price cache"""
        self.price_cache = {}
        self.last_fetch_time = {}
