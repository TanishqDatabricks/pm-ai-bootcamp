"""
FastAPI Backend for Excuse Email Draft Tool
Integrates with Databricks Model Serving LLM
"""

import os
import json
import logging
from typing import Optional
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Configuration
DATABRICKS_API_TOKEN = os.getenv("DATABRICKS_API_TOKEN", "")
DATABRICKS_ENDPOINT_URL = os.getenv(
    "DATABRICKS_ENDPOINT_URL",
    "https://dbc-32cf6ae7-cf82.staging.cloud.databricks.com/serving-endpoints/databricks-gpt-oss-120b/invocations"
)
PORT = int(os.getenv("PORT", "8000"))
HOST = os.getenv("HOST", "0.0.0.0")

# Initialize FastAPI app
app = FastAPI(
    title="Excuse Email Draft Tool",
    description="Generate creative excuse emails using Databricks LLM",
    version="1.0.0"
)

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Incoming request: {request.method} {request.url.path}")
    response = await call_next(request)
    logger.info(f"Response status: {response.status_code}")
    return response


# Pydantic models
class ExcuseRequest(BaseModel):
    category: str
    tone: str
    seriousness: int
    recipient_name: str
    sender_name: str
    eta_when: str


class ExcuseResponse(BaseModel):
    subject: str
    body: str
    success: bool
    error: Optional[str] = None


# Helper functions
def build_prompt(request: ExcuseRequest) -> str:
    """Build structured prompt for LLM"""
    
    # Seriousness level descriptions
    seriousness_desc = {
        1: "very silly and humorous",
        2: "lighthearted with some humor",
        3: "balanced between casual and professional",
        4: "mostly serious with minimal humor",
        5: "completely serious and professional"
    }
    
    seriousness_text = seriousness_desc.get(request.seriousness, "balanced")
    
    prompt = f"""Generate a {request.tone.lower()} excuse email for the following scenario:

Category: {request.category}
Tone: {request.tone}
Seriousness Level: {request.seriousness}/5 ({seriousness_text})
Recipient: {request.recipient_name}
Sender: {request.sender_name}
ETA/When: {request.eta_when}

Generate a professional email with:
1. A clear, concise subject line
2. An email body with:
   - Greeting addressing {request.recipient_name}
   - A brief apology or acknowledgment
   - A reasonable excuse/explanation
   - Next steps or resolution
   - Professional sign-off from {request.sender_name}

Return your response in JSON format:
{{"subject": "...", "body": "..."}}

Make the excuse creative but believable. Match the tone ({request.tone}) and seriousness level ({request.seriousness}/5).
"""
    
    return prompt


