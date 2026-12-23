sudo apt update
sudo apt install python3-full python3-venv

python3 -m venv venv

source venv/bin/activate

pip install openpyxl

python download_rock_ubuntu.py
