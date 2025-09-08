from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import uuid
from datetime import datetime
from model_logic import assess_video
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# In-memory storage for admin (in production, use database)
ASSESSMENTS = []
ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')

@app.route('/api/upload', methods=['POST'])
def upload_video():
    if 'video' not in request.files:
        return jsonify({'error': 'No video file provided'}), 400
    
    file = request.files['video']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file:
        # Save file
        filename = f"{uuid.uuid4().hex}_{file.filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process video
        result = assess_video(filepath)
        
        # Add metadata
        assessment_record = {
            'id': str(uuid.uuid4()),
            'filename': file.filename,
            'filepath': filepath,
            'fileSize': os.path.getsize(filepath),
            'timestamp': datetime.now().isoformat(),
            'result': result
        }
        
        # Store for admin
        ASSESSMENTS.append(assessment_record)
        
        # Return result (without file path for security)
        response_data = {
            'predictedAction': result.get('predictedAction', 'Unknown'),
            'metrics': result.get('metrics', {}),
            'finalRating': result.get('finalRating', 0),
            'fileName': file.filename,
            'fileSize': os.path.getsize(filepath),
            'timestamp': datetime.now().isoformat()
        }
        
        if 'error' in result:
            response_data['error'] = result['error']
            
        return jsonify(response_data)

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    data = request.get_json()
    if data and data.get('password') == ADMIN_PASSWORD:
        return jsonify({
            'success': True,
            'assessments': [{
                'id': a['id'],
                'filename': a['filename'],
                'fileSize': a['fileSize'],
                'timestamp': a['timestamp'],
                'result': a['result']
            } for a in ASSESSMENTS]
        })
    return jsonify({'success': False, 'error': 'Invalid password'}), 401

@app.route('/api/admin/clear', methods=['POST'])
def admin_clear():
    data = request.get_json()
    if data and data.get('password') == ADMIN_PASSWORD:
        ASSESSMENTS.clear()
        return jsonify({'success': True, 'message': 'All assessments cleared'})
    return jsonify({'success': False, 'error': 'Invalid password'}), 401

@app.route('/')
def index():
    return "Sports Assessment API is running. Use /api/upload to process videos."

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)