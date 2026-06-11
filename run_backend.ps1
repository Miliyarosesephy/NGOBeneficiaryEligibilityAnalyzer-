Set-Location "$PSScriptRoot\beneficiary_analyzer"
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
