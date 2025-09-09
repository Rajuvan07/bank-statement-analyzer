from abc import ABC, abstractmethod
from typing import List, Dict, Any
from ..models import TransactionRecord

class ParserBase(ABC):
    """Base class for all bank statement parsers"""
    
    @abstractmethod
    def can_parse(self, text: str) -> bool:
        """Check if this parser can handle the given text"""
        pass
    
    @abstractmethod
    def parse(self, text: str, source_file: str) -> List[TransactionRecord]:
        """Parse transactions from the text"""
        pass
    
    @abstractmethod
    def extract_account_info(self, text: str) -> Dict[str, Any]:
        """Extract account information from the text"""
        pass
    
    def clean_amount(self, amount_str: str) -> float:
        """Clean and convert amount string to float"""
        if not amount_str:
            return 0.0
        
        # Remove commas and extra spaces
        cleaned = amount_str.replace(',', '').strip()
        
        # Handle negative amounts
        is_negative = cleaned.startswith('-') or cleaned.endswith('DR')
        cleaned = cleaned.replace('-', '').replace('DR', '').replace('CR', '').strip()
        
        try:
            amount = float(cleaned)
            return -amount if is_negative else amount
        except ValueError:
            return 0.0
    
    def clean_balance(self, balance_str: str) -> float:
        """Clean and convert balance string to float"""
        return self.clean_amount(balance_str)