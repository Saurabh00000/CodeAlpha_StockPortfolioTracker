"""
Data Models for Stock Portfolio Tracker
"""

from datetime import datetime
from typing import List, Dict, Optional

class Stock:
    """Stock model"""

    def __init__(self, symbol: str, name: str, currency: str, sector: str,
                 quantity: int, buy_price: float, buy_date: str, stock_id: int = None):
        self.id = stock_id or int(datetime.now().timestamp() * 1000)
        self.symbol = symbol.upper()
        self.name = name
        self.currency = currency
        self.sector = sector
        self.quantity = quantity
        self.buy_price = buy_price
        self.buy_date = buy_date
        self.current_price = buy_price

    def calculate_investment(self) -> float:
        """Calculate total investment"""
        return self.quantity * self.buy_price

    def calculate_current_value(self) -> float:
        """Calculate current value"""
        return self.quantity * self.current_price

    def calculate_gain_loss(self) -> float:
        """Calculate gain/loss"""
        return self.calculate_current_value() - self.calculate_investment()

    def calculate_gain_loss_percent(self) -> float:
        """Calculate gain/loss percentage"""
        investment = self.calculate_investment()
        if investment == 0:
            return 0.0
        return (self.calculate_gain_loss() / investment) * 100

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'id': self.id,
            'symbol': self.symbol,
            'name': self.name,
            'currency': self.currency,
            'sector': self.sector,
            'quantity': self.quantity,
            'buyPrice': self.buy_price,
            'buyDate': self.buy_date,
            'currentPrice': self.current_price
        }

class Portfolio:
    """Portfolio model"""

    def __init__(self):
        self.stocks: List[Stock] = []

    def add_stock(self, stock: Stock):
        """Add stock to portfolio"""
        self.stocks.append(stock)

    def remove_stock(self, stock_id: int):
        """Remove stock from portfolio"""
        self.stocks = [s for s in self.stocks if s.id != stock_id]

    def get_stock(self, stock_id: int) -> Optional[Stock]:
        """Get stock by ID"""
        for stock in self.stocks:
            if stock.id == stock_id:
                return stock
        return None

    def calculate_total_investment(self) -> float:
        """Calculate total investment"""
        return sum(stock.calculate_investment() for stock in self.stocks)

    def calculate_current_value(self) -> float:
        """Calculate total current value"""
        return sum(stock.calculate_current_value() for stock in self.stocks)

    def calculate_total_gain_loss(self) -> float:
        """Calculate total gain/loss"""
        return self.calculate_current_value() - self.calculate_total_investment()

    def calculate_total_gain_loss_percent(self) -> float:
        """Calculate total gain/loss percentage"""
        investment = self.calculate_total_investment()
        if investment == 0:
            return 0.0
        return (self.calculate_total_gain_loss() / investment) * 100

    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            'stocks': [stock.to_dict() for stock in self.stocks],
            'summary': {
                'totalInvestment': self.calculate_total_investment(),
                'currentValue': self.calculate_current_value(),
                'totalGainLoss': self.calculate_total_gain_loss(),
                'totalGainLossPercent': self.calculate_total_gain_loss_percent()
            }
        }
