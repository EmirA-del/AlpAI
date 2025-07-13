"""
CEFR Text Classifier for Vibe Reading
Based on research from: https://github.com/rj-pal/CEFR-text-classification
Implements word-level CEFR classification using Oxford CEFR word database and statistical features
"""

import re
import json
import nltk
import string
from collections import defaultdict, Counter
from typing import Dict, List, Tuple, Optional
import os
import openai

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("📄 Loaded environment variables from .env file")
except ImportError:
    print("⚠️ python-dotenv not installed. Install with: pip install python-dotenv")
except Exception as e:
    print(f"⚠️ Could not load .env file: {e}")

# Download required NLTK data with SSL error handling
try:
    nltk.data.find('tokenizers/punkt')
    PUNKT_AVAILABLE = True
except LookupError:
    try:
        print("📥 Downloading NLTK punkt tokenizer...")
        nltk.download('punkt')
        PUNKT_AVAILABLE = True
    except Exception as e:
        print(f"⚠️  Warning: Could not download NLTK punkt data: {e}")
        print("Will use basic tokenization instead.")
        PUNKT_AVAILABLE = False

try:
    nltk.data.find('taggers/averaged_perceptron_tagger')
    POS_TAGGER_AVAILABLE = True
except LookupError:
    try:
        print("📥 Downloading NLTK POS tagger...")
        nltk.download('averaged_perceptron_tagger')
        POS_TAGGER_AVAILABLE = True
    except Exception as e:
        print(f"⚠️  Warning: Could not download NLTK POS tagger: {e}")
        print("Will use simplified POS analysis.")
        POS_TAGGER_AVAILABLE = False

