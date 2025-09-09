import fitz  # PyMuPDF
import re
import time
from pathlib import Path
from typing import Optional, List, Dict, Any
from datetime import datetime
import dateparser
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn

from .models import ProcessingResult, BankType, TransactionRecord, TransactionType, BankDetectionResult
from .parsers import SBIParser, HDFCParser, ICICIParser, AxisParser, GenericParser
from .bank_detector import BankDetector
from .exporters import CSVExporter, ExcelExporter, JSONExporter

console = Console()

class BankStatementProcessor:
    """Main processor for bank statements with plugin architecture"""
    
    def __init__(self):
        self.parsers = {
            BankType.SBI: SBIParser(),
            BankType.HDFC: HDFCParser(),
            BankType.ICICI: ICICIParser(),
            BankType.AXIS: AxisParser(),
            BankType.GENERIC: GenericParser()
        }
        self.detector = BankDetector()
        self.exporters = {
            'csv': CSVExporter(),
            'excel': ExcelExporter(),
            'json': JSONExporter()
        }
    
    def process_file(self, file_path: str) -> ProcessingResult:
        """Process a single bank statement file"""
        start_time = time.time()
        file_path = Path(file_path)
        
        try:
            console.log(f"[bold blue]Processing file: {file_path.name}[/bold blue]")
            
            # Extract text from PDF
            text = self._extract_text_from_pdf(file_path)
            if not text.strip():
                return ProcessingResult(
                    success=False,
                    error_message="Could not extract text from PDF"
                )
            
            # Detect bank type
            with console.status("[bold green]Detecting bank type..."):
                detection_result = self.detector.detect_bank(text)
                console.log(f"[green]Detected bank: {detection_result.bank_type} (confidence: {detection_result.confidence:.2f})[/green]")
            
            # Parse transactions using appropriate parser
            parser = self.parsers[detection_result.bank_type]
            
            with console.status("[bold green]Parsing transactions..."):
                transactions = parser.parse(text, str(file_path))
            
            if not transactions:
                return ProcessingResult(
                    success=False,
                    error_message="No transactions found in the statement"
                )
            
            # Extract account information
            account_info = parser.extract_account_info(text)
            
            # Generate summary
            summary = self._generate_summary(transactions)
            
            # Export results
            self._export_results(transactions, account_info, summary, file_path)
            
            processing_time = time.time() - start_time
            
            console.log(f"[bold green]✅ Processing completed! Found {len(transactions)} transactions in {processing_time:.2f}s[/bold green]")
            
            return ProcessingResult(
                success=True,
                bank_type=detection_result.bank_type,
                total_transactions=len(transactions),
                transactions=transactions,
                account_info=account_info,
                summary=summary,
                processing_time=processing_time
            )
            
        except Exception as e:
            processing_time = time.time() - start_time
            console.log(f"[bold red]❌ Error processing file: {str(e)}[/bold red]")
            return ProcessingResult(
                success=False,
                error_message=str(e),
                processing_time=processing_time
            )
    
    def _extract_text_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF using PyMuPDF"""
        try:
            doc = fitz.open(str(file_path))
            text_parts = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                text_parts.append(text)
            
            doc.close()
            return "\n".join(text_parts)
        except Exception as e:
            console.log(f"[red]Error extracting text from PDF: {str(e)}[/red]")
            raise
    
    def _generate_summary(self, transactions: List[TransactionRecord]) -> Dict[str, Any]:
        """Generate financial summary from transactions"""
        if not transactions:
            return {}
        
        total_credits = sum(t.amount for t in transactions if t.txn_type == TransactionType.CREDIT)
        total_debits = sum(abs(t.amount) for t in transactions if t.txn_type == TransactionType.DEBIT)
        
        # Find largest transactions
        largest_credit = max((t for t in transactions if t.txn_type == TransactionType.CREDIT), 
                           key=lambda x: x.amount, default=None)
        largest_debit = max((t for t in transactions if t.txn_type == TransactionType.DEBIT), 
                          key=lambda x: abs(x.amount), default=None)
        
        return {
            "total_credits": total_credits,
            "total_debits": total_debits,
            "net_amount": total_credits - total_debits,
            "transaction_count": len(transactions),
            "date_range": {
                "start": min(t.date for t in transactions).isoformat(),
                "end": max(t.date for t in transactions).isoformat()
            },
            "largest_credit": {
                "amount": largest_credit.amount,
                "description": largest_credit.description,
                "date": largest_credit.date.isoformat()
            } if largest_credit else None,
            "largest_debit": {
                "amount": abs(largest_debit.amount),
                "description": largest_debit.description,
                "date": largest_debit.date.isoformat()
            } if largest_debit else None
        }
    
    def _export_results(self, transactions: List[TransactionRecord], 
                       account_info: Dict[str, Any], summary: Dict[str, Any], 
                       file_path: Path):
        """Export results in multiple formats"""
        try:
            output_dir = file_path.parent
            output_dir.mkdir(exist_ok=True)
            
            # Export to different formats
            for format_name, exporter in self.exporters.items():
                output_file = output_dir / f"bank_statement_processed.{format_name}"
                exporter.export(transactions, account_info, summary, str(output_file))
                console.log(f"[green]Exported to {output_file}[/green]")
                
        except Exception as e:
            console.log(f"[red]Error exporting results: {str(e)}[/red]")