async def call_databricks_llm(prompt: str) -> dict:
    """Call Databricks Model Serving endpoint"""
    
    if not DATABRICKS_API_TOKEN:
        raise ValueError("DATABRICKS_API_TOKEN not configured")
    
    headers = {
        "Authorization": f"Bearer {DATABRICKS_API_TOKEN}",
        "Content-Type": "application/json"
    }
    
    # Try multiple payload formats for compatibility
    payloads = [
        # OpenAI-style format
        {
            "messages": [
                {"role": "system", "content": "You are a helpful assistant that generates professional excuse emails."},
                {"role": "user", "content": prompt}
            ],
            "max_tokens": 500,
            "temperature": 0.7
        },
        # Databricks-style format
        {
            "prompt": prompt,
            "max_tokens": 500,
            "temperature": 0.7
        },
        # Alternative format
        {
            "inputs": {"prompt": prompt},
            "params": {
                "max_tokens": 500,
                "temperature": 0.7
            }
        }
    ]
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        last_error = None
        
        for payload in payloads:
            try:
                logger.info(f"Calling Databricks LLM with payload format: {list(payload.keys())}")
                response = await client.post(
                    DATABRICKS_ENDPOINT_URL,
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    logger.info("LLM call successful")
                    return response.json()
                else:
                    logger.warning(f"LLM call failed with status {response.status_code}: {response.text}")
                    last_error = f"Status {response.status_code}: {response.text}"
                    
            except Exception as e:
                logger.error(f"Error calling LLM with payload format {list(payload.keys())}: {str(e)}")
                last_error = str(e)
                continue
        
        # If all formats fail, raise the last error
        raise HTTPException(
            status_code=500,
            detail=f"Failed to call Databricks LLM: {last_error}"
        )


def parse_llm_response(llm_response: dict) -> dict:
    """Parse LLM response to extract subject and body"""
    
    logger.info(f"Parsing LLM response: {json.dumps(llm_response, indent=2)[:500]}")
    
    # Try multiple response formats
    text_content = None
    
    # OpenAI-style response
    if "choices" in llm_response:
        if len(llm_response["choices"]) > 0:
            choice = llm_response["choices"][0]
            if "message" in choice:
                text_content = choice["message"].get("content", "")
            elif "text" in choice:
                text_content = choice["text"]
    
    # Databricks-style response
    elif "predictions" in llm_response:
        if len(llm_response["predictions"]) > 0:
            text_content = llm_response["predictions"][0]
    
    # Direct response
    elif "response" in llm_response:
        text_content = llm_response["response"]
    
    # Text field
    elif "text" in llm_response:
        text_content = llm_response["text"]
    
    # Output field
    elif "output" in llm_response:
        text_content = llm_response["output"]
    
    if not text_content:
        logger.error(f"Could not extract text from LLM response: {llm_response}")
        raise ValueError("Could not extract text from LLM response")
    
    # Handle complex nested structures from Databricks LLM
    if isinstance(text_content, list):
        logger.info(f"Text content is a list with {len(text_content)} items")
        # Look for the 'text' type in the list
        for item in text_content:
            if isinstance(item, dict) and item.get('type') == 'text':
                text_content = item.get('text', '')
                logger.info(f"Found 'text' type in list: {text_content[:200]}")
                break
        else:
            # If no 'text' type found, try to join all text fields
            extracted_texts = []
            for item in text_content:
                if isinstance(item, dict):
                    if 'text' in item:
                        extracted_texts.append(str(item['text']))
                else:
                    extracted_texts.append(str(item))
            text_content = " ".join(extracted_texts) if extracted_texts else str(text_content)
            logger.info(f"Joined text from list: {text_content[:200]}")
    elif isinstance(text_content, dict):
        # If it's a dict with 'type' and 'text', extract the text
        if text_content.get('type') == 'text' and 'text' in text_content:
            text_content = text_content['text']
            logger.info(f"Extracted text from dict: {text_content[:200]}")
        else:
            text_content = json.dumps(text_content)
    elif not isinstance(text_content, str):
        text_content = str(text_content)
    
    logger.info(f"Final text content: {text_content[:200]}")
    
    # Try to parse JSON from the response
    try:
        # Look for JSON in the response
        json_start = text_content.find("{")
        json_end = text_content.rfind("}") + 1
        
        if json_start >= 0 and json_end > json_start:
            json_str = text_content[json_start:json_end]
            parsed = json.loads(json_str)
            
            if "subject" in parsed and "body" in parsed:
                return parsed
    except json.JSONDecodeError as e:
        logger.warning(f"Failed to parse JSON from LLM response: {e}")
    
    # Fallback: try to extract subject and body manually
    lines = text_content.strip().split("\n")
    subject = ""
    body = ""
    
    for i, line in enumerate(lines):
        line_lower = line.lower().strip()
        if "subject:" in line_lower:
            subject = line.split(":", 1)[1].strip()
        elif subject and not body:
            # Everything after subject is body
            body = "\n".join(lines[i:]).strip()
            break
    
    if not subject:
        # Use first line as subject
        subject = lines[0].strip() if lines else "Excuse Email"
        body = "\n".join(lines[1:]).strip() if len(lines) > 1 else text_content
    
    return {
        "subject": subject,
        "body": body
    }


# API Endpoints
@app.post("/api/generate-excuse", response_model=ExcuseResponse)
async def generate_excuse(request: ExcuseRequest):
    """Generate excuse email using Databricks LLM"""
    
    try:
        logger.info(f"Generating excuse for: {request.category} - {request.tone} (seriousness: {request.seriousness})")
        
        # Build prompt
        prompt = build_prompt(request)
        logger.info(f"Built prompt: {prompt[:200]}...")
        
        # Call LLM
        llm_response = await call_databricks_llm(prompt)
        
        # Parse response
        parsed = parse_llm_response(llm_response)
        
        return ExcuseResponse(
            subject=parsed["subject"],
            body=parsed["body"],
            success=True,
            error=None
        )
        
    except HTTPException as e:
        logger.error(f"HTTP error generating excuse: {e.detail}")
        return ExcuseResponse(
            subject="",
            body="",
            success=False,
            error=str(e.detail)
        )
    except Exception as e:
        logger.error(f"Error generating excuse: {str(e)}", exc_info=True)
        return ExcuseResponse(
            subject="",
            body="",
            success=False,
            error=f"Internal server error: {str(e)}"
        )


@app.get("/health")
@app.get("/healthz")
@app.get("/ready")
@app.get("/ping")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "excuse-gen-app",
        "version": "1.0.0"
    }


@app.get("/metrics")
async def metrics():
    """Prometheus-style metrics endpoint"""
    return {
        "app_up": 1,
        "app_info": {
            "version": "1.0.0",
            "service": "excuse-gen-app"
        }
    }


@app.get("/debug")
async def debug_info():
    """Debug endpoint for environment information"""
    return {
        "environment": {
            "DATABRICKS_ENDPOINT_URL": DATABRICKS_ENDPOINT_URL,
            "DATABRICKS_API_TOKEN_SET": bool(DATABRICKS_API_TOKEN),
            "PORT": PORT,
            "HOST": HOST,
        },
        "paths_checked": [
            str(Path("public/index.html").resolve()),
            str(Path("public/index.html").absolute()),
        ],
        "cwd": os.getcwd(),
    }


@app.get("/", response_class=HTMLResponse)
async def serve_frontend():
    """Serve React frontend"""
    
    # Try multiple path resolutions for different environments
    possible_paths = [
        Path("public/index.html"),
        Path(__file__).parent.parent / "public" / "index.html",
        Path("/app/public/index.html"),
        Path("./public/index.html"),
    ]
    
    for path in possible_paths:
        if path.exists():
            logger.info(f"Serving frontend from: {path}")
            with open(path, "r", encoding="utf-8") as f:
                return HTMLResponse(content=f.read())
    
    logger.error("Frontend file not found in any expected location")
    return HTMLResponse(
        content="<h1>Frontend file not found</h1><p>Please ensure public/index.html exists</p>",
        status_code=404
    )


if __name__ == "__main__":
    import uvicorn
    logger.info(f"Starting server on {HOST}:{PORT}")
    uvicorn.run(app, host=HOST, port=PORT)

