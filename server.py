import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from app import run_pipeline

app = Flask(__name__)
CORS(app)

@app.route('/api/visualize', methods=['POST'])
def visualize():
    user_query = request.json.get('query', '')
    try:
        output_str = run_pipeline(user_query)
        return jsonify(json.loads(output_str))
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(port=5000)