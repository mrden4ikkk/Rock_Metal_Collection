sudo apt update
sudo apt install python3-full python3-venv

sudo apt install nodejs npm
python -m pip install -U "yt-dlp[default]"

python3 -m venv venv

source venv/bin/activate

pip install openpyxl

pip install mutagen yt-dlp openpyxl

python -m pip install -U yt-dlp

python download_rock_ubuntu.py



____________________________________________

cd ~/RockDownloader
source venv/bin/activate
python download_rock_ubuntu.py
