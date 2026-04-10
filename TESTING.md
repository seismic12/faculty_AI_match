# 🧪 Testing Your Setup

This guide will help you test both the Fabric SQL connection and AWS Bedrock AI connection.

## ⚠️ Prerequisites First

Before testing, you need:

### 1. Python Installation
You need Python 3.10+ installed. Check your installation:

```powershell
# Try these commands to find Python:
python --version
py --version
python3 --version

# Or check installed programs:
Get-Command python* | Select-Object Name, Source
```

**If Python is not installed:**
1. Download from https://www.python.org/downloads/
2. Install Python 3.10 or newer
3. ✅ Check "Add Python to PATH" during installation
4. Restart your terminal after installation

**Disable Windows Store Python stub** (if needed):
1. Open Settings → Apps → Advanced app settings → App execution aliases
2. Turn OFF "python.exe" and "python3.exe"

### 2. Create Virtual Environment
```powershell
# Create virtual environment
python -m venv venv

# Activate it (PowerShell)
.\venv\Scripts\Activate.ps1

# You should see (venv) in your prompt
```

### 3. Install Dependencies
```powershell
# Make sure venv is activated first!
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Edit the `.env` file with your actual credentials:

```ini
# AWS Bedrock - REQUIRED
BEDROCK_API_KEY=your_actual_aws_access_key:your_secret_key
AWS_REGION=us-east-1

# Microsoft Fabric - REQUIRED
FABRIC_SERVER=your-workspace.datawarehouse.fabric.microsoft.com
FABRIC_DATABASE=your-warehouse-name

# Tables (optional - defaults provided)
FACULTY_TABLE=lh_silver.40core_faculty_catalog
COMPANY_PROFILES_TABLE=lh_silver.company_profiles
MATCH_RESULTS_TABLE=lh_silver.40_core_faculty_company_alignment
```

---

## 🧪 Test #1: Configuration Validation

First, verify your configuration is loaded correctly:

```powershell
# Activate venv if not already
.\venv\Scripts\Activate.ps1

# Test config
python -c "from config import config; config.validate(); config.print_config()"
```

**Expected output:**
```
============================================================
CONFIGURATION
============================================================
Environment: development
Debug Mode: True
Bedrock API Key: ✅ Set
Fabric Server: your-workspace.datawarehouse.fabric.microsoft.com
Fabric Database: your-warehouse-name
Rate Limit: 2s between requests
Batch Size: 5
Cache Expiry: 90 days
============================================================
```

**If you see errors:**
- ❌ "BEDROCK_API_KEY is required" → Edit `.env` and add your AWS credentials
- ❌ "FABRIC_SERVER is required" → Edit `.env` and add your Fabric server URL
- ❌ "No module named 'dotenv'" → Run `pip install -r requirements.txt`

---

## 🧪 Test #2: AWS Bedrock Connection

Test the AI connection:

```powershell
python scripts\test_bedrock.py
```

**What this tests:**
1. ✅ Bedrock client creation
2. ✅ Simple "Hello" test with Claude
3. ✅ Realistic faculty-company matching prompt
4. ✅ Token usage tracking

**Expected output:**
```
============================================================
AWS BEDROCK CONNECTION TEST
============================================================

✅ Configuration loaded
   Region: us-east-1
   Model: us.anthropic.claude-3-5-sonnet-20241022-v2:0
   API Key: ***XXXX

============================================================
CREATING BEDROCK CLIENT
============================================================
✅ Bedrock client created

============================================================
TESTING CLAUDE API CALL
============================================================

Test prompt: Say 'Hello from Claude!' and nothing else.
Sending request...

✅ API call successful!

Claude's response:
   Hello from Claude!

Token usage:
   Input tokens: 15
   Output tokens: 6

[... more tests ...]

============================================================
✅ ALL BEDROCK TESTS PASSED
============================================================

✨ Your AI connection is working!
   Ready to process faculty-company matches
```

**Common Errors:**

### Error: `UnrecognizedClientException`
```
❌ AWS Error: UnrecognizedClientException
   The security token included in the request is invalid
```
**Fix:** Check your `BEDROCK_API_KEY` in `.env`. Format should be:
```
BEDROCK_API_KEY=AKIAIOSFODNN7EXAMPLE:wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
```

### Error: `AccessDeniedException`
```
❌ AWS Error: AccessDeniedException
   You don't have permission to access this resource
```
**Fix:**
1. Go to AWS Console → Bedrock → Model access
2. Request access to Claude 3.5 Sonnet
3. Wait for approval (usually instant)

### Error: `ValidationException`
```
❌ AWS Error: ValidationException
   The model identifier is invalid
