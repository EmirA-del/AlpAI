"""
Flask API for CEFR Classification
Provides REST endpoints for the Vibe Reading frontend
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sys
import os

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("📄 Loaded environment variables from .env file")
except ImportError:
    print("⚠️ python-dotenv not installed. Install with: pip install python-dotenv")
except Exception as e:
    print(f"⚠️ Could not load .env file: {e}")

# Add current directory to path to import cefr_classifier
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from cefr_classifier import CEFRClassifier

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend integration

# Initialize classifier globally
try:
    classifier = CEFRClassifier()
    print("✅ CEFR Classifier initialized successfully")
except Exception as e:
    print(f"⚠️  Warning: CEFR Classifier initialization had issues: {e}")
    print("The API will still work but some features may be limited.")
    classifier = None

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy', 
        'service': 'CEFR Classifier API',
        'classifier_status': 'initialized' if classifier else 'limited'
    })

@app.route('/api/classify', methods=['POST'])
def classify_text():
    """
    Main classification endpoint
    Expected payload: {
        "text": "text to analyze",
        "target_level": "B1" (optional, defaults to B1)
    }
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'Missing text field in request'}), 400
        
        text = data['text']
        target_level = data.get('target_level', 'B1')
        
        # Validate target level
        valid_levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
        if target_level not in valid_levels:
            return jsonify({'error': f'Invalid target_level. Must be one of: {valid_levels}'}), 400
        
        # Validate text length
        if len(text) > 10000:  # 10k character limit
            return jsonify({'error': 'Text too long. Maximum 10,000 characters allowed.'}), 400
        
        if not classifier:
            return jsonify({'error': 'Classifier not properly initialized. Please check server logs.'}), 500
        
        # Perform classification
        analysis = classifier.classify_words_in_text(text, target_level)
        
        # Generate highlighted HTML
        highlighted_html = classifier.generate_highlighted_html(text, target_level)
        
        return jsonify({
            'success': True,
            'analysis': analysis,
            'highlighted_html': highlighted_html,
            'processing_time': 'instant'  # Could add actual timing if needed
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze_complexity():
    """
    Text complexity analysis endpoint
    Expected payload: {"text": "text to analyze"}
    """
    try:
        data = request.get_json()
        
        if not data or 'text' not in data:
            return jsonify({'error': 'Missing text field in request'}), 400
        
        text = data['text']
        
        # Validate text length
        if len(text) > 10000:
            return jsonify({'error': 'Text too long. Maximum 10,000 characters allowed.'}), 400
        
        if not classifier:
            return jsonify({'error': 'Classifier not properly initialized. Please check server logs.'}), 500
        
        # Perform complexity analysis
        complexity = classifier.analyze_text_complexity(text)
        
        return jsonify({
            'success': True,
            'complexity': complexity
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.route('/api/word-level', methods=['POST'])
def get_word_level():
    """
    Get CEFR level and definition for a single word
    Expected payload: {"word": "word"}
    """
    try:
        data = request.get_json()
        
        if not data or 'word' not in data:
            return jsonify({'error': 'Missing word field in request'}), 400
        
        word = data['word']
        
        if not classifier:
            return jsonify({'error': 'Classifier not properly initialized. Please check server logs.'}), 500
        
        level = classifier.get_word_cefr_level(word)
        definition = classifier.get_word_definition(word)
        
        return jsonify({
            'success': True,
            'word': word,
            'level': level,
            'definition': definition
        })
        
    except Exception as e:
        return jsonify({'error': f'Internal server error: {str(e)}'}), 500

@app.route('/api/levels', methods=['GET'])
def get_cefr_levels():
    """
    Get information about CEFR levels
    """
    levels_info = {
        'A1': {
            'name': 'Beginner',
            'description': 'Can understand and use familiar everyday expressions and very basic phrases.',
            'color': '#90EE90'
        },
        'A2': {
            'name': 'Elementary',
            'description': 'Can understand sentences and frequently used expressions.',
            'color': '#32CD32'
        },
        'B1': {
            'name': 'Intermediate',
            'description': 'Can understand the main points of clear standard input on familiar matters.',
            'color': '#FFD700'
        },
        'B2': {
            'name': 'Upper-Intermediate',
            'description': 'Can understand the main ideas of complex text on both concrete and abstract topics.',
            'color': '#FFA500'
        },
        'C1': {
            'name': 'Advanced',
            'description': 'Can understand a wide range of demanding, longer texts.',
            'color': '#FF6347'
        },
        'C2': {
            'name': 'Proficient',
            'description': 'Can understand with ease virtually everything heard or read.',
            'color': '#8B0000'
        }
    }
    
    return jsonify({
        'success': True,
        'levels': levels_info
    })

if __name__ == '__main__':
    print("🚀 Starting CEFR Classification API...")
    print("📋 Available endpoints:")
    print("  POST /api/classify - Classify text and highlight challenging words")
    print("  POST /api/analyze - Analyze text complexity")
    print("  POST /api/word-level - Get CEFR level for a single word")
    print("  GET /api/levels - Get CEFR level information")
    print("  GET /api/health - Health check")
    print(f"🌐 Server starting on http://localhost:5001")
    print()
    
    app.run(debug=True, host='0.0.0.0', port=5001) 