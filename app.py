"""
AICT Backend - Complete Version with Real Analysis
Optimized for Railway deployment
"""
from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import uuid
from datetime import datetime, timedelta
import time

app = Flask(__name__)

# Configure CORS
CORS(app, resources={
    r"/api/*": {
        "origins": "*",  # Update with your frontend URL after deployment
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "X-Session-ID"]
    }
})

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB
app.config['UPLOAD_FOLDER'] = '/tmp/aict_uploads'

# Create upload directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# In-memory storage (Redis can be added later)
sessions = {}
uploaded_files = {}
analysis_results = {}

# Import analyzers (lazy loading to save memory)
def get_text_extractor():
    """Lazy load text extractor"""
    from text_extractor import TextExtractor
    return TextExtractor()

def get_plagiarism_detector():
    """Lazy load plagiarism detector"""
    from plagiarism_detector import PlagiarismDetector
    return PlagiarismDetector()

def get_ai_detector():
    """Lazy load AI detector"""
    from ai_detector import AIDetector
    return AIDetector()

def get_text_analyzer():
    """Lazy load text analyzer"""
    from text_analyzer import TextAnalyzer
    return TextAnalyzer()

@app.route('/api/v1/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'message': 'AICT Backend is running',
        'version': '3.0-railway',
        'timestamp': datetime.now().isoformat()
    }), 200

@app.route('/api/v1/session/create', methods=['POST'])
def create_session():
    """Create a new analysis session"""
    session_id = str(uuid.uuid4())
    expires_at = datetime.now() + timedelta(minutes=30)
    
    sessions[session_id] = {
        'created_at': datetime.now().isoformat(),
        'expires_at': expires_at.isoformat(),
        'files': [],
        'config': {}
    }
    
    return jsonify({
        'session_id': session_id,
        'expires_at': expires_at.isoformat(),
        'timeout_minutes': 30
    }), 200

@app.route('/api/v1/upload', methods=['POST'])
def upload_files():
    """Handle bulk file uploads"""
    session_id = request.headers.get('X-Session-ID')
    
    if not session_id or session_id not in sessions:
        return jsonify({'error': 'Invalid session'}), 401
    
    if 'files' not in request.files:
        return jsonify({'error': 'No files provided'}), 400
    
    files = request.files.getlist('files')
    uploaded = []
    
    extractor = get_text_extractor()
    
    for file in files:
        try:
            file_id = str(uuid.uuid4())
            filename = file.filename
            file_ext = os.path.splitext(filename)[1].lower()
            
            # Save file temporarily
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], f"{file_id}{file_ext}")
            file.save(file_path)
            
            # Extract text
            extracted = extractor.extract(file_path, file_ext)
            
            file_info = {
                'file_id': file_id,
                'filename': filename,
                'size_bytes': os.path.getsize(file_path),
                'file_type': file_ext.replace('.', ''),
                'status': 'uploaded',
                'extracted_text': extracted['text'],
                'word_count': extracted['word_count'],
                'char_count': extracted['char_count']
            }
            
            uploaded_files[file_id] = file_info
            sessions[session_id]['files'].append(file_id)
            uploaded.append({k: v for k, v in file_info.items() if k != 'extracted_text'})
            
        except Exception as e:
            print(f"Error processing file {filename}: {str(e)}")
            continue
    
    return jsonify({
        'session_id': session_id,
        'uploaded_files': uploaded,
        'total_files': len(uploaded),
        'total_size_mb': round(sum(f['size_bytes'] for f in uploaded) / (1024 * 1024), 2)
    }), 200

@app.route('/api/v1/configure/references', methods=['POST'])
def configure_references():
    """Configure reference library"""
    session_id = request.headers.get('X-Session-ID')
    data = request.json
    
    if session_id in sessions:
        sessions[session_id]['config']['library'] = data.get('library_type', 'general')
    
    library_info = {
        'general': ('General Academic', 50),
        'stem': ('STEM', 45),
        'humanities': ('Humanities & Social Sciences', 40),
        'business': ('Business & Economics', 35),
    }
    
    name, count = library_info.get(data.get('library_type', 'general'), ('General Academic', 50))
    
    return jsonify({
        'status': 'configured',
        'library_name': name,
        'reference_count': count,
        'library_loaded': True
    }), 200