class CEFRClassifier:
    """
    CEFR Text Classifier that analyzes text and classifies words by CEFR level (A1-C2).
    """
    
    def __init__(self):
        self.cefr_words = self._load_oxford_cefr_words()
        self.pos_tags_weights = self._initialize_pos_weights()
        
        # Cache for OpenAI classifications to avoid repeated API calls
        self.openai_cache = {}
        # Cache for word definitions
        self.definition_cache = {}
        
        # Check NLTK availability during initialization
        self.punkt_available = PUNKT_AVAILABLE
        self.pos_tagger_available = POS_TAGGER_AVAILABLE
        
        # Initialize OpenAI (you need to set OPENAI_API_KEY environment variable)
        try:
            api_key = os.getenv('OPENAI_API_KEY')
            if api_key:
                openai.api_key = api_key
                self.openai_available = True
                print("✅ OpenAI API initialized for enhanced CEFR classification")
                print(f"   Using API key: {api_key[:20]}...{api_key[-4:] if len(api_key) > 24 else ''}")
            else:
                self.openai_available = False
                print("⚠️ OpenAI API key not found. Using database-only classification.")
                print("   Set OPENAI_API_KEY environment variable to enable AI-powered word classification.")
        except Exception as e:
            print(f"⚠️ OpenAI initialization failed: {e}")
            self.openai_available = False
        
    def _load_oxford_cefr_words(self) -> Dict[str, str]:
        """
        Load Oxford CEFR word database from CSV file.
        """
        import csv
        import os
        
        cefr_words = {}
        csv_path = os.path.join('data', 'cefrj-vocabulary-profile-1.5.csv')
        
        try:
            with open(csv_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    headword = row['headword'].lower().strip()
                    cefr_level = row['CEFR'].strip()
                    if headword and cefr_level:
                        cefr_words[headword] = cefr_level
            
            print(f"✅ Loaded {len(cefr_words)} words from CEFR database")
            return cefr_words
            
        except FileNotFoundError:
            print("⚠️ CEFR word database not found, using sample words")
            # Fallback to sample words if CSV not available
            return {
                'the': 'A1', 'a': 'A1', 'and': 'A1', 'cat': 'A1', 'was': 'A1',
                'comfortable': 'A2', 'beautiful': 'A2', 'important': 'A2',
                'achieve': 'B1', 'develop': 'B1', 'opportunity': 'B1',
                'contemplating': 'B2', 'implications': 'B2', 'sophisticated': 'B2',
                'philosophical': 'C1', 'unprecedented': 'C1', 'theoretical': 'C1'
            }
    
    def _initialize_pos_weights(self) -> Dict[str, float]:
        """
        Initialize part-of-speech tag weights for complexity analysis.
        More complex POS tags indicate higher CEFR levels.
        """
        return {
            'NN': 1.0,    # Noun, singular
            'NNS': 1.0,   # Noun, plural
            'NNP': 1.2,   # Proper noun, singular
            'NNPS': 1.2,  # Proper noun, plural
            'VB': 1.1,    # Verb, base form
            'VBD': 1.3,   # Verb, past tense
            'VBG': 1.4,   # Verb, gerund/present participle
            'VBN': 1.5,   # Verb, past participle
            'VBP': 1.1,   # Verb, present tense
            'VBZ': 1.1,   # Verb, 3rd person singular present
            'JJ': 1.2,    # Adjective
            'JJR': 1.4,   # Adjective, comparative
            'JJS': 1.4,   # Adjective, superlative
            'RB': 1.3,    # Adverb
            'RBR': 1.5,   # Adverb, comparative
            'RBS': 1.5,   # Adverb, superlative
        }
    
    def clean_text(self, text: str) -> str:
        """Clean and normalize text for processing."""
        # Remove extra whitespace and normalize
        text = ' '.join(text.split())
        return text
    
    def tokenize_words(self, text: str) -> List[str]:
        """Tokenize text into words and remove punctuation."""
        # Simple word tokenization
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        return words
    
    def get_word_cefr_level(self, word: str) -> str:
        """
        Get CEFR level for a single word.
        Returns 'unknown' if word is not in database.
        """
        word = word.lower().strip()
        
        # Skip very short words or numbers
        if len(word) < 2 or word.isdigit():
            return 'A1'
        
        # Try exact match first
        if word in self.cefr_words:
            return self.cefr_words[word]
        
        # Try removing common suffixes for better matching
        suffixes = ['ing', 'ed', 's', 'er', 'est', 'ly', 'tion', 'ness', 'ment']
        for suffix in suffixes:
            if word.endswith(suffix) and len(word) > len(suffix) + 2:
                root_word = word[:-len(suffix)]
                if root_word in self.cefr_words:
                    return self.cefr_words[root_word]
                
                # For 'ing' suffix, also try adding 'e' (like 'contemplating' -> 'contemplate')
                if suffix == 'ing':
                    root_with_e = root_word + 'e'
                    if root_with_e in self.cefr_words:
                        return self.cefr_words[root_with_e]
        
        # If not found in database, try OpenAI classification (limited use)
        if self.openai_available and len(word) > 4:  # Only use OpenAI for longer words
            try:
                # Check cache first
                if word in self.openai_cache:
                    return self.openai_cache[word]
                
                # Call OpenAI and cache result
                result = self._classify_word_with_openai(word)
                self.openai_cache[word] = result['level']
                self.definition_cache[word] = result['definition']
                return result['level']
            except Exception as e:
                print(f"OpenAI classification failed for '{word}': {e}")
        
        # If not found, classify based on word length as fallback
        if len(word) <= 4:
            return 'A2'
        elif len(word) <= 6:
            return 'B1'
        elif len(word) <= 8:
            return 'B2'
        else:
            return 'C1'
    
    def get_word_definition(self, word: str) -> str:
        """
        Get definition for a word. Uses cached definitions from OpenAI or provides a basic definition.
        """
        word = word.lower().strip()
        
        # Check if we have a cached definition
        if word in self.definition_cache:
            return self.definition_cache[word]
        
        # Basic definitions for common CEFR words
        basic_definitions = {
            'sophisticated': 'complex and refined; showing great knowledge or experience',
            'philosophical': 'relating to the study of ideas about knowledge, truth, and meaning',
            'contemplation': 'the action of thinking deeply about something',
            'unprecedented': 'never done or known before',
            'circumstances': 'conditions or facts that affect a situation',
            'comprehensive': 'complete and including everything',
            'methodology': 'a system of methods used in a particular area of study',
            'implementation': 'the process of putting a decision or plan into effect'
        }
        
        if word in basic_definitions:
            return basic_definitions[word]
        
        # If no definition available, provide a generic one without recursively calling get_word_cefr_level
        # to avoid infinite loops. Use simple length-based classification.
        if len(word) <= 4:
            return f"A common word used in everyday conversation"
        elif len(word) <= 8:
            return f"An intermediate-level word used in academic or professional contexts"
        else:
            return f"An advanced word used in sophisticated or academic contexts"
    
    def _classify_word_with_openai(self, word: str) -> dict:
        """
        Use OpenAI Assistant to classify a word's CEFR level and get definition when not found in database.
        Returns dict with 'level' and 'definition' keys.
        """
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai.api_key)
            
            # Create a thread
            thread = client.beta.threads.create()
            
            # Add message to thread with request for both classification and definition
            client.beta.threads.messages.create(
                thread_id=thread.id,
                role="user",
                content=f"Classify this word and provide a simple definition: {word}"
            )
            
            # Run the assistant
            run = client.beta.threads.runs.create(
                thread_id=thread.id,
                assistant_id="asst_OuDDy1w8UBEwqOiQ0DSWmAIz"
            )
            
            # Wait for completion with timeout
            import time
            max_wait_time = 10  # Maximum 10 seconds per word
            start_time = time.time()
            
            while run.status in ['queued', 'in_progress']:
                if time.time() - start_time > max_wait_time:
                    print(f"⚠️ OpenAI Assistant timeout for word '{word}' - using fallback")
                    return {
                        'level': 'C1',
                        'definition': 'Advanced vocabulary word'
                    }
                
                time.sleep(0.5)
                run = client.beta.threads.runs.retrieve(
                    thread_id=thread.id,
                    run_id=run.id
                )
            
            if run.status == 'completed':
                # Get the response
                messages = client.beta.threads.messages.list(thread_id=thread.id)
                response_content = messages.data[0].content[0].text.value
                
                # Parse response for level and definition
                lines = response_content.strip().split('\n')
                level = 'C1'  # default
                definition = 'Advanced vocabulary word'  # default
                
                # Extract CEFR level
                for line in lines:
                    line_upper = line.upper()
                    valid_levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
                    for valid_level in valid_levels:
                        if valid_level in line_upper:
                            level = valid_level
                            break
                
                # Extract definition (usually the longest line or after keywords)
                for line in lines:
                    line = line.strip()
                    if len(line) > 20 and not any(lvl in line.upper() for lvl in ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']):
                        # Remove common prefixes
                        for prefix in ['Definition:', 'Meaning:', 'Definition -', 'Meaning -']:
                            if line.startswith(prefix):
                                line = line[len(prefix):].strip()
                        definition = line
                        break
                
                print(f"✅ OpenAI classified '{word}' as {level} with definition")
                return {
                    'level': level,
                    'definition': definition
                }
            else:
                print(f"⚠️ OpenAI Assistant failed for word '{word}' with status: {run.status}")
                return {
                    'level': 'C1',
                    'definition': 'Advanced vocabulary word'
                }
                
        except Exception as e:
            print(f"⚠️ OpenAI API error for word '{word}': {e}")
            return {
                'level': 'C1',
                'definition': 'Advanced vocabulary word'
            }
    
    def analyze_text_complexity(self, text: str) -> Dict:
        """
        Analyze text complexity using statistical features.
        Based on research from CEFR-text-classification repository.
        """
        # Handle sentence tokenization with fallback
        try:
            sentences = nltk.sent_tokenize(text)
        except Exception:
            # Simple sentence tokenization fallback
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]
        
        words = self.tokenize_words(text)
        
        # Basic statistics
        num_sentences = len(sentences)
        num_words = len(words)
        num_chars = len(text)
        
        # Average metrics
        avg_words_per_sentence = num_words / max(num_sentences, 1)
        avg_chars_per_word = sum(len(word) for word in words) / max(num_words, 1)
        
        # POS tagging complexity with fallback
        try:
            pos_tags = nltk.pos_tag(words)
            pos_complexity = sum(self.pos_tags_weights.get(tag, 1.0) for word, tag in pos_tags)
        except Exception:
            # Simple complexity estimation based on word length
            pos_complexity = sum(min(len(word) / 4.0, 2.0) for word in words)
        
        avg_pos_complexity = pos_complexity / max(num_words, 1)
        
        # CEFR level distribution
        word_levels = [self.get_word_cefr_level(word) for word in words]
        level_counts = Counter(word_levels)
        
        return {
            'num_sentences': num_sentences,
            'num_words': num_words,
            'num_chars': num_chars,
            'avg_words_per_sentence': round(avg_words_per_sentence, 2),
            'avg_chars_per_word': round(avg_chars_per_word, 2),
            'avg_pos_complexity': round(avg_pos_complexity, 2),
            'cefr_distribution': dict(level_counts),
            'cefr_percentages': {
                level: round(count / max(num_words, 1) * 100, 1) 
                for level, count in level_counts.items()
            }
        }
    
    def classify_words_in_text(self, text: str, target_level: str = 'B1') -> Dict:
        """
        Classify all words in text and return detailed analysis.
        Filters words based on target CEFR level.
        """
        words = self.tokenize_words(text)
        word_classifications = []
        
        level_order = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2', 'unknown']
        target_index = level_order.index(target_level) if target_level in level_order else 2
        
        for word in words:
            level = self.get_word_cefr_level(word)
            word_level_index = level_order.index(level) if level in level_order else len(level_order) - 1
            
            word_classifications.append({
                'word': word,
                'level': level,
                'is_challenging': word_level_index > target_index,
                'level_index': word_level_index
            })
        
        # Get text complexity analysis
        complexity = self.analyze_text_complexity(text)
        
        # Calculate challenging words percentage
        challenging_words = [w for w in word_classifications if w['is_challenging']]
        challenging_percentage = len(challenging_words) / max(len(words), 1) * 100
        
        return {
            'word_classifications': word_classifications,
            'complexity_analysis': complexity,
            'target_level': target_level,
            'challenging_words_count': len(challenging_words),
            'challenging_percentage': round(challenging_percentage, 1),
            'total_words': len(words),
            'recommended_level': self._recommend_level(complexity['cefr_percentages'])
        }
    
    def _recommend_level(self, cefr_percentages: Dict[str, float]) -> str:
        """
        Recommend appropriate CEFR level for the text based on word distribution.
        """
        # Simple heuristic: if more than 20% of words are at a certain level or above,
        # that's probably too challenging
        
        levels = ['A1', 'A2', 'B1', 'B2', 'C1', 'C2']
        cumulative_difficulty = 0
        
        for level in reversed(levels):
            if level in cefr_percentages:
                cumulative_difficulty += cefr_percentages[level]
                if cumulative_difficulty > 15:  # If more than 15% of words are at this level or higher
                    # Recommend one level below
                    current_index = levels.index(level)
                    if current_index > 0:
                        return levels[current_index - 1]
                    else:
                        return level
        
        return 'A2'  # Default recommendation
    
    def generate_highlighted_html(self, text: str, target_level: str = 'B1') -> str:
        """
        Generate HTML with CEFR-level color coding for words.
        Only highlights words above the target level.
        """
        analysis = self.classify_words_in_text(text, target_level)
        words = text.split()
        
        # Color scheme for CEFR levels
        level_colors = {
            'A1': '#90EE90',    # Light green
            'A2': '#32CD32',    # Green
            'B1': '#FFD700',    # Gold/Yellow
            'B2': '#FFA500',    # Orange
            'C1': '#FF6347',    # Red
            'C2': '#8B0000',    # Dark red
            'unknown': '#808080'  # Gray
        }
        
        highlighted_words = []
        word_index = 0
        
        for word in words:
            # Clean word for classification (remove punctuation)
            clean_word = re.sub(r'[^\w]', '', word.lower())
            
            if clean_word and word_index < len(analysis['word_classifications']):
                classification = analysis['word_classifications'][word_index]
                
                if classification['is_challenging']:
                    color = level_colors.get(classification['level'], '#808080')
                    highlighted_word = f'<span class="cefr-word level-{classification["level"].lower()}" style="background-color: {color}; padding: 2px 4px; border-radius: 3px; cursor: pointer;" data-level="{classification["level"]}" title="CEFR Level: {classification["level"]}">{word}</span>'
                    highlighted_words.append(highlighted_word)
                else:
                    highlighted_words.append(word)
                
                word_index += 1
            else:
                highlighted_words.append(word)
        
        return ' '.join(highlighted_words)


