@echo off
rem Start the system first in another window:  start.cmd --reset   (then run this file)
pip install -q -r tests\api\requirements.txt
python -m pytest tests\api -q
python -m pytest tests\e2e -q
