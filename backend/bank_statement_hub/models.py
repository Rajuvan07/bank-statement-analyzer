from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime, date, time
from enum import Enum

class TransactionType(str, Enum):
    DEBIT = "debit"
    CREDIT = "credit"

class TransactionCategory(str, Enum):
    SALARY = "salary"
    BUSINESS_INCOME = "business_income"
    INTEREST = "interest"
    DIVIDEND = "dividend"
    RENT = "rent"
    FOOD = "food"
    TRANSPORT = "transport"
    UTILITIES = "utilities"
    HEALTHCARE = "healthcare"
    ENTERTAINMENT = "entertainment"
    TRANSFER = "transfer"
    ATM_WITHDRAWAL = "atm_withdrawal"
    FEES = "fees"
    OTHER = "other"

class TransactionRecord(BaseModel):
    date: date
    description: str
    amount: float
    balance: float
    currency: str = "INR"
    txn_type: TransactionType
    category: TransactionCategory = TransactionCategory.OTHER
    reference_number: Optional[str] = None
    account_number: Optional[str] = None
    bank_code: Optional[str] = None
    source_file: Optional[str] = None

class BankType(str, Enum):
    SBI = "sbi"
    HDFC = "hdfc"
    ICICI = "icici"
    AXIS = "axis"
    GENERIC = "generic"

class ProcessingStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class ProcessingResult(BaseModel):
    success: bool
    bank_type: Optional[BankType] = None
    total_transactions: int = 0
    transactions: List[TransactionRecord] = []
    account_info: Dict[str, Any] = {}
    summary: Dict[str, Any] = {}
    error_message: Optional[str] = None
    processing_time: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "bank_type": self.bank_type,
            "total_transactions": self.total_transactions,
            "transactions": [
                {
                    "date": t.date.isoformat(),
                    "description": t.description,
                    "amount": t.amount,
                    "balance": t.balance,
                    "currency": t.currency,
                    "txn_type": t.txn_type,
                    "category": t.category,
                    "reference_number": t.reference_number,
                    "account_number": t.account_number,
                    "bank_code": t.bank_code,
                    "source_file": t.source_file
                }
                for t in self.transactions
            ],
            "account_info": self.account_info,
            "summary": self.summary,
            "error_message": self.error_message,
            "processing_time": self.processing_time
        }

class BankDetectionResult(BaseModel):
    bank_type: BankType
    confidence: float
    detected_patterns: List[str] = []