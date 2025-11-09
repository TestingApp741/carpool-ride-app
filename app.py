import os
import sys
import argparse
import random
import socket
from pathlib import Path
from flask import Flask, jsonify, send_from_directory, request

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

def create_app() -> Flask:
    app = Flask(__name__)

    # Configure JSON responses to ensure consistent content type and charset
    app.config['JSONIFY_PRETTYPRINT_REGULAR'] = False
    app.config['JSON_SORT_KEYS'] = True

    # Register routes and blueprints here
    @app.route('/')
    def index():
        base_dir = Path(__file__).resolve().parent
        # Serve the smoke-test HTML file to enable UI preview without static folder
        return send_from_directory(base_dir, 'test_index.html')

    @app.route('/api/health', methods=['GET'])
    def health_check():
        # Health endpoint for automated monitoring
        return jsonify({"status": "ok"})

    # Additional middleware or error handlers can be added here if needed

    return app

def find_free_port() -> int:
    # Find a random free port by binding to port 0
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(('', 0))
        return s.getsockname()[1]

def parse_cli_args():
    parser = argparse.ArgumentParser(description="Run the Carpool Flask server.")
    parser.add_argument('--host', type=str, default='0.0.0.0',
                        help='Host IP address to listen on (default: 0.0.0.0)')
    parser.add_argument('--port', type=int,
                        help='Port number to listen on (default: env PREVIEW_SERVER_PORT or PORT or random free port)')
    args = parser.parse_args()
    return args.host, args.port

app = create_app()

if __name__ == "__main__":
    host, port = parse_cli_args()

    # Environment variable precedence for port
    env_port = os.getenv('PREVIEW_SERVER_PORT') or os.getenv('PORT')
    if port is None:
        if env_port and env_port.isdigit():
            port = int(env_port)
        else:
            port = find_free_port()

    # Run the Flask app with debug=False to avoid multiprocessing semaphore leaks
    app.run(host=host, port=port, debug=False)