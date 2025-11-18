"""
Stock Portfolio Tracker - Flask Application
Professional Grade Portfolio Management System
"""

from flask import Flask, render_template, request, jsonify, session
from datetime import datetime
import json
from stock_api import StockAPI
from models import Portfolio

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'
app.config['JSON_SORT_KEYS'] = False

# Initialize Stock API
stock_api = StockAPI()

@app.route('/')
def index():
    """Main portfolio dashboard"""
    return render_template('index.html')

@app.route('/api/portfolio', methods=['GET'])
def get_portfolio():
    """Get all stocks in portfolio"""
    try:
        if 'portfolio' not in session:
            session['portfolio'] = []
        return jsonify({
            'success': True,
            'portfolio': session['portfolio']
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portfolio/add', methods=['POST'])
def add_stock():
    """Add stock to portfolio"""
    try:
        data = request.get_json()

        # Validate input
        required_fields = ['symbol', 'quantity', 'buyPrice', 'buyDate']
        for field in required_fields:
            if field not in data:
                return jsonify({'success': False, 'error': f'Missing field: {field}'}), 400

        # Get stock info
        stock_info = stock_api.get_stock_info(data['symbol'])
        if not stock_info:
            return jsonify({'success': False, 'error': 'Stock symbol not found'}), 404

        # Create stock entry
        stock = {
            'id': int(datetime.now().timestamp() * 1000),
            'symbol': data['symbol'].upper(),
            'name': stock_info['name'],
            'currency': stock_info['currency'],
            'sector': stock_info['sector'],
            'quantity': int(data['quantity']),
            'buyPrice': float(data['buyPrice']),
            'buyDate': data['buyDate']
        }

        # Add to portfolio
        if 'portfolio' not in session:
            session['portfolio'] = []

        portfolio = session['portfolio']
        portfolio.append(stock)
        session['portfolio'] = portfolio
        session.modified = True

        # Get current price for calculation
        price_data = stock_api.get_current_price(data['symbol'])
        current_price = price_data['price'] if price_data else stock['buyPrice']

        # Calculate returns
        investment = stock['quantity'] * stock['buyPrice']
        current_value = stock['quantity'] * current_price
        gain_loss = current_value - investment
        gain_loss_percent = (gain_loss / investment) * 100

        return jsonify({
            'success': True,
            'stock': stock,
            'calculation': {
                'symbol': stock['symbol'],
                'name': stock['name'],
                'sector': stock['sector'],
                'quantity': stock['quantity'],
                'buyPrice': stock['buyPrice'],
                'currentPrice': current_price,
                'investment': investment,
                'currentValue': current_value,
                'gainLoss': gain_loss,
                'gainLossPercent': gain_loss_percent,
                'currency': stock['currency'],
                'buyDate': stock['buyDate']
            }
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portfolio/remove/<int:stock_id>', methods=['DELETE'])
def remove_stock(stock_id):
    """Remove stock from portfolio"""
    try:
        if 'portfolio' not in session:
            session['portfolio'] = []

        portfolio = session['portfolio']
        portfolio = [stock for stock in portfolio if stock['id'] != stock_id]
        session['portfolio'] = portfolio
        session.modified = True

        return jsonify({'success': True})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stock/search', methods=['GET'])
def search_stocks():
    """Search stocks by symbol or name"""
    try:
        query = request.args.get('q', '').strip()
        if len(query) < 2:
            return jsonify({'success': True, 'results': []})

        results = stock_api.search_stocks(query)
        return jsonify({'success': True, 'results': results})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/stock/price/<symbol>', methods=['GET'])
def get_stock_price(symbol):
    """Get current price for a stock"""
    try:
        price_data = stock_api.get_current_price(symbol)
        if not price_data:
            return jsonify({'success': False, 'error': 'Price not available'}), 404

        return jsonify({'success': True, 'data': price_data})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/portfolio/refresh', methods=['POST'])
def refresh_prices():
    """Refresh all stock prices in portfolio"""
    try:
        if 'portfolio' not in session:
            session['portfolio'] = []

        portfolio = session['portfolio']
        updated_portfolio = []

        for stock in portfolio:
            price_data = stock_api.get_current_price(stock['symbol'])
            stock['currentPrice'] = price_data['price'] if price_data else stock['buyPrice']
            stock['priceData'] = price_data
            updated_portfolio.append(stock)

        session['portfolio'] = updated_portfolio
        session.modified = True

        return jsonify({
            'success': True,
            'portfolio': updated_portfolio,
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/market/status', methods=['GET'])
def market_status():
    """Get current market status"""
    try:
        now = datetime.now()
        hour = now.hour
        day = now.weekday()  # 0 = Monday, 6 = Sunday

        # Market hours: 9 AM - 4 PM IST, Monday-Friday
        is_weekday = 0 <= day <= 4
        is_market_hours = 9 <= hour < 16

        is_open = is_weekday and is_market_hours

        return jsonify({
            'success': True,
            'isOpen': is_open,
            'status': 'Market Open' if is_open else 'Market Closed',
            'timestamp': now.isoformat()
        })

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Stock Portfolio Tracker - Starting Server")
    print("=" * 60)
    print("📊 Dashboard: http://127.0.0.1:5000")
    print("📡 API Ready: Real-time stock tracking")
    print("=" * 60)
    app.run(debug=True, host='0.0.0.0', port=5000)