@app.route('/api/v1/configure/analysis', methods=['POST'])
def configure_analysis():
    """Configure analysis settings"""
    session_id = request.headers.get('X-Session-ID')
    data = request.json
    
    if session_id in sessions:
        sessions[session_id]['config']['analysis'] = data
    
    return jsonify({
        'status': 'configured',
        'settings_applied': True
    }), 200

@app.route('/api/v1/analysis/start', methods=['POST'])
def start_analysis():
    """Start the analysis process"""
    session_id = request.headers.get('X-Session-ID')
    data = request.json
    file_ids = data.get('file_ids', [])
    
    analysis_id = str(uuid.uuid4())
    
    analysis_results[analysis_id] = {
        'status': 'processing',
        'file_ids': file_ids,
        'progress': 0,
        'current_file': 0,
        'total_files': len(file_ids),
        'results': {},
        'start_time': time.time()
    }
    
    # Start background processing (in production, use Celery or similar)
    # For now, we'll process on-demand when progress is checked
    
    return jsonify({
        'analysis_id': analysis_id,
        'status': 'started',
        'total_files': len(file_ids),
        'estimated_time_seconds': len(file_ids) * 15,
        'progress_endpoint': f'/api/v1/analysis/{analysis_id}/progress'
    }), 202

@app.route('/api/v1/analysis/<analysis_id>/progress', methods=['GET'])
def get_progress(analysis_id):
    """Get real-time analysis progress"""
    if analysis_id not in analysis_results:
        return jsonify({'error': 'Analysis not found'}), 404
    
    result = analysis_results[analysis_id]
    
    # Process files incrementally
    if result['status'] == 'processing':
        files_to_process = result['file_ids']
        current_idx = result['current_file']
        
        if current_idx < len(files_to_process):
            file_id = files_to_process[current_idx]
            
            if file_id not in result['results']:
                # Process this file
                try:
                    file_result = process_file(file_id)
                    result['results'][file_id] = file_result
                except Exception as e:
                    print(f"Error processing file {file_id}: {str(e)}")
                    result['results'][file_id] = {'error': str(e)}
                
                result['current_file'] += 1
        
        # Update progress
        result['progress'] = int((result['current_file'] / result['total_files']) * 100)
        
        if result['current_file'] >= result['total_files']:
            result['status'] = 'complete'
    
    # Build progress response
    files_progress = []
    for i, file_id in enumerate(result['file_ids']):
        file_info = uploaded_files.get(file_id, {})
        is_complete = file_id in result['results']
        is_current = i == result['current_file'] and not is_complete
        
        files_progress.append({
            'file_id': file_id,
            'filename': file_info.get('filename', 'unknown'),
            'status': 'complete' if is_complete else ('processing' if is_current else 'queued'),
            'progress': 100 if is_complete else (50 if is_current else 0),
            'stages': {
                'text_extraction': 'complete',
                'plagiarism_detection': 'complete' if is_complete else ('processing' if is_current else 'queued'),
                'ai_detection': 'complete' if is_complete else ('processing' if is_current else 'queued'),
                'text_analytics': 'complete' if is_complete else ('processing' if is_current else 'queued')
            }
        })
    
    return jsonify({
        'analysis_id': analysis_id,
        'status': result['status'],
        'overall_progress': result['progress'],
        'current_file': result['current_file'],
        'total_files': result['total_files'],
        'files_progress': files_progress,
        'errors': []
    }), 200

