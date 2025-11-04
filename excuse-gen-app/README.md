# Excuse Email Draft Tool

A complete web application that generates creative excuse emails using Databricks Model Serving LLM. Built with FastAPI backend and React frontend, designed to work seamlessly both locally and when deployed to Databricks Apps.

## Features

- 🎭 **Multiple Categories**: Running Late, Missed Meeting, Deadline, WFH/OOO, Social, Travel
- 🎨 **Three Tones**: Sincere, Playful, Corporate
- ⚖️ **Adjustable Seriousness**: 1 (Very Silly) to 5 (Very Serious)
- 📧 **Professional Email Format**: Subject line + structured body with greeting, excuse, resolution, and sign-off
- 📋 **Copy to Clipboard**: One-click copy functionality
- 🎯 **Modern UI**: Clean, responsive design with Tailwind CSS
- 🔄 **Real-time Generation**: Powered by Databricks LLM

## Project Structure

```
excuse-gen-app/
├── app.yaml                    # Databricks Apps configuration
├── requirements.txt            # Python dependencies
├── src/
│   └── app.py                 # FastAPI backend entry point
├── public/
│   └── index.html             # Single-page React + Tailwind CSS frontend
├── README.md                   # This file
└── .gitignore                 # Git ignore rules
```

## Prerequisites

### For Local Development:
- Python 3.8+
- Databricks Personal Access Token
- Access to Databricks Model Serving endpoint

### For Databricks Apps Deployment:
- Databricks workspace with Apps enabled
- App secret configured with key `databricks_token`
- Databricks CLI installed and configured

## Local Development Setup

### 1. Create Virtual Environment and Install Dependencies

```bash
cd excuse-gen-app

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On macOS/Linux
# or on Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

> **Note**: A virtual environment isolates your Python dependencies and is required on modern Python installations (Python 3.11+).

### 2. Configure Environment

Create a `.env` file in the project root:

```bash
DATABRICKS_API_TOKEN=your_databricks_personal_access_token
DATABRICKS_ENDPOINT_URL=https://dbc-32cf6ae7-cf82.staging.cloud.databricks.com/serving-endpoints/databricks-gpt-oss-120b/invocations
PORT=8000
HOST=0.0.0.0
```

Replace `your_databricks_personal_access_token` with your actual Databricks PAT.

### 3. Run the Application

```bash
# Make sure virtual environment is activated
source venv/bin/activate  # If not already activated

