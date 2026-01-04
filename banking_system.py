
import sqlite3
from datetime import datetime
from typing import Optional, List, Tuple
import hashlib

class BankingSystem:
    """Core Banking Application System"""
    
    def __init__(self, db_name: str = "banking_system.db"):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                phone TEXT NOT NULL,
                address TEXT,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS accounts (
                account_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                account_type TEXT NOT NULL,
                balance REAL DEFAULT 0.0,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
        ''')
        
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                account_id INTEGER NOT NULL,
                transaction_type TEXT NOT NULL,
                amount REAL NOT NULL,
                balance_after REAL NOT NULL,
                description TEXT,
                transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (account_id) REFERENCES accounts(account_id)
            )
        ''')
        
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS loans (
                loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                loan_amount REAL NOT NULL,
                interest_rate REAL NOT NULL,
                loan_term_months INTEGER NOT NULL,
                monthly_payment REAL NOT NULL,
                outstanding_balance REAL NOT NULL,
                status TEXT DEFAULT 'active',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password: str) -> str:
        """Hash password for secure storage"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_customer(self, name: str, email: str, phone: str, 
                       password: str, address: str = "") -> Optional[int]:
        """Create a new customer"""
        try:
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            password_hash = self.hash_password(password)
            
            cursor.execute('''
                INSERT INTO customers (name, email, phone, address, password_hash)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, email, phone, address, password_hash))
            
            customer_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            return customer_id
        except sqlite3.IntegrityError:
            return None
    
    def create_account(self, customer_id: int, account_type: str, 
                      initial_deposit: float = 0.0) -> Optional[int]:
        """Create a new account for a customer"""
        if account_type not in ['savings', 'current', 'fixed_deposit']:
            return None
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO accounts (customer_id, account_type, balance)
            VALUES (?, ?, ?)
        ''', (customer_id, account_type, initial_deposit))
        
        account_id = cursor.lastrowid
        
        if initial_deposit > 0:
            cursor.execute('''
                INSERT INTO transactions (account_id, transaction_type, amount, 
                                        balance_after, description)
                VALUES (?, ?, ?, ?, ?)
            ''', (account_id, 'deposit', initial_deposit, initial_deposit, 
                  'Initial deposit'))
        
        conn.commit()
        conn.close()
        
        return account_id
    
    def deposit(self, account_id: int, amount: float, 
                description: str = "") -> bool:
        """Deposit money into an account"""
        if amount <= 0:
            return False
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('SELECT balance FROM accounts WHERE account_id = ?', 
                      (account_id,))
        result = cursor.fetchone()
        
        if not result:
            conn.close()
            return False
        
        new_balance = result[0] + amount
        
        cursor.execute('UPDATE accounts SET balance = ? WHERE account_id = ?',
                      (new_balance, account_id))
        
        cursor.execute('''
            INSERT INTO transactions (account_id, transaction_type, amount,
                                    balance_after, description)
            VALUES (?, ?, ?, ?, ?)
        ''', (account_id, 'deposit', amount, new_balance, description))
        
        conn.commit()
        conn.close()
        
        return True
    
    def withdraw(self, account_id: int, amount: float, 
                 description: str = "") -> bool:
        """Withdraw money from an account"""
        if amount <= 0:
            return False
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('SELECT balance FROM accounts WHERE account_id = ?',
                      (account_id,))
        result = cursor.fetchone()
        
        if not result or result[0] < amount:
            conn.close()
            return False
        
        new_balance = result[0] - amount
        
        cursor.execute('UPDATE accounts SET balance = ? WHERE account_id = ?',
                      (new_balance, account_id))
        
        cursor.execute('''
            INSERT INTO transactions (account_id, transaction_type, amount,
                                    balance_after, description)
            VALUES (?, ?, ?, ?, ?)
        ''', (account_id, 'withdrawal', amount, new_balance, description))
        
        conn.commit()
        conn.close()
        
        return True
    
    def transfer(self, from_account: int, to_account: int, 
                 amount: float) -> bool:
        """Transfer money between accounts"""
        if amount <= 0:
            return False
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
    
        cursor.execute('SELECT balance FROM accounts WHERE account_id = ?',
                      (from_account,))
        from_result = cursor.fetchone()
        
        
        cursor.execute('SELECT account_id FROM accounts WHERE account_id = ?',
                      (to_account,))
        to_result = cursor.fetchone()
        
        if not from_result or not to_result or from_result[0] < amount:
            conn.close()
            return False
        
        
        from_balance = from_result[0] - amount
        cursor.execute('UPDATE accounts SET balance = ? WHERE account_id = ?',
                      (from_balance, from_account))
        
        cursor.execute('SELECT balance FROM accounts WHERE account_id = ?',
                      (to_account,))
        to_balance = cursor.fetchone()[0] + amount
        cursor.execute('UPDATE accounts SET balance = ? WHERE account_id = ?',
                      (to_balance, to_account))
        
    
        cursor.execute('''
            INSERT INTO transactions (account_id, transaction_type, amount,
                                    balance_after, description)
            VALUES (?, ?, ?, ?, ?)
        ''', (from_account, 'transfer_out', amount, from_balance,
              f'Transfer to account {to_account}'))
        
        cursor.execute('''
            INSERT INTO transactions (account_id, transaction_type, amount,
                                    balance_after, description)
            VALUES (?, ?, ?, ?, ?)
        ''', (to_account, 'transfer_in', amount, to_balance,
              f'Transfer from account {from_account}'))
        
        conn.commit()
        conn.close()
        
        return True
    
    def get_balance(self, account_id: int) -> Optional[float]:
        """Get account balance"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('SELECT balance FROM accounts WHERE account_id = ?',
                      (account_id,))
        result = cursor.fetchone()
        conn.close()
        
        return result[0] if result else None
    
    def get_transaction_history(self, account_id: int, 
                               limit: int = 10) -> List[Tuple]:
        """Get transaction history for an account"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT transaction_id, transaction_type, amount, balance_after,
                   description, transaction_date
            FROM transactions
            WHERE account_id = ?
            ORDER BY transaction_date DESC
            LIMIT ?
        ''', (account_id, limit))
        
        transactions = cursor.fetchall()
        conn.close()
        
        return transactions
    
    def get_customer_accounts(self, customer_id: int) -> List[Tuple]:
        """Get all accounts for a customer"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT account_id, account_type, balance, status, created_at
            FROM accounts
            WHERE customer_id = ?
        ''', (customer_id,))
        
        accounts = cursor.fetchall()
        conn.close()
        
        return accounts
    
    def apply_for_loan(self, customer_id: int, loan_amount: float,
                       interest_rate: float, loan_term_months: int) -> Optional[int]:
        """Apply for a loan"""
        if loan_amount <= 0 or interest_rate < 0 or loan_term_months <= 0:
            return None
        
        
        monthly_rate = interest_rate / 12 / 100
        monthly_payment = loan_amount * (monthly_rate * (1 + monthly_rate)**loan_term_months) / \
                         ((1 + monthly_rate)**loan_term_months - 1)
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO loans (customer_id, loan_amount, interest_rate,
                             loan_term_months, monthly_payment, outstanding_balance)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (customer_id, loan_amount, interest_rate, loan_term_months,
              monthly_payment, loan_amount))
        
        loan_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return loan_id


if __name__ == "__main__":
    bank = BankingSystem()
    
    
    customer_id = bank.create_customer(
        "John Doe", 
        "john.doe@example.com", 
        "9876543210",
        "secure_password",
        "123 Main St, Chennai"
    )
    
    print(f"Customer created with ID: {customer_id}")
    
    
    savings_account = bank.create_account(customer_id, "savings", 10000)
    print(f"Savings account created: {savings_account}")
    
    
    bank.deposit(savings_account, 5000, "Salary credit")
    bank.withdraw(savings_account, 2000, "ATM withdrawal")
    
    
    balance = bank.get_balance(savings_account)
    print(f"Current balance: ₹{balance}")
    
    
    history = bank.get_transaction_history(savings_account)
    print("\nTransaction History:")
    for txn in history:
        print(f"  {txn[1]}: ₹{txn[2]} - Balance: ₹{txn[3]}")