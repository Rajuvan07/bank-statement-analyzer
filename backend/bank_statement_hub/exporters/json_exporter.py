import json
from typing import List, Dict, Any
from pathlib import Path
from ..models import TransactionRecord

class JSONExporter:
    """Export transactions to JSON format"""
    
    def export(self, transactions: List[TransactionRecord], 
              account_info: Dict[str, Any], summary: Dict[str, Any], 
              output_path: str):
        """Export transactions to JSON file"""
        
        data = {
            "account_info": account_info,
            "summary": summary,
            "transactions": [
                {
                    "date": txn.date.isoformat(),
                    "description": txn.description,
                    "amount": txn.amount,
                    "balance": txn.balance,
                    "currency": txn.currency,
                    "txn_type": txn.txn_type.value,
                    "category": txn.category.value,
                    "reference_number": txn.reference_number,
                    "account_number": txn.account_number,
                    "bank_code": txn.bank_code,
                    "source_file": Path(txn.source_file).name if txn.source_file else None
                }
                for txn in transactions
            ]
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)