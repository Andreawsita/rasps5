#!/bin/bash
echo "*** INSTALLAZIONE MACRO PS5 AUTOMATICA ***"

# Aggiorna il sistema
sudo apt update
sudo apt upgrade -y

# Installa dipendenze
sudo apt install -y python3 python3-pip git

# Installa GIMX
echo "deb https://gimx.fr/downloads $(lsb_release -cs) release" | sudo tee /etc/apt/sources.list.d/gimx.list
wget -O - https://gimx.fr/downloads/gimx.gpg | sudo apt-key add -
sudo apt update
sudo apt install gimx -y

# Crea directory e copia file
mkdir -p ~/macro-webui/templates
cp app.py ~/macro-webui/
cp templates/index.html ~/macro-webui/templates/
cp -r gimx-configs ~/

# Installa dipendenze Python
pip3 install flask psutil

# Rendì eseguibile l'app
chmod +x ~/macro-webui/app.py

# Configura avvio automatico
echo "[Unit]
Description=Macro Web UI for PS5
After=network.target

[Service]
User=pi
WorkingDirectory=/home/pi/macro-webui
ExecStart=/usr/bin/python3 /home/pi/macro-webui/app.py
Restart=always

[Install]
WantedBy=multi-user.target" | sudo tee /etc/systemd/system/macro-webui.service

sudo systemctl daemon-reload
sudo systemctl enable macro-webui.service

echo "Installazione completata! Riavvia con: sudo reboot"