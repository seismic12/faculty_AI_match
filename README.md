# Faculty-Company Alignment Engine

AI-powered matching system that connects university faculty researchers with industry partners based on expertise alignment.

## 🎯 Overview

This system analyzes faculty research profiles and company business profiles to generate intelligent match scores (0-100) and recommendations for potential partnerships using Claude AI via AWS Bedrock.

### Key Features
- **AI-Powered Analysis**: Uses Claude 3.5 Sonnet for intelligent matching
- **Enterprise Data Integration**: Connects to Microsoft Fabric SQL Endpoint
- **Smart Caching**: Avoids redundant AI calls for company profiles
- **Batch Processing**: Handles large datasets efficiently
- **Rate Limiting**: Respects API quotas automatically
- **Multi-Format Output**: CSV, Excel, and direct Fabric table writes

## 🏗️ Architecture

```
┌─────────────────┐
│  Fabric Tables  │
│  - Faculty      │
│  - Companies    │
└────────┬────────┘
         │
         ▼
┌─────────────────┐     ┌──────────────┐
│  Python Engine  │────▶│ AWS Bedrock  │
│  - Data Extract │     │ (Claude AI)  │
│  - AI Matching  │◀────│              │
└────────┬────────┘     └──────────────┘
         │
         ▼
┌─────────────────┐
│    Results      │
│  - Local CSV    │
│  - Fabric Table │
└─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- ODBC Driver 18 for SQL Server
- AWS Bedrock access
- Microsoft Fabric workspace access

### Installation

1. **Clone and Setup Environment**
```powershell
# Create virtual environment
python -m venv venv

# Activate it (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt
```

2. **Configure Environment**
```powershell
# Copy example environment file
cp .env.example .env

# Edit .env with your credentials
notepad .env
```

Required settings in `.env`:
```ini
BEDROCK_API_KEY=your_key_here
AWS_REGION=us-east-1
FABRIC_SERVER=your-workspace.datawarehouse.fabric.microsoft.com
FABRIC_DATABASE=your-warehouse-name
```

3. **Validate Configuration**
```powershell
python -c "from config import config; config.validate(); config.print_config()"
```

### First Run (POC Test)

Test with a small dataset:
```powershell
python main.py --poc --companies 5 --faculty 3
```

This will:
- Load 5 companies and 3 faculty members
- Generate AI profiles and match scores
- Save results to `output/faculty_company_matches_poc.csv`

## 📁 Project Structure

```
faculty_AI_match/
├── .vscode/              # VS Code configuration
│   ├── tasks.json        # Task definitions
│   ├── launch.json       # Debug configurations
│   └── settings.json     # Editor settings
├── src/                  # Source code
│   ├── fabric_connection.py  # Fabric SQL connector
│   └── __init__.py
├── scripts/              # Utility scripts
│   └── __init__.py
├── data/                 # Local data files (gitignored)
├── cache/                # AI response cache (gitignored)
├── output/               # Results output (gitignored)
├── config.py             # Configuration management
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
├── .gitignore           # Git ignore rules
└── README.md            # This file
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `BEDROCK_API_KEY` | AWS Bedrock API key | *required* |
| `AWS_REGION` | AWS region | `us-east-1` |
| `FABRIC_SERVER` | Fabric SQL endpoint | *required* |
| `FABRIC_DATABASE` | Fabric database name | *required* |
| `RATE_LIMIT_DELAY` | Seconds between API calls | `2` |
| `BATCH_SIZE` | Records per batch | `10` |
| `ENV` | Environment mode | `development` |
| `DEBUG` | Enable debug logging | `True` |

### Scoring Thresholds

Defined in `config.py`:
- **Hot Lead**: 85-100 (Immediate partnership potential)
- **Priority**: 70-84 (Strong alignment, pursue)
- **Medium**: 50-69 (Good fit, consider)
- **Low**: 0-49 (Weak alignment)

## 💻 Usage

### Running Tasks (via VS Code)

