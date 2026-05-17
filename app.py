from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
import matchering as mg
import os, uuid

app = Flask(__name__)
CORS(app)  # allows your Netlify frontend to talk to this backend

@app.route('/', methods=['GET'])
def health():
    return jsonify({"status": "Sorted Sounds API is running ✅"})

@app.route('/process', methods=['POST'])
def process():
    try:
        if 'yours' not in request.files or 'ref' not in request.files:
            return jsonify({"error": "Missing files"}), 400

        uid = str(uuid.uuid4())
        target_path = f'/tmp/{uid}_target.wav'
        ref_path    = f'/tmp/{uid}_ref.wav'
        out_path    = f'/tmp/{uid}_output.wav'

        request.files['yours'].save(target_path)
        request.files['ref'].save(ref_path)

        mg.process(
            target=target_path,
            reference=ref_path,
            results=[
                mg.pcm24(out_path)
            ]
        )

        # Clean up inputs
        os.remove(target_path)
        os.remove(ref_path)

        return send_file(out_path, mimetype='audio/wav', as_attachment=True, download_name='sorted_output.wav')

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
