import csv
from typing import List, Dict, Any
from pathlib import Path
from ..models import TransactionRecord

class CSVExporter:
    """Export transactions to CSV format"""
    
    def export(self, transactions: List[TransactionRecord], 
              account_info: Dict[str, Any], summary: Dict[str, Any], 
              output_path: str):
        """Export transactions to CSV file"""
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = [
                'date', 'description', 'amount', 'balance', 'currency',
                'txn_type', 'category', 'reference_number', 'account_number',
                'bank_code', 'source_file'
            ]
            
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            writer.writeheader()
            
            for txn in transactions:
                writer.writerow({
                    'date': txn.date.isoformat(),
                    'description': txn.description,
                    'amount': txn.amount,
                    'balance': txn.balance,
                    'currency': txn.currency,
                    'txn_type': txn.txn_type.value,
                    'category': txn.category.value,
                    'reference_number': txn.reference_number or '',
                    'account_number': txn.account_number or '',
                    'bank_code': txn.bank_code or '',
                    'source_file': Path(txn.source_file).name if txn.source_file else ''
                })