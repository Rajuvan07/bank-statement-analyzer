import re
from datetime import datetime
from typing import List, Dict, Any
import dateparser
from .base_parser import ParserBase
from ..models import TransactionRecord, TransactionType, TransactionCategory

class SBIParser(ParserBase):
    """Parser for State Bank of India statements"""
    
    def can_parse(self, text: str) -> bool:
        """Check if this is an SBI statement"""
        sbi_indicators = [
            'STATE BANK OF INDIA',
            'Account Statement',
            'SBIN',
            'Account Number'
        ]
        text_upper = text.upper()
        return any(indicator in text_upper for indicator in sbi_indicators)
    
    def parse(self, text: str, source_file: str) -> List[TransactionRecord]:
        """Parse SBI statement transactions"""
        transactions = []
        lines = text.split('\n')
        
        # Extract account number for reference
        account_number = self._extract_account_number(text)
        
        # Find transaction section
        in_transaction_section = False
        
        for i, line in enumerate(lines):
            line = line.strip()
            if not line:
                continue
            
            # Check if we're in the transaction section
            if re.search(r'Date.*Narration.*Debit.*Credit.*Balance', line, re.IGNORECASE):
                in_transaction_section = True
                continue
            
            if not in_transaction_section:
                continue
            
            # Parse transaction line
            transaction = self._parse_transaction_line(line, account_number, source_file)
            if transaction:
                transactions.append(transaction)
        
        # Also try pattern-based extraction for better coverage
        pattern_transactions = self._extract_transactions_by_pattern(text, account_number, source_file)
        
        # Combine and deduplicate
        all_transactions = transactions + pattern_transactions
        unique_transactions = self._deduplicate_transactions(all_transactions)
        
        return sorted(unique_transactions, key=lambda t: t.date)
    
    def _extract_account_number(self, text: str) -> str:
        """Extract account number from SBI statement"""
        # Pattern for SBI account number
        match = re.search(r'Account Number\s*(\d+)', text)
        if match:
            return match.group(1)
        return ""
    
    def _parse_transaction_line(self, line: str, account_number: str, source_file: str) -> TransactionRecord:
        """Parse a single transaction line"""
        # SBI transaction pattern: Date Narration Ref/Cheque No. Debit Credit Balance
        # More flexible pattern to handle various formats
        
        # Try to extract date at the beginning
        date_match = re.match(r'^(\d{1,2}-[A-Za-z]{3}-\d{2,4})', line)
        if not date_match:
            return None
        
        date_str = date_match.group(1)
        remaining_line = line[len(date_str):].strip()
        
        # Parse the date
        try:
            parsed_date = dateparser.parse(date_str)
            if not parsed_date:
                return None
            transaction_date = parsed_date.date()
        except:
            return None
        
        # Extract amounts (last 3 numbers are typically debit, credit, balance)
        amounts = re.findall(r'[\d,]+\.?\d*', remaining_line)
        if len(amounts) < 2:
            return None
        
        # Get the last few amounts
        balance = self.clean_balance(amounts[-1])
        
        # Determine debit/credit and amount
        if len(amounts) >= 3:
            debit_str = amounts[-3] if amounts[-3] != amounts[-1] else ""
            credit_str = amounts[-2] if amounts[-2] != amounts[-1] else ""
        else:
            debit_str = amounts[-2] if len(amounts) >= 2 else ""
            credit_str = ""
        
        # Determine transaction type and amount
        debit_amount = self.clean_amount(debit_str) if debit_str else 0
        credit_amount = self.clean_amount(credit_str) if credit_str else 0
        
        if debit_amount > 0:
            txn_type = TransactionType.DEBIT
            amount = -debit_amount
        elif credit_amount > 0:
            txn_type = TransactionType.CREDIT
            amount = credit_amount
        else:
            # Fallback - determine from balance change (simplified)
            txn_type = TransactionType.DEBIT
            amount = -abs(self.clean_amount(amounts[-2]) if len(amounts) >= 2 else 0)
        
        # Extract description (everything between date and amounts)
        description_parts = []
        for part in remaining_line.split():
            if not re.match(r'^[\d,]+\.?\d*$', part):
                description_parts.append(part)
            else:
                break
        
        description = ' '.join(description_parts[:15])  # Limit description length
        
        # Extract reference number
        ref_match = re.search(r'(\d{6,})', line)
        reference_number = ref_match.group(1) if ref_match else None
        
        # Categorize transaction
        category = self._categorize_transaction(description)
        
        return TransactionRecord(
            date=transaction_date,
            description=description,
            amount=amount,
            balance=balance,
            txn_type=txn_type,
            category=category,
            reference_number=reference_number,
            account_number=account_number,
            bank_code="SBIN",
            source_file=source_file
        )
    
    def _extract_transactions_by_pattern(self, text: str, account_number: str, source_file: str) -> List[TransactionRecord]:
        """Extract transactions using regex patterns"""
        transactions = []
        
        # Pattern for SBI transaction format
        pattern = r'(\d{1,2}-[A-Za-z]{3}-\d{2,4})[^\d]*?([A-Z\s\d/.-]+?)(\d+)?\s*([\d,]+\.?\d*)\s*([\d,]+\.?\d*)'
        
        matches = re.findall(pattern, text, re.MULTILINE)
        
        for match in matches:
            try:
                date_str, description, ref_num, amount1, amount2 = match
                
                # Parse date
                parsed_date = dateparser.parse(date_str)
                if not parsed_date:
                    continue
                
                transaction_date = parsed_date.date()
                
                # Clean description
                description = description.strip()
                if len(description) > 100:
                    description = description[:100] + "..."
                
                # Determine amounts
                amount1_val = self.clean_amount(amount1)
                amount2_val = self.clean_amount(amount2)
                
                # Simple heuristic: larger amount is usually balance
                if amount2_val > amount1_val:
                    amount = amount1_val
                    balance = amount2_val
                    txn_type = TransactionType.DEBIT if amount < 0 else TransactionType.CREDIT
                else:
                    amount = amount2_val
                    balance = amount1_val
                    txn_type = TransactionType.CREDIT if amount > 0 else TransactionType.DEBIT
                
                category = self._categorize_transaction(description)
                
                transaction = TransactionRecord(
                    date=transaction_date,
                    description=description,
                    amount=amount,
                    balance=balance,
                    txn_type=txn_type,
                    category=category,
                    reference_number=ref_num or None,
                    account_number=account_number,
                    bank_code="SBIN",
                    source_file=source_file
                )
                
                transactions.append(transaction)
                
            except Exception:
                continue
        
        return transactions
    
    def _categorize_transaction(self, description: str) -> TransactionCategory:
        """Categorize transaction based on description"""
        desc_upper = description.upper()
        
        # Salary patterns
        if any(word in desc_upper for word in ['SALARY', 'SAL CREDIT', 'PAYROLL']):
            return TransactionCategory.SALARY
        
        # Transfer patterns
        if any(word in desc_upper for word in ['TRANSFER', 'IMPS', 'NEFT', 'RTGS', 'UPI']):
            return TransactionCategory.TRANSFER
        
        # ATM patterns
        if any(word in desc_upper for word in ['ATM', 'CASH WITHDRAWAL', 'ATM WDL']):
            return TransactionCategory.ATM_WITHDRAWAL
        
        # Interest patterns
        if any(word in desc_upper for word in ['INTEREST', 'INT CREDIT']):
            return TransactionCategory.INTEREST
        
        # Fees patterns
        if any(word in desc_upper for word in ['CHARGES', 'FEE', 'PENALTY', 'SMS CHRG']):
            return TransactionCategory.FEES
        
        return TransactionCategory.OTHER
    
    def _deduplicate_transactions(self, transactions: List[TransactionRecord]) -> List[TransactionRecord]:
        """Remove duplicate transactions"""
        seen = set()
        unique_transactions = []
        
        for txn in transactions:
            # Create a unique key based on date, amount, and description
            key = (txn.date, txn.amount, txn.description[:50])
            if key not in seen:
                seen.add(key)
                unique_transactions.append(txn)
        
        return unique_transactions
    
    def extract_account_info(self, text: str) -> Dict[str, Any]:
        """Extract account information from SBI statement"""
        info = {}
        
        # Account number
        acc_match = re.search(r'Account Number\s*(\d+)', text)
        if acc_match:
            info['account_number'] = acc_match.group(1)
        
        # Account holder name
        name_match = re.search(r'Account Name\s*([^\n]+)', text)
        if name_match:
            info['account_holder'] = name_match.group(1).strip()
        
        # Branch
        branch_match = re.search(r'Branch\s*([^\n]+)', text)
        if branch_match:
            info['branch'] = branch_match.group(1).strip()
        
        # IFSC
        ifsc_match = re.search(r'IFS.*Code\s*([A-Z0-9]+)', text)
        if ifsc_match:
            info['ifsc_code'] = ifsc_match.group(1)
        
        # Account type
        type_match = re.search(r'Account Type\s*([^\n]+)', text)
        if type_match:
            info['account_type'] = type_match.group(1).strip()
        
        # Statement period
        period_match = re.search(r'Account Statement for the period(\d{2}/\d{2}/\d{4})to(\d{2}/\d{2}/\d{4})', text)
        if period_match:
            info['statement_period'] = {
                'from': period_match.group(1),
                'to': period_match.group(2)
            }
        
        return info