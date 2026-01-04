
import unittest
import os
from banking_system import BankingSystem

class TestBankingSystem(unittest.TestCase):
    """Comprehensive test suite for Banking System"""
    
    def setUp(self):
        """Set up test database before each test"""
        self.test_db = "test_banking.db"
        self.bank = BankingSystem(self.test_db)
    
    def tearDown(self):
        """Clean up test database after each test"""
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
    
    
    def test_create_customer_success(self):
        """Test successful customer creation"""
        customer_id = self.bank.create_customer(
            "Alice Smith",
            "alice@example.com",
            "9876543210",
            "password123",
            "456 Park Ave"
        )
        self.assertIsNotNone(customer_id)
        self.assertIsInstance(customer_id, int)
    
    def test_create_customer_duplicate_email(self):
        """Test customer creation with duplicate email fails"""
        self.bank.create_customer(
            "Bob Jones",
            "bob@example.com",
            "9876543210",
            "password123"
        )
        
      
        duplicate = self.bank.create_customer(
            "Bob Smith",
            "bob@example.com",
            "9999999999",
            "password456"
        )
        self.assertIsNone(duplicate)
    
    def test_password_hashing(self):
        """Test that passwords are hashed"""
        password = "my_secure_password"
        hash1 = self.bank.hash_password(password)
        hash2 = self.bank.hash_password(password)
        
        self.assertEqual(hash1, hash2)
        self.assertNotEqual(hash1, password)
        self.assertEqual(len(hash1), 64)  # SHA256 produces 64 char hex
    
    def test_create_account_success(self):
        """Test successful account creation"""
        customer_id = self.bank.create_customer(
            "Charlie Brown",
            "charlie@example.com",
            "8765432109",
            "password123"
        )
        
        account_id = self.bank.create_account(customer_id, "savings", 5000)
        self.assertIsNotNone(account_id)
        
        balance = self.bank.get_balance(account_id)
        self.assertEqual(balance, 5000)
    
    def test_create_account_invalid_type(self):
        """Test account creation with invalid type fails"""
        customer_id = self.bank.create_customer(
            "Diana Prince",
            "diana@example.com",
            "7654321098",
            "password123"
        )
        
        account_id = self.bank.create_account(customer_id, "invalid_type")
        self.assertIsNone(account_id)
    
    def test_get_customer_accounts(self):
        
        customer_id = self.bank.create_customer(
            "Eve Adams",
            "eve@example.com",
            "6543210987",
            "password123"
        )
        
        acc1 = self.bank.create_account(customer_id, "savings", 1000)
        acc2 = self.bank.create_account(customer_id, "current", 2000)
        
        accounts = self.bank.get_customer_accounts(customer_id)
        self.assertEqual(len(accounts), 2)
    
    
    def test_deposit_success(self):
        """Test successful deposit"""
        customer_id = self.bank.create_customer(
            "Frank Miller",
            "frank@example.com",
            "5432109876",
            "password123"
        )
        account_id = self.bank.create_account(customer_id, "savings", 1000)
        
        result = self.bank.deposit(account_id, 500)
        self.assertTrue(result)
        
        balance = self.bank.get_balance(account_id)
        self.assertEqual(balance, 1500)
    
    def test_deposit_negative_amount(self):
        """Test deposit with negative amount fails"""
        customer_id = self.bank.create_customer(
            "Grace Lee",
            "grace@example.com",
            "4321098765",
            "password123"
        )
        account_id = self.bank.create_account(customer_id, "savings", 1000)
        
        result = self.bank.deposit(account_id, -500)
        self.assertFalse(result)
        
        balance = self.bank.get_balance(account_id)
        self.assertEqual(balance, 1000)
    
    def test_deposit_zero_amount(self):
        """Test deposit with zero amount fails"""
        customer_id = self.bank.create_customer(
            "Henry Ford",
            "henry@example.com",
            "3210987654",
            "password123"
        )
        account_id = self.bank.create_account(customer_id, "savings", 1000)
        
        result = self.bank.deposit(account_id, 0)
        self.assertFalse(result)
    
    def test_deposit_invalid_account(self):
        """Test deposit to non-existent account fails"""
        result = self.bank.deposit(99999, 500)
        self.assertFalse(result)
    
  
    def test_withdraw_success(self):
        """Test successful withdrawal"""
        customer_id = self.bank.create_customer(
            "Ivy Chen",
            "ivy@example.com",
            "2109876543",
            "password123"
        )
        account_id = self.bank.create_account(customer_id, "savings", 2000)
        
        result = self.bank.withdraw(account_id, 500)
        self.assertTrue(result)
        
        balance = self.bank.get_balance(account_id)
        self.assertEqual(balance, 1500)
    
    def test_withdraw_insufficient_funds(self):
        """Test withdrawal with insufficient funds fails"""
        customer_id = self.bank.create_customer(
            "Jack Ryan",
            "jack@example.com",
            "1098765432",
            "password123"
        )
        account_id = self.bank.create_account(customer_id, "savings", 500)
        
        result = self.bank.withdraw(account_id, 1000)
        self.assertFalse(result)
        
        balance = self.bank.get_balance(account_id)
        self.assertEqual(balance, 500)
    
    def test_withdraw_negative_amount(self):
        """Test withdrawal with negative amount fails"""
        customer_id = self.bank.create_customer(
            "Karen White",
            "karen@example.com",
            "0987654321",
            "password123"
        )
        account_id = self.bank.create_account(customer_id, "savings", 1000)
        
        result = self.bank.withdraw(account_id, -200)
        self.assertFalse(result)
    
    
    def test_transfer_success(self):
        """Test successful transfer between accounts"""
        customer_id = self.bank.create_customer(
            "Laura Palmer",
            "laura@example.com",
            "9988776655",
            "password123"
        )
        
        acc1 = self.bank.create_account(customer_id, "savings", 5000)
        acc2 = self.bank.create_account(customer_id, "current", 1000)
        
        result = self.bank.transfer(acc1, acc2, 2000)
        self.assertTrue(result)
        
        balance1 = self.bank.get_balance(acc1)
        balance2 = self.bank.get_balance(acc2)
        
        self.assertEqual(balance1, 3000)
        self.assertEqual(balance2, 3000)
    
    def test_transfer_insufficient_funds(self):
        """Test transfer with insufficient funds fails"""
        customer_id = self.bank.create_customer(
            "Mike Ross",
            "mike@example.com",
            "8877665544",
            "password123"
        )
        
        acc1 = self.bank.create_account(customer_id, "savings", 1000)
        acc2 = self.bank.create_account(customer_id, "current", 500)
        
        result = self.bank.transfer(acc1, acc2, 2000)
        self.assertFalse(result)
        
        self.assertEqual(self.bank.get_balance(acc1), 1000)
        self.assertEqual(self.bank.get_balance(acc2), 500)
    
    def test_transfer_invalid_accounts(self):
        """Test transfer with invalid accounts fails"""
        customer_id = self.bank.create_customer(
            "Nancy Drew",
            "nancy@example.com",
            "7766554433",
            "password123"
        )
        acc1 = self.bank.create_account(customer_id, "savings", 1000)
        
        result = self.bank.transfer(acc1, 99999, 500)
        self.assertFalse(result)
    
    def test_transaction_history(self):
        """Test transaction history retrieval"""
        customer_id = self.bank.create_customer(
            "Oscar Wilde",
            "oscar@example.com",
            "6655443322",
            "password123"
        )
        account_id = self.bank.create_account(customer_id, "savings", 1000)
        
        self.bank.deposit(account_id, 500, "Deposit 1")
        self.bank.withdraw(account_id, 200, "Withdrawal 1")
        self.bank.deposit(account_id, 300, "Deposit 2")
        
        history = self.bank.get_transaction_history(account_id, limit=10)
        self.assertEqual(len(history), 4)  # 1 initial + 3 transactions
    
    def test_transaction_history_limit(self):
        """Test transaction history with limit"""
        customer_id = self.bank.create_customer(
            "Paula Abdul",
            "paula@example.com",
            "5544332211",
            "password123"
        )
        account_id = self.bank.create_account(customer_id, "savings", 1000)
        
        for i in range(5):
            self.bank.deposit(account_id, 100)
        
        history = self.bank.get_transaction_history(account_id, limit=3)
        self.assertEqual(len(history), 3)
    
    def test_apply_for_loan_success(self):
        """Test successful loan application"""
        customer_id = self.bank.create_customer(
            "Quincy Jones",
            "quincy@example.com",
            "4433221100",
            "password123"
        )
        
        loan_id = self.bank.apply_for_loan(
            customer_id,
            loan_amount=100000,
            interest_rate=8.5,
            loan_term_months=24
        )
        
        self.assertIsNotNone(loan_id)
        self.assertIsInstance(loan_id, int)
    
    def test_apply_for_loan_invalid_amount(self):
        """Test loan application with invalid amount fails"""
        customer_id = self.bank.create_customer(
            "Rachel Green",
            "rachel@example.com",
            "3322110099",
            "password123"
        )
        
        loan_id = self.bank.apply_for_loan(
            customer_id,
            loan_amount=-50000,
            interest_rate=8.5,
            loan_term_months=24
        )
        
        self.assertIsNone(loan_id)
    
    def test_apply_for_loan_invalid_term(self):
        """Test loan application with invalid term fails"""
        customer_id = self.bank.create_customer(
            "Sam Wilson",
            "sam@example.com",
            "2211009988",
            "password123"
        )
        
        loan_id = self.bank.apply_for_loan(
            customer_id,
            loan_amount=50000,
            interest_rate=8.5,
            loan_term_months=0
        )
        
        self.assertIsNone(loan_id)
    
    
    def test_large_deposit(self):
        """Test deposit with large amount"""
        customer_id = self.bank.create_customer(
            "Tom Hanks",
            "tom@example.com",
            "1100998877",
            "password123"
        )
        account_id = self.bank.create_account(customer_id, "savings", 0)
        
        large_amount = 10000000  # 1 crore
        result = self.bank.deposit(account_id, large_amount)
        self.assertTrue(result)
        
        balance = self.bank.get_balance(account_id)
        self.assertEqual(balance, large_amount)
    
    def test_multiple_accounts_same_customer(self):
        """Test creating multiple accounts for same customer"""
        customer_id = self.bank.create_customer(
            "Uma Thurman",
            "uma@example.com",
            "0099887766",
            "password123"
        )
        
        acc1 = self.bank.create_account(customer_id, "savings", 5000)
        acc2 = self.bank.create_account(customer_id, "current", 3000)
        acc3 = self.bank.create_account(customer_id, "fixed_deposit", 10000)
        
        accounts = self.bank.get_customer_accounts(customer_id)
        self.assertEqual(len(accounts), 3)



if __name__ == '__main__':
    unittest.main(verbosity=2)