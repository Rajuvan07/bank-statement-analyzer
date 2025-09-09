from typing import List, Dict, Any
from pathlib import Path
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from ..models import TransactionRecord

class ExcelExporter:
    """Export transactions to Excel format"""
    
    def export(self, transactions: List[TransactionRecord], 
              account_info: Dict[str, Any], summary: Dict[str, Any], 
              output_path: str):
        """Export transactions to Excel file"""
        
        wb = openpyxl.Workbook()
        
        # Create transactions sheet
        ws_transactions = wb.active
        ws_transactions.title = "Transactions"
        
        # Headers
        headers = [
            'Date', 'Description', 'Amount', 'Balance', 'Currency',
            'Type', 'Category', 'Reference', 'Account Number',
            'Bank Code', 'Source File'
        ]
        
        # Style headers
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        
        for col, header in enumerate(headers, 1):
            cell = ws_transactions.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(horizontal="center")
        
        # Add transaction data
        for row, txn in enumerate(transactions, 2):
            ws_transactions.cell(row=row, column=1, value=txn.date.isoformat())
            ws_transactions.cell(row=row, column=2, value=txn.description)
            ws_transactions.cell(row=row, column=3, value=txn.amount)
            ws_transactions.cell(row=row, column=4, value=txn.balance)
            ws_transactions.cell(row=row, column=5, value=txn.currency)
            ws_transactions.cell(row=row, column=6, value=txn.txn_type.value)
            ws_transactions.cell(row=row, column=7, value=txn.category.value)
            ws_transactions.cell(row=row, column=8, value=txn.reference_number or '')
            ws_transactions.cell(row=row, column=9, value=txn.account_number or '')
            ws_transactions.cell(row=row, column=10, value=txn.bank_code or '')
            ws_transactions.cell(row=row, column=11, value=Path(txn.source_file).name if txn.source_file else '')
        
        # Auto-adjust column widths
        for column in ws_transactions.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws_transactions.column_dimensions[column_letter].width = adjusted_width
        
        # Create summary sheet
        ws_summary = wb.create_sheet("Summary")
        ws_summary.cell(row=1, column=1, value="Summary").font = Font(bold=True, size=14)
        
        row = 3
        for key, value in summary.items():
            ws_summary.cell(row=row, column=1, value=key.replace('_', ' ').title())
            ws_summary.cell(row=row, column=2, value=str(value))
            row += 1
        
        # Create account info sheet
        if account_info:
            ws_account = wb.create_sheet("Account Info")
            ws_account.cell(row=1, column=1, value="Account Information").font = Font(bold=True, size=14)
            
            row = 3
            for key, value in account_info.items():
                ws_account.cell(row=row, column=1, value=key.replace('_', ' ').title())
                ws_account.cell(row=row, column=2, value=str(value))
                row += 1
        
        wb.save(output_path)