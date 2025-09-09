# Bank Statement Hub API Documentation

## Base URL
```
http://localhost:8001/api
```

## Endpoints

### 1. Health Check
**GET /** 
```bash
curl http://localhost:8001/api/
```
**Response:**
```json
{
  "message": "Bank Statement Hub API - Ready to process your bank statements!"
}
```

### 2. Upload Bank Statement
**POST /upload**

Upload a PDF bank statement for processing.

```bash
curl -X POST http://localhost:8001/api/upload \
  -F "file=@statement.pdf"
```

**Response:**
```json
{
  "id": "uuid-job-id",
  "filename": "statement.pdf",
  "file_size": 1048576,
  "status": "pending",
  "created_at": "2025-09-08T16:43:56.123Z"
}
```

### 3. Get All Jobs
**GET /jobs**

Retrieve all processing jobs.

```bash
curl http://localhost:8001/api/jobs
```

**Response:**
```json
[
  {
    "id": "uuid-job-id",
    "filename": "statement.pdf",
    "status": "completed",
    "created_at": "2025-09-08T16:43:56.123Z",
    "completed_at": "2025-09-08T16:43:57.456Z",
    "result": {
      "success": true,
      "bank_type": "sbi",
      "total_transactions": 87,
      "account_info": {...},
      "summary": {...}
    }
  }
]
```

### 4. Get Job Status
**GET /jobs/{job_id}**

Get details of a specific processing job.

```bash
curl http://localhost:8001/api/jobs/uuid-job-id
```

**Response:**
```json
{
  "id": "uuid-job-id",
  "filename": "statement.pdf",
  "status": "completed",
  "result": {
    "success": true,
    "bank_type": "sbi",
    "total_transactions": 87,
    "transactions": [...],
    "account_info": {
      "account_number": "00000011091850256",
      "account_holder": "Mr. ASHOK KUMAR PRADHAN",
      "branch": "CHAKRADHARPUR"
    },
    "summary": {
      "total_credits": 13272313.00,
      "total_debits": 0.00,
      "net_amount": 13272313.00,
      "transaction_count": 87
    }
  }
}
```

### 5. Download Results
**GET /download/{job_id}/{format}**

Download processed results in specified format.

Supported formats: `csv`, `excel`, `json`

```bash
# Download CSV
curl -O http://localhost:8001/api/download/uuid-job-id/csv

# Download Excel
curl -O http://localhost:8001/api/download/uuid-job-id/excel

# Download JSON
curl -O http://localhost:8001/api/download/uuid-job-id/json
```

## Data Models

### Transaction Record
```json
{
  "date": "2021-04-02",
  "description": "TO CLEARING CAB RAJESH SHARMA",
  "amount": 706088.0,
  "balance": 706088.0,
  "currency": "INR",
  "txn_type": "credit",
  "category": "other",
  "reference_number": "706088",
  "account_number": "00000011091850256",
  "bank_code": "SBIN",
  "source_file": "statement.pdf"
}
```

### Job Status Values
- `pending` - Job created, waiting to process
- `processing` - Currently processing the statement
- `completed` - Processing finished successfully
- `failed` - Processing failed with error

### Bank Types
- `sbi` - State Bank of India
- `hdfc` - HDFC Bank
- `icici` - ICICI Bank
- `axis` - Axis Bank
- `generic` - Unknown bank (generic parser)

### Transaction Categories
- `salary` - Salary credits
- `business_income` - Business income
- `interest` - Interest credits
- `transfer` - Money transfers (IMPS, NEFT, RTGS)
- `atm_withdrawal` - ATM cash withdrawals
- `fees` - Bank fees and charges
- `other` - Uncategorized transactions

## Error Handling

### Error Response Format
```json
{
  "detail": "Error message description"
}
```

### Common HTTP Status Codes
- `200` - Success
- `400` - Bad Request (invalid file type, etc.)
- `404` - Not Found (job not found)
- `422` - Validation Error
- `500` - Internal Server Error

## Rate Limits
- No rate limits currently implemented
- Recommended: Max 10 concurrent uploads per client

## File Constraints
- **Format:** PDF only
- **Size:** Maximum 100MB
- **Pages:** No limit (tested with 500+ page statements)
- **Language:** English text preferred

## Processing Time
- **Small files** (< 10 pages): ~0.1-0.3 seconds
- **Medium files** (10-50 pages): ~0.3-1.0 seconds  
- **Large files** (50+ pages): ~1-5 seconds

## WebSocket Updates (Future)
Currently polling is used for status updates. WebSocket support planned for real-time updates.