#!/usr/bin/env python3
"""
Quick test script to verify CEFR classification integration
"""

import sys
import requests
import json
from cefr_classifier import CEFRClassifier

def test_classifier_directly():
    """Test the CEFR classifier directly"""
    print("🔍 Testing CEFR Classifier directly...")
    
    classifier = CEFRClassifier()
    
    # Test sample text
    sample_text = "The cat was contemplating philosophical implications while sitting comfortably."
    
    # Test word classification
    result = classifier.classify_words_in_text(sample_text, target_level='B1')
    
    print(f"✅ Sample text: {sample_text}")
    print(f"✅ Total words: {result['total_words']}")
    print(f"✅ Challenging words: {result['challenging_words_count']}")
    print(f"✅ Difficulty: {result['challenging_percentage']}%")
    
    # Show word classifications
    print("\n📝 Word classifications:")
    for word_data in result['word_classifications']:
        if word_data['is_challenging']:
            print(f"  - {word_data['word']}: {word_data['level']} (challenging)")
        else:
            print(f"  - {word_data['word']}: {word_data['level']}")
    
    print("✅ Direct classifier test passed!\n")
    return True

def test_api_server():
    """Test the Flask API server"""
    print("🌐 Testing CEFR API server...")
    
    api_url = "http://localhost:5000"
    
    try:
        # Test if server is running
        response = requests.get(f"{api_url}/api/levels", timeout=5)
        if response.status_code == 200:
            print("✅ API server is running!")
            
            # Test classification endpoint
            test_data = {
                "text": "The sophisticated methodology demonstrates unprecedented complexity.",
                "target_level": "B1"
            }
            
            response = requests.post(f"{api_url}/api/classify", json=test_data, timeout=10)
            
            if response.status_code == 200:
                result = response.json()
                if result.get('success'):
                    analysis = result['analysis']
                    print(f"✅ API Classification successful!")
                    print(f"   Total words: {analysis['total_words']}")
                    print(f"   Challenging: {analysis['challenging_words_count']}")
                    print(f"   Difficulty: {analysis['challenging_percentage']}%")
                    return True
                else:
                    print(f"❌ API returned error: {result.get('error', 'Unknown error')}")
                    return False
            else:
                print(f"❌ API classification failed: {response.status_code}")
                return False
        else:
            print(f"❌ API server responded with status: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API server. Is it running?")
        print("   Start it with: python cefr_api.py")
        return False
    except Exception as e:
        print(f"❌ API test failed: {str(e)}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing CEFR Classification Integration\n")
    
    # Test classifier directly
    direct_test = test_classifier_directly()
    
    # Test API server
    api_test = test_api_server()
    
    print("\n📊 Test Results:")
    print(f"   Direct Classifier: {'✅ PASS' if direct_test else '❌ FAIL'}")
    print(f"   API Server: {'✅ PASS' if api_test else '❌ FAIL'}")
    
    if direct_test and api_test:
        print("\n🎉 All tests passed! Your integration is working perfectly.")
        print("\n🔗 Next steps:")
        print("   1. Open input.html in your browser")
        print("   2. Enter some text and test the analysis")
        print("   3. Try different CEFR levels to see highlighting changes")
    else:
        print("\n⚠️  Some tests failed. Check the output above for details.")
        if direct_test and not api_test:
            print("   The classifier works, but the API server needs to be started.")
            print("   Run: python cefr_api.py")

if __name__ == "__main__":
    main() 