```
**Fix:** Check the `MODEL_ID` in `config.py` matches available models in your region

---

## 🧪 Test #3: Microsoft Fabric Connection

Test the database connection:

```powershell
python scripts\test_connection.py
```

**What this tests:**
1. ✅ ODBC driver availability
2. ✅ Fabric SQL connection
3. ✅ Table existence checks
4. ✅ Query execution

**Expected output:**
```
============================================================
FABRIC CONNECTION TEST
============================================================

✅ Configuration loaded
   [config details...]

============================================================
TESTING CONNECTION
============================================================

🔌 Connecting to Fabric SQL Endpoint...
✅ Connected to Fabric

✅ Connection successful!

SQL Server Version:
Microsoft SQL Server 2022 (RTM) ...

============================================================
CHECKING TABLES
============================================================
✅ Found: Faculty Table (lh_silver.40core_faculty_catalog)
❌ Not Found: Company Profiles (lh_silver.company_profiles)
❌ Not Found: Match Results (lh_silver.40_core_faculty_company_alignment)

============================================================
✅ ALL TESTS PASSED
============================================================
```

**Common Errors:**

### Error: `Data source name not found`
```
❌ Connection failed: [IM002] [Microsoft][ODBC Driver Manager] 
Data source name not found and no default driver specified
```
**Fix:** Install ODBC Driver 18 for SQL Server
- Download: https://learn.microsoft.com/en-us/sql/connect/odbc/download-odbc-driver-for-sql-server
- Or run: `winget install Microsoft.ODBCDriver.18`

### Error: `Login failed for user`
```
❌ Connection failed: Login failed for user 'DOMAIN\user'
```
**Fix:**
1. Check you have access to the Fabric workspace
2. Verify `FABRIC_SERVER` and `FABRIC_DATABASE` in `.env`
3. Try signing into Azure/Microsoft 365 in browser first

### Error: `Cannot open database`
```
❌ Connection failed: Cannot open database "xyz" requested by the login
```
**Fix:**
- Verify `FABRIC_DATABASE` name in `.env` (case-sensitive)
- Check workspace permissions in Fabric portal

---

## 🧪 Test #4: End-to-End Mini Test

Once both connections work, create a minimal test file:

**Create `test_minimal.py`:**
```python
from config import config
from src.fabric_connection import FabricConnection
import boto3
import json

# Test 1: Config
config.validate()
print("✅ Config valid")

# Test 2: Fabric
with FabricConnection() as fabric:
    result = fabric.execute_query("SELECT @@VERSION")
    print(f"✅ Fabric connected: {result.shape[0]} row(s)")

# Test 3: Bedrock
bedrock = boto3.client(
    service_name='bedrock-runtime',
    region_name=config.AWS_REGION
)
response = bedrock.invoke_model(
    modelId=config.MODEL_ID,
    body=json.dumps({
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 50,
        "messages": [{"role": "user", "content": "Hi"}]
    })
)
print("✅ Bedrock connected")

print("\n🎉 All systems ready!")
```

Run it:
```powershell
python test_minimal.py
```

---

## 📋 Troubleshooting Checklist

Before running tests, verify:

- [ ] Python 3.10+ installed (`python --version`)
- [ ] Virtual environment created (`python -m venv venv`)
- [ ] Virtual environment activated (see `(venv)` in prompt)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file exists and has your credentials
- [ ] ODBC Driver 18 installed (for Fabric)
- [ ] AWS Bedrock access enabled in AWS Console
- [ ] Fabric workspace access granted

---

## 🆘 Still Having Issues?

### Check installed packages:
```powershell
pip list | Select-String "boto3|pyodbc|pandas|python-dotenv"
```

Should show:
```
boto3           1.28.x
pyodbc          4.0.x
pandas          2.0.x
python-dotenv   1.0.x
```

### Reinstall everything:
```powershell
# Deactivate venv
deactivate

# Delete old venv
Remove-Item -Recurse -Force venv

# Start fresh
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

### Check Python path:
```powershell
Get-Command python | Select-Object Source
# Should NOT be in WindowsApps folder
```

---

## ✅ Success Criteria

You're ready to proceed when:

1. ✅ `python scripts\test_bedrock.py` → All tests pass
2. ✅ `python scripts\test_connection.py` → Connection successful
3. ✅ Both show green checkmarks, no red ❌
4. ✅ Token usage displayed for AI calls
5. ✅ SQL Server version displayed for Fabric

**Next step:** Run POC test with real data:
```powershell
python main.py --poc --companies 5 --faculty 3
```

---

**💡 Tip:** Keep this file open while testing. Work through each test sequentially!
