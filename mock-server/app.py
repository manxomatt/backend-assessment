"""
Flask Mock Server for Customer Data API
Serves customer data from a JSON file with pagination support.
"""

import json
import os
from flask import Flask, jsonify, request

app = Flask(__name__)

# Load customer data from JSON file
DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')


def load_customers():
    with open(DATA_FILE, 'r') as f:
        return json.load(f)


@app.route('/api/health', methods=['GET'])
def health_check():
   
    return jsonify({
        "status": "healthy",
        "service": "mock-server"
    })


@app.route('/api/customers', methods=['GET'])
def get_customers():
    """
    Get paginated list of customers.
    
    Query Parameters:
        page (int): Page number (default: 1)
        limit (int): Number of records per page (default: 10)
    
    Returns:
        JSON response with paginated customer data
    """
    customers = load_customers()
    
    # Get pagination parameters
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', 10, type=int)
    
    # Validate pagination parameters
    if page < 1:
        page = 1
    if limit < 1:
        limit = 10
    if limit > 100:
        limit = 100
    
    # Calculate pagination
    total = len(customers)
    start_index = (page - 1) * limit
    end_index = start_index + limit
    
    # Get paginated data
    paginated_customers = customers[start_index:end_index]
    
    return jsonify({
        "data": paginated_customers,
        "total": total,
        "page": page,
        "limit": limit
    })


@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer(customer_id):
    """
    Get a single customer by ID.
    
    Args:
        customer_id: The customer ID to retrieve
    
    Returns:
        JSON response with customer data or 404 error
    """
    customers = load_customers()
    
    # Find customer by ID
    for customer in customers:
        if customer['customer_id'] == customer_id:
            return jsonify(customer)
    
    # Customer not found
    return jsonify({
        "detail": "Customer not found"
    }), 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