Press `Ctrl+Shift+P` and type "Run Task":

1. **Run POC Test** - Small dataset test
2. **Run Full Pipeline** - Process all records
3. **Cache Fabric Data** - Pre-fetch data locally
4. **Upload Results to Fabric** - Push results to warehouse
5. **Validate Configuration** - Check settings

### Debugging (via VS Code)

Press `F5` or go to Run & Debug:

1. **Debug POC** - Debug small test run
2. **Debug Full Pipeline** - Debug full processing
3. **Debug Current File** - Debug active Python file
4. **Test Fabric Connection** - Verify database access

### Command Line

```powershell
# POC test (recommended first run)
python main.py --poc --companies 5 --faculty 3

# Full production run
python main.py --full

# Custom batch
python main.py --companies 100 --faculty 50

# Validate config
python -c "from config import config; config.validate()"
```

## 📊 Data Flow

### Input Tables (Fabric)

**Faculty Table** (`lh_silver.40core_faculty_catalog`):
- Faculty ID, Name
- Research areas, expertise
- Publications, interests

**Company Table** (source varies):
- Company name, industry
- Business description
- Products/services

### Output Tables

**Company Profiles** (`lh_silver.company_profiles`):
- AI-generated detailed profiles
- Technology focus areas
- Partnership opportunities

**Match Results** (`lh_silver.40_core_faculty_company_alignment`):
- Faculty-Company pairs
- Alignment score (0-100)
- Match reasoning
- Priority tier

## 🛠️ Development

### Code Style
```powershell
# Format code
black . --line-length 100

# Lint
flake8 . --max-line-length 100
```

### Testing
```powershell
# Run tests
pytest

# Run with coverage
pytest --cov=src
```

### Adding New Features

1. Update source files in `src/`
2. Add tests if applicable
3. Update configuration in `config.py` if needed
4. Document in this README

## 🐛 Troubleshooting

### ODBC Driver Issues
```powershell
# Check installed drivers
python -c "import pyodbc; print(pyodbc.drivers())"

# Should see: 'ODBC Driver 18 for SQL Server'
# If missing, download from Microsoft
```

### Fabric Connection Fails
1. Verify server name in `.env` (should end in `.datawarehouse.fabric.microsoft.com`)
2. Check you have Viewer/Contributor access to workspace
3. Try `ActiveDirectoryInteractive` authentication
4. Ensure you're signed into Microsoft account in browser

### AWS Bedrock Errors
- Check `BEDROCK_API_KEY` is set correctly
- Verify region supports Claude models
- Check account quotas/limits

### Import Errors
```powershell
# Ensure virtual environment is active
.\venv\Scripts\Activate.ps1

# Reinstall dependencies
pip install -r requirements.txt --upgrade
```

## 📝 Best Practices

1. **Always run POC first** before full pipeline
2. **Check cache** before reprocessing companies
3. **Monitor rate limits** - adjust `RATE_LIMIT_DELAY` if throttled
4. **Backup results** - output files are gitignored
5. **Use DEBUG mode** for development
6. **Version control** - commit before major runs

## 🔐 Security

- **Never commit `.env`** - contains secrets
- **API keys** - rotate regularly
- **Fabric credentials** - use service accounts for production
- **Data access** - follow organizational data policies

## 📈 Performance Tips

- Use **caching** for company profiles (90-day default)
- Adjust **batch size** based on available memory
- Run **off-peak** for large datasets
- Consider **parallel processing** for production scale

## 🤝 Contributing

1. Create feature branch
2. Make changes
3. Test with POC
4. Update documentation
5. Submit for review

## 📄 License

Internal use only - [Organization Name]

## 🆘 Support

- **Technical Issues**: Contact Data Engineering team
- **Access Issues**: Contact IT/Admin
- **AI/Model Issues**: Contact ML Engineering team

---

**Version**: 1.0.0  
**Last Updated**: November 2025  
**Maintained by**: [Your Team Name]
