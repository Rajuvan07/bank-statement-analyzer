# 🚀 Quick Start Guide

## One-Click Setup for VS Code

### Step 1: Import into VS Code
1. Download and extract the `bank-statement-hub.zip`
2. Open VS Code
3. File → Open Workspace from File → Select `bank-statement-hub.code-workspace`
4. Install recommended extensions when prompted

### Step 2: One-Click Run
**Option A: Use VS Code Tasks (Recommended)**
1. Press `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type "Tasks: Run Task"
3. Select "Setup Project" (first time only)
4. Then select "Start All Services"

**Option B: Terminal Commands**
```bash
# Setup (first time only)
./setup.sh

# Run the application
./run.sh
```

**Option C: Docker (Easiest)**
```bash
docker-compose up --build
```

### Step 3: Access the Application
- **Web Interface**: http://localhost:3000
- **API Documentation**: http://localhost:8001/docs
- **CLI**: `./cli/bsh parse sample_data/sample_sbi.pdf`

## VS Code Features

### Built-in Tasks
- **Ctrl+Shift+P** → "Tasks: Run Task"
  - Setup Project
  - Start All Services  
  - Start Backend Only
  - Start Frontend Only
  - Test CLI
  - Docker Build & Run

### Debug Configurations
- **F5** → Select "Debug Backend" or "Debug CLI"
- Set breakpoints in Python code
- Step through bank statement processing logic

### Recommended Extensions (Auto-installed)
- Python support with Black formatting
- Tailwind CSS IntelliSense
- Prettier code formatting
- ESLint for JavaScript
- Path IntelliSense

## Project Structure in VS Code

```
📁 Backend/          # FastAPI server & processing
📁 Frontend/         # React web interface  
📁 CLI/              # Command line tool
📁 Documentation/    # API docs & guides
📁 Root/             # Config files & scripts
```

## Testing Your Setup

### 1. Test Web Interface
1. Go to http://localhost:3000
2. Upload `sample_data/sample_sbi.pdf`
3. Check processing results
4. Download CSV/Excel/JSON

### 2. Test CLI
```bash
./cli/bsh parse sample_data/sample_sbi.pdf -v
```

### 3. Test API
```bash
curl http://localhost:8001/api/
```

## Troubleshooting

### Common Issues

**"MongoDB not found"**
```bash
# Install MongoDB Community Edition
# Or use Docker: docker-compose up mongodb
```

**"Python dependencies failed"**
```bash
cd backend
python -m pip install --upgrade pip
pip install -r requirements.txt
```

**"Node.js modules failed"**
```bash
cd frontend  
rm -rf node_modules package-lock.json
npm install
```

**"Permission denied on scripts"**
```bash
chmod +x setup.sh run.sh cli/bsh
```

### VS Code Specific

**Python interpreter not found**
1. Ctrl+Shift+P → "Python: Select Interpreter"
2. Choose the interpreter in `backend/venv/bin/python`

**Tasks not appearing**
1. Reload VS Code workspace
2. Ensure `bank-statement-hub.code-workspace` is opened

## Next Steps

1. **Explore the Code**: Check out the modular architecture
2. **Add New Banks**: Follow `docs/DEVELOPMENT.md`
3. **Customize UI**: Modify React components in `frontend/src/`
4. **Scale with Docker**: Use `docker-compose.yml` for production

## Success Indicators

✅ **Setup Complete When:**
- Web interface loads at http://localhost:3000
- API docs accessible at http://localhost:8001/docs
- CLI processes sample file successfully
- All VS Code tasks run without errors

✅ **Processing Working When:**
- Sample SBI.pdf shows 87 transactions
- Account: 00000011091850256 detected
- Financial summary: ₹13,272,313 total credits
- All export formats (CSV/Excel/JSON) download successfully

---

**🎉 You're ready to process bank statements with professional-grade accuracy!**

For detailed documentation, see `docs/` folder.
For development guide, see `docs/DEVELOPMENT.md`.