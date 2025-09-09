import re
from datetime import datetime
from typing import List, Dict, Any
import dateparser
from .base_parser import ParserBase
from ..models import TransactionRecord, TransactionType, TransactionCategory

class GenericParser(ParserBase):
    """Generic parser for unknown bank statement formats"""
    
    def can_parse(self, text: str) -> bool:
        """Generic parser can always attempt to parse"""
        return True
    
    def parse(self, text: str, source_file: str) -> List[TransactionRecord]:
        """Generic parsing using common patterns"""
        transactions = []
        
        # Look for common date patterns and amounts
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for date patterns
            date_patterns = [
                r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\b',
                r'\b(\d{1,2}-[A-Za-z]{3}-\d{2,4})\b',
                r'\b(\d{2,4}[/-]\d{1,2}[/-]\d{1,2})\b'
            ]
            
            date_match = None
            for pattern in date_patterns:
                date_match = re.search(pattern, line)
                if date_match:
                    break
            
            if not date_match:
                continue
            
            date_str = date_match.group(1)
            parsed_date = dateparser.parse(date_str)
            if not parsed_date:
                continue
            
            # Look for amounts
            amounts = re.findall(r'[\d,]+\.?\d*', line)
            if len(amounts) < 2:
                continue
            
            # Extract description (text between date and amounts)
            description_start = date_match.end()
            description_parts = []
            
            for word in line[description_start:].split():
                if not re.match(r'^[\d,]+\.?\d*$', word):
                    description_parts.append(word)
                else:
                    break
            
            description = ' '.join(description_parts[:10])  # Limit length
            if not description.strip():
                description = "Transaction"
            
            # Use last amount as balance, second-to-last as transaction amount
            balance = self.clean_balance(amounts[-1])
            amount = self.clean_amount(amounts[-2] if len(amounts) >= 2 else amounts[-1])
            
            # Simple heuristic for transaction type
            txn_type = TransactionType.DEBIT if amount < 0 else TransactionType.CREDIT
            
            transaction = TransactionRecord(
                date=parsed_date.date(),
                description=description,
                amount=amount,
                balance=balance,
                txn_type=txn_type,
                category=TransactionCategory.OTHER,
                bank_code="GENERIC",
                source_file=source_file
            )
            
            transactions.append(transaction)
        
        return sorted(transactions, key=lambda t: t.date)
    
    def extract_account_info(self, text: str) -> Dict[str, Any]:
        """Extract basic account information"""
        info = {}
        
        # Look for account number patterns
        acc_patterns = [
            r'Account No\.?\s*(\d+)',
            r'A/c No\.?\s*(\d+)',
            r'Account Number\s*(\d+)'
        ]
        
        for pattern in acc_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                info['account_number'] = match.group(1)
                break
        
        return info