import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from flask import Flask, jsonify, request
import subprocess
import signal
import json
from shared.logger import get_logger

logger = get_logger("controller")

app = Flask(__name__)

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
pid_file = os.path.join(BASE_DIR, "pids.json")

@app.route('/start', methods=['POST'])
def start_simulation():
    logger.info("POST /start received. Starting services...")
    processes = {}

    processes['simulator'] = subprocess.Popen(
        ['python', os.path.join(BASE_DIR, 'simulator', 'main.py')]
    ).pid
    logger.info(f"Started simulator with PID {processes['simulator']}")

    processes['consumer'] = subprocess.Popen(
        ['python', os.path.join(BASE_DIR, 'consumer', 'main.py')]
    ).pid
    logger.info(f"Started consumer with PID {processes['consumer']}")

    processes['reader'] = subprocess.Popen(
        ['python', os.path.join(BASE_DIR, 'reader', 'main.py')]
    ).pid
    logger.info(f"Started reader with PID {processes['reader']}")

    with open(pid_file, 'w') as f:
        json.dump(processes, f)

    return jsonify({"message": "Simulation started", "pids": processes})

@app.route('/stop', methods=['POST'])
def stop_simulation():
    logger.info("POST /stop received. Terminating services...")

    if not os.path.exists(pid_file):
        return jsonify({"error": "No running processes found"}), 400

    with open(pid_file, 'r') as f:
        processes = json.load(f)

    for name, pid in processes.items():
        try:
            subprocess.call(['taskkill', '/F', '/PID', str(pid)])
            logger.info(f"Successfully terminated {name} with PID {pid}")
        except Exception as e:
            logger.error(f"Could not kill {name}: {e}")

    os.remove(pid_file)
    return jsonify({"message": "Simulation stopped"})

@app.route('/status', methods=['GET'])
def status():
    logger.info("GET /status requested.")
    status = {}

    if os.path.exists(pid_file):
        with open(pid_file, 'r') as f:
            processes = json.load(f)
        for name, pid in processes.items():
            try:
                os.kill(pid, 0)
                status[name] = "Running"
            except Exception:
                status[name] = "Not Running"
    else:
        status = "No processes running"

    return jsonify(status)

if __name__ == '__main__':
    app.run(port=5000)

