import re
from typing import Dict, List
from fuzzywuzzy import fuzz
from .models import BankType, BankDetectionResult

class BankDetector:
    """Bank type detection using heuristics and pattern matching"""
    
    def __init__(self):
        self.bank_patterns = {
            BankType.SBI: {
                'keywords': ['STATE BANK OF INDIA', 'SBI', 'SBIN', 'Account Statement'],
                'account_patterns': [r'Account Number\s*\d+', r'SBIN\d+'],
                'ifsc_patterns': [r'SBIN\d{7}'],
                'micr_patterns': [r'\d{9}']
            },
            BankType.HDFC: {
                'keywords': ['HDFC BANK', 'HDFC', 'Housing Development Finance'],
                'account_patterns': [r'A/c No\.?\s*\d+', r'HDFC\d+'],
                'ifsc_patterns': [r'HDFC\d{7}'],
                'micr_patterns': [r'\d{9}']
            },
            BankType.ICICI: {
                'keywords': ['ICICI BANK', 'ICICI', 'Industrial Credit'],
                'account_patterns': [r'Account No\.?\s*\d+', r'ICIC\d+'],
                'ifsc_patterns': [r'ICIC\d{7}'],
                'micr_patterns': [r'\d{9}']
            },
            BankType.AXIS: {
                'keywords': ['AXIS BANK', 'AXIS', 'UTI BANK'],
                'account_patterns': [r'A/C No\.?\s*\d+', r'UTIB\d+'],
                'ifsc_patterns': [r'UTIB\d{7}'],
                'micr_patterns': [r'\d{9}']
            }
        }
    
    def detect_bank(self, text: str) -> BankDetectionResult:
        """Detect bank type from statement text"""
        text_upper = text.upper()
        scores = {}
        detected_patterns = []
        
        for bank_type, patterns in self.bank_patterns.items():
            score = 0
            bank_patterns = []
            
            # Check keywords
            for keyword in patterns['keywords']:
                if keyword in text_upper:
                    score += 30
                    bank_patterns.append(f"keyword: {keyword}")
                else:
                    # Fuzzy matching for keywords
                    for line in text_upper.split('\n')[:10]:  # Check first 10 lines
                        if fuzz.partial_ratio(keyword, line) > 80:
                            score += 20
                            bank_patterns.append(f"fuzzy keyword: {keyword}")
                            break
            
            # Check account patterns
            for pattern in patterns['account_patterns']:
                if re.search(pattern, text_upper):
                    score += 25
                    bank_patterns.append(f"account pattern: {pattern}")
            
            # Check IFSC patterns
            for pattern in patterns['ifsc_patterns']:
                if re.search(pattern, text_upper):
                    score += 20
                    bank_patterns.append(f"IFSC pattern: {pattern}")
            
            # Check MICR patterns
            for pattern in patterns['micr_patterns']:
                if re.search(pattern, text):
                    score += 15
                    bank_patterns.append(f"MICR pattern: {pattern}")
            
            scores[bank_type] = score
            if bank_patterns:
                detected_patterns.extend([f"{bank_type}: {p}" for p in bank_patterns])
        
        # Find best match
        if not scores or max(scores.values()) == 0:
            return BankDetectionResult(
                bank_type=BankType.GENERIC,
                confidence=0.0,
                detected_patterns=["No specific bank patterns detected"]
            )
        
        best_bank = max(scores, key=scores.get)
        confidence = min(scores[best_bank] / 100.0, 1.0)  # Normalize to 0-1
        
        return BankDetectionResult(
            bank_type=best_bank,
            confidence=confidence,
            detected_patterns=detected_patterns
        )