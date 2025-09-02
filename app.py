from flask import Flask, render_template, request, jsonify
import subprocess
import os
import xml.etree.ElementTree as ET
import psutil

app = Flask(__name__)

CONFIG_PATH = os.path.expanduser('~/gimx-configs/r6-macro.xml')
GIMX_PROCESS = None

def update_config(recoil_strength, crouch_speed, quick_peek_delay):
    try:
        tree = ET.parse(CONFIG_PATH)
        root = tree.getroot()
        
        # Aggiorna no-recoil
        for axis in root.findall(".//trigger[@id='PS5_R2']/macro/axis"):
            if axis.get('id') == 'PS5_RIGHT_Y':
                axis.set('value', str(-int(recoil_strength) * 20))
        
        # Aggiorna crouch spam
        for wait in root.findall(".//trigger[@id='PS5_CIRCLE']/macro/wait"):
            wait.text = str(crouch_speed)
        
        # Aggiorna quick peek
        for wait in root.findall(".//trigger[@id='PS5_SQUARE']/macro/wait"):
            wait.text = str(quick_peek_delay)
        
        tree.write(CONFIG_PATH)
        return True
    except Exception as e:
        print(f"Errore: {e}")
        return False

def is_gimx_running():
    for proc in psutil.process_iter(['name']):
        if proc.info['name'] and 'gimx' in proc.info['name'].lower():
            return True
    return False

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/update_macro', methods=['POST'])
def update_macro():
    data = request.json
    recoil_strength = data.get('recoil', 10)
    crouch_speed = data.get('crouch_speed', 150)
    quick_peek_delay = data.get('quick_peek_delay', 100)
    
    if update_config(recoil_strength, crouch_speed, quick_peek_delay):
        return jsonify({'status': 'success'})
    else:
        return jsonify({'status': 'error'})

@app.route('/api/start_gimx', methods=['POST'])
def start_gimx():
    try:
        # Ferma GIMX se già in esecuzione
        subprocess.run(['pkill', 'gimx'], check=False)
        # Avvia GIMX con la configurazione
        subprocess.Popen(['gimx', '--config', CONFIG_PATH, '--src', '127.0.0.1:51914', '-t', 'PS5'])
        return jsonify({'status': 'success'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})

@app.route('/api/stop_gimx', methods=['POST'])
def stop_gimx():
    try:
        subprocess.run(['pkill', 'gimx'], check=True)
        return jsonify({'status': 'success'})
    except:
        return jsonify({'status': 'error'})

@app.route('/api/status', methods=['GET'])
def status():
    return jsonify({'running': is_gimx_running()})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)