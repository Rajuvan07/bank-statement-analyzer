# Development Guide

## Project Structure

```
bank-statement-hub/
├── backend/                    # FastAPI backend
│   ├── server.py              # Main API server
│   ├── requirements.txt       # Python dependencies
│   ├── bank_statement_hub/    # Core processing modules
│   │   ├── __init__.py
│   │   ├── core.py           # Main processor class
│   │   ├── models.py         # Pydantic data models
│   │   ├── bank_detector.py  # Bank type detection
│   │   ├── parsers/          # Bank-specific parsers
│   │   │   ├── __init__.py
│   │   │   ├── base_parser.py
│   │   │   ├── sbi_parser.py
│   │   │   ├── hdfc_parser.py
│   │   │   ├── icici_parser.py
│   │   │   ├── axis_parser.py
│   │   │   └── generic_parser.py
│   │   └── exporters/        # Export format handlers
│   │       ├── __init__.py
│   │       ├── csv_exporter.py
│   │       ├── excel_exporter.py
│   │       └── json_exporter.py
├── frontend/                  # React frontend
│   ├── src/
│   │   ├── App.js            # Main React component
│   │   ├── App.css           # Styles
│   │   ├── index.js          # Entry point
│   │   └── components/       # UI components (Shadcn)
│   ├── package.json          # Node.js dependencies
│   └── public/
├── cli/
│   └── bsh                   # Command line interface
└── sample_data/
    └── sample_sbi.pdf        # Test file
```

## Backend Development

### Adding a New Bank Parser

1. **Create Parser File**
```python
# backend/bank_statement_hub/parsers/new_bank_parser.py
from .base_parser import ParserBase
from ..models import TransactionRecord, TransactionType

class NewBankParser(ParserBase):
    def can_parse(self, text: str) -> bool:
        return "NEW BANK" in text.upper()
    
    def parse(self, text: str, source_file: str) -> List[TransactionRecord]:
        # Implement parsing logic
        pass
    
    def extract_account_info(self, text: str) -> Dict[str, Any]:
        # Extract account information
        pass
```

2. **Register Parser**
```python
# backend/bank_statement_hub/parsers/__init__.py
from .new_bank_parser import NewBankParser
```

3. **Add to Core Processor**
```python
# backend/bank_statement_hub/core.py
from .parsers import NewBankParser

class BankStatementProcessor:
    def __init__(self):
        self.parsers = {
            # ... existing parsers
            BankType.NEW_BANK: NewBankParser(),
        }
```

4. **Update Bank Detector**
```python
# backend/bank_statement_hub/bank_detector.py
self.bank_patterns = {
    BankType.NEW_BANK: {
        'keywords': ['NEW BANK', 'NEWBANK'],
        'account_patterns': [r'Account No\.?\s*\d+'],
        'ifsc_patterns': [r'NEWB\d{7}'],
    }
}
```

### Adding Export Formats

1. **Create Exporter**
```python
# backend/bank_statement_hub/exporters/pdf_exporter.py
from typing import List, Dict, Any
from ..models import TransactionRecord

class PDFExporter:
    def export(self, transactions: List[TransactionRecord], 
              account_info: Dict[str, Any], summary: Dict[str, Any], 
              output_path: str):
        # Implement PDF export logic
        pass
```

2. **Register Exporter**
```python
# backend/bank_statement_hub/core.py
self.exporters = {
    'csv': CSVExporter(),
    'excel': ExcelExporter(),
    'json': JSONExporter(),
    'pdf': PDFExporter(),  # New exporter
}
```

## Frontend Development

### Component Structure
```jsx
// Main App component with tabs
App.js
├── Upload Tab
│   ├── File Upload Area (drag-drop)
│   ├── Feature Cards
│   └── Upload Button
└── Results Tab
    ├── Processing History
    ├── Job Details Viewer
    └── Download Buttons
```

### Adding New Features
```jsx
// Example: Add a new analysis tab
const AnalysisTab = ({ job }) => {
  return (
    <TabsContent value="analysis">
      <Card>
        <CardHeader>
          <CardTitle>Advanced Analysis</CardTitle>
        </CardHeader>
        <CardContent>
          {/* Your analysis components */}
        </CardContent>
      </Card>
    </TabsContent>
  );
};
```

### State Management
- Uses React hooks (useState, useEffect)
- No external state management (Redux/Zustand)
- API calls with axios

## CLI Development

### Adding New Commands
```python
# cli/bsh
@app.command()
def analyze(
    file_path: str = typer.Argument(...),
    detailed: bool = typer.Option(False, "--detailed")
):
    """Analyze bank statement patterns"""
    # Implementation
    pass
```

## Testing

### Backend Tests
```bash
cd backend
python -m pytest tests/
```

### Frontend Tests
```bash
cd frontend
npm test
```

### CLI Tests
```bash
./cli/bsh parse sample_data/sample_sbi.pdf -v
```

## Database Schema

### Jobs Collection
```javascript
{
  _id: ObjectId,
  id: "uuid-string",
  filename: "statement.pdf",
  file_size: 1048576,
  status: "completed", // pending, processing, completed, failed
  created_at: ISODate,
  completed_at: ISODate,
  result: {
    success: boolean,
    bank_type: "sbi",
    total_transactions: 87,
    transactions: [...],
    account_info: {...},
    summary: {...},
    error_message: null,
    processing_time: 0.26
  }
}
```

## Performance Optimization

### Backend
- Use background tasks for file processing
- Implement caching for repeated files
- Add database indexing on job status and dates
- Consider Redis for session management

### Frontend
- Implement virtual scrolling for large transaction tables
- Add pagination for job history
- Use React.memo for expensive components
- Implement service worker for offline capability

### Database
```javascript
// Recommended indexes
db.processing_jobs.createIndex({ "status": 1 })
db.processing_jobs.createIndex({ "created_at": -1 })
db.processing_jobs.createIndex({ "id": 1 }, { unique: true })
```

## Deployment

### Production Environment Variables

**Backend (.env)**
```
MONGO_URL=mongodb://production-host:27017
DB_NAME=bank_statement_hub_prod
CORS_ORIGINS=https://yourdomain.com
LOG_LEVEL=INFO
```

**Frontend (.env.production)**
```
REACT_APP_BACKEND_URL=https://api.yourdomain.com
```

### Docker Production
```bash
# Build and deploy
docker-compose -f docker-compose.prod.yml up --build -d

# Scale services
docker-compose scale backend=3

# Monitor logs
docker-compose logs -f backend
```

## Security Considerations

1. **File Upload Validation**
   - Verify PDF headers
   - Scan for malicious content
   - Limit file sizes

2. **Data Privacy**
   - Implement data retention policies
   - Add user authentication
   - Encrypt sensitive data

3. **API Security**
   - Add rate limiting
   - Implement API keys
   - Use HTTPS in production

## Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/new-feature`
3. Write tests for new functionality
4. Follow code style guidelines
5. Submit pull request with detailed description

## Code Style

### Python (Backend)
- Follow PEP 8
- Use type hints
- Write docstrings for all functions
- Maximum line length: 100 characters

### JavaScript (Frontend)
- Use ES6+ features
- Follow React best practices
- Use meaningful variable names
- Format with Prettier

### Commit Messages
```
type: description

Examples:
feat: add ICICI bank parser
fix: resolve PDF parsing error
docs: update API documentation
test: add unit tests for SBI parser
```