# Start the server
python -m uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload
```

Or use the convenience script (automatically activates venv):

```bash
./run.sh
```

### 4. Access the Application

Open your browser and navigate to:
```
http://localhost:8000
```

## Databricks Apps Deployment

### 1. Configure App Secret

In your Databricks workspace, create an App secret:

```bash
databricks secrets create-scope excuse-gen-app
databricks secrets put-secret excuse-gen-app databricks_token
```

### 2. Deploy the Application

```bash
databricks apps deploy excuse-gen-app --source-code-path /path/to/excuse-gen-app
```

### 3. Access Your Deployed App

The Databricks CLI will provide you with the URL to access your deployed application.

## API Documentation

### Generate Excuse Email

**Endpoint:** `POST /api/generate-excuse`

**Request Body:**
```json
{
  "category": "Running Late",
  "tone": "Playful",
  "seriousness": 3,
  "recipient_name": "Alex",
  "sender_name": "Mona",
  "eta_when": "15 minutes"
}
```

**Response:**
```json
{
  "subject": "Running Late - ETA 15 minutes",
  "body": "Dear Alex,\n\nI wanted to let you know...\n\nBest regards,\nMona",
  "success": true,
  "error": null
}
```

### Health Check Endpoints

- `GET /health` - Basic health check
- `GET /healthz` - Kubernetes-style health check
- `GET /ready` - Readiness probe
- `GET /ping` - Simple ping endpoint

### Debug Endpoints

- `GET /debug` - Environment and configuration information
- `GET /metrics` - Prometheus-style metrics

## UI Components

### Form Card (Left Panel)
- **Category Dropdown**: Select the type of excuse
- **Tone Dropdown**: Choose the email tone
- **Seriousness Slider**: Adjust from silly to serious (1-5)
- **Recipient Name**: Enter the email recipient
- **Sender Name**: Enter your name
- **ETA/When**: Specify timing or duration
- **Buttons**: Generate (primary) and Clear (secondary)

### Output Card (Right Panel)
- **Placeholder State**: "Your excuse email will appear here…"
- **Loading State**: Spinner with "Crafting your excuse..." message
- **Error State**: Red alert box with error details
- **Success State**: Subject line (bold) + formatted email body
- **Copy Button**: Copy entire email to clipboard

## Architecture

### Backend (FastAPI)
- **Framework**: FastAPI with async support
- **CORS**: Configured for React frontend
- **LLM Integration**: Databricks Model Serving via httpx
- **Logging**: Comprehensive request/response logging
- **Error Handling**: Graceful error handling with user-friendly messages
- **Static Serving**: Multiple path resolution strategies for different environments

### Frontend (React + Tailwind CSS)
- **No Build Process**: Single-file HTML with CDN imports
- **React 18**: Modern React with hooks
- **Tailwind CSS**: Utility-first CSS framework
- **State Management**: React useState hooks
- **API Integration**: Fetch API for backend communication
- **Responsive Design**: Mobile-first approach

### LLM Integration
- **Multiple Format Support**: OpenAI-style and Databricks-style payloads
- **Robust Parsing**: Multiple fallback strategies for response parsing
- **Prompt Engineering**: Structured prompts with context and formatting instructions
- **Error Recovery**: Graceful handling of LLM failures

## Configuration

### Environment Variables

| Variable | Description | Default | Required |
|----------|-------------|---------|----------|
| `DATABRICKS_API_TOKEN` | Databricks Personal Access Token | - | Yes |
| `DATABRICKS_ENDPOINT_URL` | Model Serving endpoint URL | (provided) | Yes |
| `PORT` | Server port | 8000 | No |
| `HOST` | Server host | 0.0.0.0 | No |

### app.yaml Configuration

The `app.yaml` file configures the Databricks Apps deployment:

- **Command**: Starts uvicorn server on port 8000
- **Environment Variables**: Configured via `valueFrom` for secrets
- **Port**: 8000 (required by Databricks Apps)
- **Host**: 0.0.0.0 for container compatibility

## Troubleshooting

### Issue: "pip: command not found" or "externally-managed-environment"
**Solution**: 
- Modern Python installations (especially via Homebrew on macOS) require virtual environments
- The setup script automatically creates and uses a virtual environment
- Run `./setup.sh` to set everything up properly
- Manual setup:
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  pip install -r requirements.txt
  ```

### Issue: "Frontend file not found"
**Solution**: Ensure `public/index.html` exists in the correct location relative to `src/app.py`

### Issue: "DATABRICKS_API_TOKEN not configured"
**Solution**: 
- Local: Check your `.env` file
- Databricks Apps: Verify the `databricks_token` secret is configured

### Issue: "Failed to call Databricks LLM"
**Solution**: 
- Verify your API token has access to the Model Serving endpoint
- Check the endpoint URL is correct
- Review logs for detailed error messages

### Issue: CORS errors in browser
**Solution**: Ensure the FastAPI CORS middleware is configured (already included in `src/app.py`)

### Issue: Port 8080 vs 8000
**Solution**: Databricks Apps requires port 8000. Always use 8000, not 8080.

## Development Tips

### Local Testing
```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload

# Check health
curl http://localhost:8000/health

# Test API
curl -X POST http://localhost:8000/api/generate-excuse \
  -H "Content-Type: application/json" \
  -d '{
    "category": "Running Late",
    "tone": "Sincere",
    "seriousness": 3,
    "recipient_name": "Alex",
    "sender_name": "Mona",
    "eta_when": "15 minutes"
  }'
```

### Debugging
- Check `/debug` endpoint for environment information
- Review server logs for request/response details
- Use browser DevTools Network tab for API call inspection

## Security Considerations

- Never commit `.env` files to version control
- Use Databricks App secrets (`valueFrom`) for production tokens
- CORS is configured for all origins - restrict in production if needed
- All sensitive data is passed via environment variables

## Performance

- **Async Operations**: FastAPI with async/await for concurrent requests
- **Efficient LLM Calls**: 30-second timeout with httpx
- **Minimal Frontend**: No build process, CDN-based dependencies
- **Caching**: Consider implementing caching for repeated requests (future enhancement)

## License

This project is provided as-is for educational and demonstration purposes.

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review server logs (`/debug` endpoint)
3. Verify Databricks Model Serving endpoint accessibility
4. Ensure all environment variables are correctly configured

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- UI powered by [React](https://react.dev/) and [Tailwind CSS](https://tailwindcss.com/)
- LLM powered by [Databricks Model Serving](https://docs.databricks.com/machine-learning/model-serving/index.html)

