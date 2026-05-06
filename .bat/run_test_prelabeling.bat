@echo off
cd /d "%~dp0.."

call .venv\Scripts\activate.bat

pytest tests\prh\test_prelabeling.py --prh-datumaro-path=datumaro_json_format.json -v