def process_file(file_id):
    """Process a single file with all analyzers"""
    file_info = uploaded_files.get(file_id)
    if not file_info:
        raise ValueError("File not found")
    
    text = file_info['extracted_text']
    
    # Initialize analyzers (lazy loaded)
    plagiarism_detector = get_plagiarism_detector()
    ai_detector = get_ai_detector()
    text_analyzer = get_text_analyzer()
    
    # Run analysis
    plagiarism_result = plagiarism_detector.analyze(text)
    ai_result = ai_detector.analyze(text)
    text_analytics = text_analyzer.analyze(text)
    
    return {
        'plagiarism': plagiarism_result,
        'ai_detection': ai_result,
        'text_analytics': text_analytics,
        'improvement_suggestions': generate_suggestions(plagiarism_result, ai_result, text_analytics)
    }

def generate_suggestions(plagiarism, ai_detection, analytics):
    """Generate improvement suggestions"""
    suggestions = []
    
    if plagiarism['similarity_score'] > 25:
        suggestions.append({
            'category': 'Citations',
            'priority': 'high',
            'suggestion': f"Similarity of {plagiarism['similarity_score']:.1f}% detected. Add proper citations."
        })
    
    if ai_detection['overall_probability'] > 60:
        suggestions.append({
            'category': 'Originality',
            'priority': 'high',
            'suggestion': 'High AI probability detected. Ensure this is your original work.'
        })
    
    if analytics['readability']['flesch_reading_ease']['score'] < 50:
        suggestions.append({
            'category': 'Readability',
            'priority': 'medium',
            'suggestion': 'Text is difficult to read. Consider simplifying complex sentences.'
        })
    
    return suggestions

@app.route('/api/v1/results/<analysis_id>', methods=['GET'])
def get_results(analysis_id):
    """Get complete analysis results"""
    if analysis_id not in analysis_results:
        return jsonify({'error': 'Analysis not found'}), 404
    
    result = analysis_results[analysis_id]
    
    if result['status'] != 'complete':
        return jsonify({'error': 'Analysis not complete'}), 400
    
    # Format results
    formatted_results = []
    total_plag = 0
    total_ai = 0
    flagged = 0
    
    for file_id in result['file_ids']:
        file_info = uploaded_files.get(file_id, {})
        file_result = result['results'].get(file_id, {})
        
        if 'error' in file_result:
            continue
        
        plag_score = file_result['plagiarism']['similarity_score']
        ai_score = file_result['ai_detection']['overall_probability']
        
        total_plag += plag_score
        total_ai += ai_score
        
        if plag_score > 25 or ai_score > 60:
            flagged += 1
        
        formatted_results.append({
            'file_id': file_id,
            'filename': file_info.get('filename'),
            **file_result
        })
    
    num_results = len(formatted_results)
    
    return jsonify({
        'analysis_id': analysis_id,
        'status': 'complete',
        'completed_at': datetime.now().isoformat(),
        'summary': {
            'total_files': num_results,
            'files_analyzed': num_results,
            'files_flagged': flagged,
            'avg_plagiarism_score': round(total_plag / num_results, 1) if num_results > 0 else 0,
            'avg_ai_probability': round(total_ai / num_results, 1) if num_results > 0 else 0
        },
        'results': formatted_results
    }), 200

@app.route('/api/v1/export/csv', methods=['POST'])
def export_csv():
    """Export results as CSV"""
    data = request.json
    analysis_id = data.get('analysis_id')
    
    if analysis_id not in analysis_results:
        return jsonify({'error': 'Analysis not found'}), 404
    
    result = analysis_results[analysis_id]
    
    csv_lines = ["Filename,Plagiarism %,AI Probability %,Plagiarism Verdict,AI Verdict"]
    
    for file_id in result['file_ids']:
        file_info = uploaded_files.get(file_id, {})
        file_result = result['results'].get(file_id, {})
        
        if 'error' not in file_result:
            csv_lines.append(
                f"{file_info.get('filename')},"
                f"{file_result['plagiarism']['similarity_score']:.1f},"
                f"{file_result['ai_detection']['overall_probability']:.1f},"
                f"{file_result['plagiarism']['severity']},"
                f"{file_result['ai_detection']['verdict']}"
            )
    
    csv_content = "\n".join(csv_lines)
    
    return csv_content, 200, {
        'Content-Type': 'text/csv',
        'Content-Disposition': 'attachment; filename=aict_report.csv'
    }

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
