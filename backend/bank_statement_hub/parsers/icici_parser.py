import re
from datetime import datetime
from typing import List, Dict, Any
import dateparser
from .base_parser import ParserBase
from ..models import TransactionRecord, TransactionType, TransactionCategory

class ICICIParser(ParserBase):
    """Parser for ICICI Bank statements"""
    
    def can_parse(self, text: str) -> bool:
        """Check if this is an ICICI statement"""
        indicators = ['ICICI BANK', 'ICICI', 'WWW.ICICIBANK.COM']
        text_upper = text.upper()
        return any(indicator in text_upper for indicator in indicators)
    
    def parse(self, text: str, source_file: str) -> List[TransactionRecord]:
        """Parse ICICI statement transactions"""
        transactions = []
        account_number = self._extract_account_number(text)
        
        # ICICI pattern
        pattern = r'(\d{1,2}/\d{1,2}/\d{2,4})\s+([^0-9]+?)\s+([\d,]+\.?\d*)\s+([\d,]+\.?\d*)'
        matches = re.findall(pattern, text, re.MULTILINE)
        
        for match in matches:
            try:
                date_str, description, amount_str, balance_str = match
                
                parsed_date = dateparser.parse(date_str)
                if not parsed_date:
                    continue
                
                amount = self.clean_amount(amount_str)
                balance = self.clean_balance(balance_str)
                
                # Determine transaction type based on description or amount
                if any(word in description.upper() for word in ['WITHDRAWAL', 'DEBIT', 'CHARGES']):
                    txn_type = TransactionType.DEBIT
                    amount = -abs(amount)
                else:
                    txn_type = TransactionType.CREDIT
                
                category = self._categorize_transaction(description)
                
                transaction = TransactionRecord(
                    date=parsed_date.date(),
                    description=description.strip(),
                    amount=amount,
                    balance=balance,
                    txn_type=txn_type,
                    category=category,
                    account_number=account_number,
                    bank_code="ICICI",
                    source_file=source_file
                )
                
                transactions.append(transaction)
                
            except Exception:
                continue
        
        return sorted(transactions, key=lambda t: t.date)
    
    def _extract_account_number(self, text: str) -> str:
        """Extract account number from ICICI statement"""
        match = re.search(r'Account No\.?\s*(\d+)', text)
        return match.group(1) if match else ""
    
    def _categorize_transaction(self, description: str) -> TransactionCategory:
        """Categorize ICICI transaction"""
        desc_upper = description.upper()
        
        if any(word in desc_upper for word in ['SALARY', 'SAL']):
            return TransactionCategory.SALARY
        elif any(word in desc_upper for word in ['TRANSFER', 'IMPS', 'NEFT', 'RTGS']):
            return TransactionCategory.TRANSFER
        elif any(word in desc_upper for word in ['ATM', 'CASH']):
            return TransactionCategory.ATM_WITHDRAWAL
        elif any(word in desc_upper for word in ['INTEREST']):
            return TransactionCategory.INTEREST
        elif any(word in desc_upper for word in ['CHARGES', 'FEE']):
            return TransactionCategory.FEES
        else:
            return TransactionCategory.OTHER
    
    def extract_account_info(self, text: str) -> Dict[str, Any]:
        """Extract account information from ICICI statement"""
        info = {}
        
        # Account number
        acc_match = re.search(r'Account No\.?\s*(\d+)', text)
        if acc_match:
            info['account_number'] = acc_match.group(1)
        
        return info