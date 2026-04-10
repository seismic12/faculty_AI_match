# Quick Reference Guide

## 🚀 Common Commands

### Setup
```powershell
# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run setup script
python setup.py

# Validate configuration
python -c "from config import config; config.validate(); config.print_config()"
```

### Running the Pipeline

```powershell
# POC test (recommended first)
python main.py --poc --companies 5 --faculty 3

# Full production run
python main.py --full

# Custom batch size
python main.py --companies 100 --faculty 50
```

### Testing & Debugging

```powershell
# Test Fabric connection
python scripts\test_connection.py

# Debug in VS Code
# Press F5 and select "Debug POC"

# Run specific task
# Ctrl+Shift+P > "Tasks: Run Task" > Select task
```

### Development

```powershell
# Format code
black . --line-length 100

# Lint code
flake8 . --max-line-length 100

# Run tests
pytest
```

## 📁 Key Files

| File | Purpose |
|------|---------|
| `config.py` | Configuration settings |
| `src/fabric_connection.py` | Database connector |
| `.env` | Environment variables (secret) |
| `requirements.txt` | Python dependencies |
| `README.md` | Full documentation |

## 🔧 VS Code Features

### Tasks (Ctrl+Shift+P > "Tasks: Run Task")
- **Run POC Test** - Quick test with small dataset
- **Run Full Pipeline** - Production run
- **Cache Fabric Data** - Pre-fetch data
- **Upload Results to Fabric** - Push results to warehouse
- **Validate Configuration** - Check settings
- **Install Dependencies** - Install requirements.txt

### Debug Configurations (F5)
- **Debug POC** - Debug small test
- **Debug Full Pipeline** - Debug production run
- **Debug Current File** - Debug active file
- **Test Fabric Connection** - Test database

## 🐛 Quick Troubleshooting

### "Module not found"
```powershell
# Activate virtual environment
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt
```

### "ODBC Driver not found"
- Download "ODBC Driver 18 for SQL Server" from Microsoft
- Check installed drivers: `python -c "import pyodbc; print(pyodbc.drivers())"`

### "Fabric connection failed"
1. Check `.env` has correct FABRIC_SERVER and FABRIC_DATABASE
2. Ensure you have workspace access
3. Run: `python scripts\test_connection.py`

### "Bedrock API error"
1. Check BEDROCK_API_KEY in `.env`
2. Verify AWS region supports Claude
3. Check account quotas

## 📊 Output Files

| Location | Contents |
|----------|----------|
| `output/*.csv` | Match results (CSV format) |
| `output/*.xlsx` | Match results (Excel format) |
| `cache/*.json` | Cached company profiles |
| Fabric tables | Results uploaded to warehouse |

## 🔐 Environment Variables

| Variable | Example | Required |
|----------|---------|----------|
| `BEDROCK_API_KEY` | `sk-xxxxx` | ✅ |
| `AWS_REGION` | `us-east-1` | ✅ |
| `FABRIC_SERVER` | `workspace.datawarehouse.fabric.microsoft.com` | ✅ |
| `FABRIC_DATABASE` | `warehouse-name` | ✅ |
| `RATE_LIMIT_DELAY` | `2` | Optional (default: 2) |
| `BATCH_SIZE` | `10` | Optional (default: 10) |
| `ENV` | `development` | Optional |
| `DEBUG` | `True` | Optional |

## 🎯 Scoring Tiers

| Score | Tier | Action |
|-------|------|--------|
| 85-100 | Hot Lead | Immediate outreach |
| 70-84 | Priority | Strong alignment, pursue |
| 50-69 | Medium | Good fit, consider |
| 0-49 | Low | Weak alignment |

## 🔄 Typical Workflow

1. **Initial Setup**
   ```powershell
   python setup.py
   # Edit .env
   python scripts\test_connection.py
   ```

2. **POC Test**
   ```powershell
   python main.py --poc --companies 5 --faculty 3
   ```

3. **Review Results**
   - Check `output/faculty_company_matches_poc.csv`
   - Validate scores and reasoning

4. **Production Run**
   ```powershell
   python main.py --full
   ```

5. **Upload to Fabric**
   ```powershell
   python scripts\upload_results.py
   ```

## 📞 Support

- Configuration issues: Check `README.md` troubleshooting
- Code issues: Run in debug mode (F5)
- Connection issues: Run `scripts\test_connection.py`
- Emergency: Contact data engineering team
