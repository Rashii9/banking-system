
from flask import Flask, request, jsonify
from banking_system import BankingSystem
from functools import wraps

app = Flask(__name__)
bank = BankingSystem()


def require_auth(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Bearer '):
            return jsonify({'error': 'Unauthorized'}), 401
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def home():
    """API home endpoint"""
    return jsonify({
        'message': 'Banking System API',
        'version': '1.0',
        'endpoints': {
            'customers': '/api/customers',
            'accounts': '/api/accounts',
            'transactions': '/api/transactions',
            'loans': '/api/loans'
        }
    })


@app.route('/api/customers', methods=['POST'])
def create_customer():
    """Create a new customer"""
    data = request.get_json()
    
    required_fields = ['name', 'email', 'phone', 'password']
    if not all(field in data for field in required_fields):
        return jsonify({'error': 'Missing required fields'}), 400
    
    customer_id = bank.create_customer(
        data['name'],
        data['email'],
        data['phone'],
        data['password'],
        data.get('address', '')
    )
    
    if customer_id is None:
        return jsonify({'error': 'Email already exists'}), 409
    
    return jsonify({
        'message': 'Customer created successfully',
        'customer_id': customer_id
    }), 201

@app.route('/api/customers/<int:customer_id>/accounts', methods=['GET'])
@require_auth
def get_customer_accounts(customer_id):
    """Get all accounts for a customer"""
    accounts = bank.get_customer_accounts(customer_id)
    
    accounts_list = []
    for acc in accounts:
        accounts_list.append({
            'account_id': acc[0],
            'account_type': acc[1],
            'balance': acc[2],
            'status': acc[3],
            'created_at': acc[4]
        })
    
    return jsonify({
        'customer_id': customer_id,
        'accounts': accounts_list
    })


@app.route('/api/accounts', methods=['POST'])
@require_auth
def create_account():
    """Create a new account"""
    data = request.get_json()
    
    if 'customer_id' not in data or 'account_type' not in data:
        return jsonify({'error': 'Missing required fields'}), 400
    
    account_id = bank.create_account(
        data['customer_id'],
        data['account_type'],
        data.get('initial_deposit', 0.0)
    )
    
    if account_id is None:
        return jsonify({'error': 'Invalid account type'}), 400
    
    return jsonify({
        'message': 'Account created successfully',
        'account_id': account_id
    }), 201

@app.route('/api/accounts/<int:account_id>/balance', methods=['GET'])
@require_auth
def get_balance(account_id):
    """Get account balance"""
    balance = bank.get_balance(account_id)
    
    if balance is None:
        return jsonify({'error': 'Account not found'}), 404
    
    return jsonify({
        'account_id': account_id,
        'balance': balance
    })

@app.route('/api/accounts/<int:account_id>/transactions', methods=['GET'])
@require_auth
def get_transactions(account_id):
    """Get transaction history"""
    limit = request.args.get('limit', 10, type=int)
    transactions = bank.get_transaction_history(account_id, limit)
    
    transactions_list = []
    for txn in transactions:
        transactions_list.append({
            'transaction_id': txn[0],
            'type': txn[1],
            'amount': txn[2],
            'balance_after': txn[3],
            'description': txn[4],
            'date': txn[5]
        })
    
    return jsonify({
        'account_id': account_id,
        'transactions': transactions_list
    })
@app.route('/api/transactions/deposit', methods=['POST'])
@require_auth
def deposit():
    """Deposit money into account"""
    data = request.get_json()
    
    if 'account_id' not in data or 'amount' not in data:
        return jsonify({'error': 'Missing required fields'}), 400
    
    result = bank.deposit(
        data['account_id'],
        data['amount'],
        data.get('description', '')
    )
    
    if not result:
        return jsonify({'error': 'Deposit failed'}), 400
    
    balance = bank.get_balance(data['account_id'])
    
    return jsonify({
        'message': 'Deposit successful',
        'account_id': data['account_id'],
        'amount': data['amount'],
        'new_balance': balance
    })

@app.route('/api/transactions/withdraw', methods=['POST'])
@require_auth
def withdraw():
    """Withdraw money from account"""
    data = request.get_json()
    
    if 'account_id' not in data or 'amount' not in data:
        return jsonify({'error': 'Missing required fields'}), 400
    
    result = bank.withdraw(
        data['account_id'],
        data['amount'],
        data.get('description', '')
    )
    
    if not result:
        return jsonify({'error': 'Withdrawal failed - insufficient funds or invalid amount'}), 400
    
    balance = bank.get_balance(data['account_id'])
    
    return jsonify({
        'message': 'Withdrawal successful',
        'account_id': data['account_id'],
        'amount': data['amount'],
        'new_balance': balance
    })

@app.route('/api/transactions/transfer', methods=['POST'])
@require_auth
def transfer():
    """Transfer money between accounts"""
    data = request.get_json()
    
    required = ['from_account', 'to_account', 'amount']
    if not all(field in data for field in required):
        return jsonify({'error': 'Missing required fields'}), 400
    
    result = bank.transfer(
        data['from_account'],
        data['to_account'],
        data['amount']
    )
    
    if not result:
        return jsonify({'error': 'Transfer failed'}), 400
    
    from_balance = bank.get_balance(data['from_account'])
    to_balance = bank.get_balance(data['to_account'])
    
    return jsonify({
        'message': 'Transfer successful',
        'from_account': data['from_account'],
        'to_account': data['to_account'],
        'amount': data['amount'],
        'from_balance': from_balance,
        'to_balance': to_balance
    })


@app.route('/api/loans', methods=['POST'])
@require_auth
def apply_loan():
    """Apply for a loan"""
    data = request.get_json()
    
    required = ['customer_id', 'loan_amount', 'interest_rate', 'loan_term_months']
    if not all(field in data for field in required):
        return jsonify({'error': 'Missing required fields'}), 400
    
    loan_id = bank.apply_for_loan(
        data['customer_id'],
        data['loan_amount'],
        data['interest_rate'],
        data['loan_term_months']
    )
    
    if loan_id is None:
        return jsonify({'error': 'Loan application failed'}), 400
    
    return jsonify({
        'message': 'Loan application successful',
        'loan_id': loan_id
    }), 201


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)