def create_sample_oxford_data():
    """
    Create a sample Oxford CEFR word database CSV file.
    In production, you would download the actual Oxford database.
    """
    sample_data = """word,level,pos,definition
the,A1,DET,used to refer to someone or something that has already been mentioned
a,A1,DET,used before a noun to refer to a single thing or person
cat,A1,NOUN,a small animal that is often kept as a pet
dog,A1,NOUN,an animal that is often kept as a pet
comfortable,A2,ADJ,pleasant to wear sit in etc
beautiful,A2,ADJ,very attractive
contemplating,B2,VERB,thinking about something carefully
implications,B2,NOUN,the possible results or effects of an action
philosophical,C1,ADJ,relating to philosophy or the study of ideas
unprecedented,C1,ADJ,never having happened before
erudite,C2,ADJ,having or showing great knowledge
perspicacious,C2,ADJ,having a ready insight into things"""
    
    os.makedirs('data', exist_ok=True)
    with open('data/oxford_cefr_words.csv', 'w') as f:
        f.write(sample_data)


# Example usage and testing
if __name__ == "__main__":
    # Create sample data
    create_sample_oxford_data()
    
    # Initialize classifier
    classifier = CEFRClassifier()
    
    # Test text
    test_text = "The cat sat on the comfortable armchair, contemplating the philosophical implications of its afternoon nap."
    
    # Analyze text
    analysis = classifier.classify_words_in_text(test_text, target_level='B1')
    
    print("CEFR Analysis Results:")
    print(f"Target Level: {analysis['target_level']}")
    print(f"Total Words: {analysis['total_words']}")
    print(f"Challenging Words: {analysis['challenging_words_count']} ({analysis['challenging_percentage']}%)")
    print(f"Recommended Level: {analysis['recommended_level']}")
    print("\nWord Classifications:")
    
    for word_info in analysis['word_classifications']:
        if word_info['is_challenging']:
            print(f"  {word_info['word']} -> {word_info['level']} (challenging)")
    
    # Generate highlighted HTML
    highlighted_html = classifier.generate_highlighted_html(test_text, 'B1')
    print(f"\nHighlighted HTML:\n{highlighted_html}")
    
    # Complexity analysis
    complexity = analysis['complexity_analysis']
    print(f"\nComplexity Analysis:")
    print(f"  Average words per sentence: {complexity['avg_words_per_sentence']}")
    print(f"  Average characters per word: {complexity['avg_chars_per_word']}")
    print(f"  POS complexity score: {complexity['avg_pos_complexity']}")
    print(f"  CEFR distribution: {complexity['cefr_percentages']}") 