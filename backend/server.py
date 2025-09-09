from fastapi import FastAPI, APIRouter, File, UploadFile, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
import json
import tempfile
import shutil
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

# Import our bank statement processing modules
from bank_statement_hub.core import BankStatementProcessor
from bank_statement_hub.models import ProcessingResult, TransactionRecord, ProcessingStatus

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="Bank Statement Hub", description="Advanced Bank Statement Processing System")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Rich console for enhanced logging
console = Console()

# Define Models
class ProcessingJobCreate(BaseModel):
    filename: str
    file_size: int

class ProcessingJob(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    file_size: int
    status: str = "pending"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: Optional[datetime] = None
    result: Optional[Dict[str, Any]] = None
    error_message: Optional[str] = None

class StatusCheck(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str

# Global processor instance
processor = BankStatementProcessor()

@api_router.get("/")
async def root():
    return {"message": "Bank Statement Hub API - Ready to process your bank statements!"}

@api_router.post("/upload", response_model=ProcessingJob)
async def upload_bank_statement(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...)
):
    """Upload and process a bank statement file"""
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    # Create processing job
    job = ProcessingJob(
        filename=file.filename,
        file_size=len(await file.read())
    )
    await file.seek(0)  # Reset file position
    
    # Save job to database
    await db.processing_jobs.insert_one(job.dict())
    
    # Create temp file for processing
    temp_dir = Path("/tmp") / f"job_{job.id}"
    temp_dir.mkdir(exist_ok=True)
    temp_file = temp_dir / file.filename
    
    # Save uploaded file
    with open(temp_file, "wb") as buffer:
        content = await file.read()
        buffer.write(content)
    
    # Start background processing
    background_tasks.add_task(process_statement_background, job.id, str(temp_file))
    
    return job

@api_router.get("/jobs/{job_id}", response_model=ProcessingJob)
async def get_job_status(job_id: str):
    """Get the status of a processing job"""
    job = await db.processing_jobs.find_one({"id": job_id})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return ProcessingJob(**job)

@api_router.get("/jobs", response_model=List[ProcessingJob])
async def get_all_jobs():
    """Get all processing jobs"""
    jobs = await db.processing_jobs.find().sort("created_at", -1).to_list(100)
    return [ProcessingJob(**job) for job in jobs]

@api_router.get("/download/{job_id}/{format}")
async def download_results(job_id: str, format: str):
    """Download processed results in specified format"""
    if format not in ["csv", "excel", "json"]:
        raise HTTPException(status_code=400, detail="Format must be csv, excel, or json")
    
    job = await db.processing_jobs.find_one({"id": job_id})
    if not job or job["status"] != "completed":
        raise HTTPException(status_code=404, detail="Job not found or not completed")
    
    # Generate file path
    temp_dir = Path("/tmp") / f"job_{job_id}"
    filename = f"bank_statement_processed.{format}"
    file_path = temp_dir / filename
    
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    
    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type="application/octet-stream"
    )

async def process_statement_background(job_id: str, file_path: str):
    """Background task to process bank statement"""
    try:
        # Update job status
        await db.processing_jobs.update_one(
            {"id": job_id},
            {"$set": {"status": "processing"}}
        )
        
        console.log(f"[bold green]Starting processing for job {job_id}[/bold green]")
        
        # Process the statement
        result = processor.process_file(file_path)
        
        if result.success:
            # Update job as completed
            await db.processing_jobs.update_one(
                {"id": job_id},
                {
                    "$set": {
                        "status": "completed",
                        "completed_at": datetime.now(timezone.utc),
                        "result": result.to_dict()
                    }
                }
            )
            console.log(f"[bold green]Job {job_id} completed successfully[/bold green]")
        else:
            # Update job as failed
            await db.processing_jobs.update_one(
                {"id": job_id},
                {
                    "$set": {
                        "status": "failed",
                        "completed_at": datetime.now(timezone.utc),
                        "error_message": result.error_message
                    }
                }
            )
            console.log(f"[bold red]Job {job_id} failed: {result.error_message}[/bold red]")
            
    except Exception as e:
        console.log(f"[bold red]Error processing job {job_id}: {str(e)}[/bold red]")
        await db.processing_jobs.update_one(
            {"id": job_id},
            {
                "$set": {
                    "status": "failed",
                    "completed_at": datetime.now(timezone.utc),
                    "error_message": str(e)
                }
            }
        )

# Legacy status check endpoints
@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.dict()
    status_obj = StatusCheck(**status_dict)
    _ = await db.status_checks.insert_one(status_obj.dict())
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    status_checks = await db.status_checks.find().to_list(1000)
    return [StatusCheck(**status_check) for status_check in status_checks]

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()