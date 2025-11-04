# Quick Start Guide

Get the Excuse Email Draft Tool up and running in under 5 minutes!

> **Note for macOS users**: Use `pip3` instead of `pip` throughout this guide. The automated setup script handles this automatically.

## 🚀 Quick Local Setup

### Option 1: Automated Setup (Recommended)

```bash
# 1. Navigate to the project directory
cd excuse-gen-app

# 2. Run the setup script
./setup.sh

# 3. Edit the .env file with your credentials
# Open .env and replace 'your_databricks_personal_access_token' with your actual token
nano .env  # or use your preferred editor

# 4. Start the application
./run.sh
```

### Option 2: Manual Setup

```bash
# 1. Navigate to the project directory
cd excuse-gen-app

# 2. Create a virtual environment
python3 -m venv venv

# 3. Activate the virtual environment
source venv/bin/activate  # On macOS/Linux
# or on Windows: venv\Scripts\activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Create .env file
cp .env.example .env

# 6. Edit .env with your Databricks credentials
# Replace 'your_databricks_personal_access_token' with your actual token

# 7. Start the server
python -m uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload
```

### 5. Open Your Browser

Navigate to: **http://localhost:8000**

## 🎯 Quick Test

Once the app is running:

1. **Fill in the form**:
   - Category: Running Late
   - Tone: Playful
   - Seriousness: 3
   - Recipient Name: Alex
   - Sender Name: Mona
   - ETA/When: 15 minutes

2. **Click "Generate"**

3. **Copy the result** to your clipboard

That's it! You've just generated your first excuse email! 🎉

## 🔑 Getting Your Databricks Token

If you don't have a Databricks Personal Access Token yet:

1. Log into your Databricks workspace
2. Click your username in the top right corner
3. Select "User Settings"
4. Go to "Access Tokens" tab
5. Click "Generate New Token"
6. Copy the token and paste it into your `.env` file

## 🐛 Troubleshooting

### "Module not found" error
```bash
# Make sure you're in the virtual environment
source venv/bin/activate  # On macOS/Linux

# Reinstall dependencies
pip install -r requirements.txt
```

### "DATABRICKS_API_TOKEN not configured"
- Make sure you've created the `.env` file
- Verify your token is correct (no extra spaces or quotes)

### Port 8000 already in use
```bash
# Find and kill the process using port 8000
lsof -ti:8000 | xargs kill -9

# Or use a different port
python -m uvicorn src.app:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend shows "Network error"
- Verify the backend is running on http://localhost:8000
- Check browser console for detailed error messages
- Ensure CORS is not blocking requests (should be configured by default)

## 📱 Databricks Apps Deployment

### Quick Deploy

```bash
# 1. Ensure you have Databricks CLI installed
pip3 install databricks-cli  # Use pip3 on macOS

# 2. Configure the CLI (if not already done)
databricks configure --token

# 3. Create the secret for your token
databricks secrets create-scope excuse-gen-app
databricks secrets put-secret excuse-gen-app databricks_token

# 4. Deploy the app
databricks apps deploy excuse-gen-app --source-code-path ./
```

### Verify Deployment

After deployment, the CLI will provide you with a URL. Open it in your browser to access your deployed app!

## 📚 Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Customize the UI in `public/index.html`
- Modify the LLM prompts in `src/app.py`
- Add more categories or tones to the frontend
- Implement response caching for better performance

## 💡 Tips

- The seriousness slider affects how silly or serious the excuse is
- Playful tone works great for casual situations
- Corporate tone is perfect for professional contexts
- Try different combinations to see what works best!

## 🆘 Need Help?

- Check the [README.md](README.md) for comprehensive documentation
- Review server logs for detailed error messages
- Visit `/debug` endpoint to see environment configuration
- Check `/health` endpoint to verify the server is running

---

**Happy excuse crafting!** 🎭✉️

