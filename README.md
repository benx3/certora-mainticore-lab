# formal-sc-lab (Hardhat + Manticore + Certora skeleton)

## 1) Hardhat (Windows)
```powershell
npm install
npx hardhat test
```

## 2) Manticore
**Recommended on Windows:** run this in **WSL2 (Ubuntu)** for fewer dependency issues.
```bash
pip install manticore py-solc-x
python3 manticore/analyze_vault.py
```

## 3) Certora (requires CERTORAKEY)
Certora key **cannot be embedded in the .conf** (Certora CLI reads it from the `CERTORAKEY` environment variable).
### PowerShell
```powershell
pip install certora-cli
$env:CERTORAKEY="YOUR_KEY_HERE"
certoraRun certora/conf/vault.conf
```

### CMD
```cmd
pip install certora-cli
set CERTORAKEY=YOUR_KEY_HERE
certoraRun certora/conf/vault.conf
```

### Using a .env file (PowerShell helper)
Create a file `.env` with:
```
CERTORAKEY=YOUR_KEY_HERE
```
Then in PowerShell:
```powershell
Get-Content .env | ForEach-Object {
  if ($_ -match '^(\w+)=(.*)$') { Set-Item -Path Env:$($matches[1]) -Value $matches[2] }
}
certoraRun certora/conf/vault.conf
```
