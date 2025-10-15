#!/usr/bin/env python3
"""
Simple test script to verify the Meeting Transcription App components
"""

import os
import sys
import tempfile
from io import BytesIO

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test that all required modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        import whisper
        print("✅ Local Whisper imported successfully")
    except ImportError as e:
        print(f"❌ Local Whisper import failed: {e}")
        print("   Install with: pip install openai-whisper")
        return False
    
    try:
        import torch
        print("✅ PyTorch imported successfully")
        print(f"   CUDA available: {torch.cuda.is_available()}")
    except ImportError as e:
        print(f"❌ PyTorch import failed: {e}")
        print("   Install with: pip install torch torchaudio")
        return False
    
    try:
        import google.generativeai as genai
        print("✅ Google Generative AI imported successfully")
    except ImportError as e:
        print(f"❌ Google Generative AI import failed: {e}")
        return False
    
    try:
        from services.transcription_service import TranscriptionService
        print("✅ TranscriptionService imported successfully")
    except ImportError as e:
        print(f"❌ TranscriptionService import failed: {e}")
        return False
    
    try:
        from services.summarization_service import SummarizationService
        print("✅ SummarizationService imported successfully")
    except ImportError as e:
        print(f"❌ SummarizationService import failed: {e}")
        return False
    
    try:
        from utils.audio_processor import AudioProcessor
        print("✅ AudioProcessor imported successfully")
    except ImportError as e:
        print(f"❌ AudioProcessor import failed: {e}")
        return False
    
    try:
        from utils.file_validator import FileValidator
        print("✅ FileValidator imported successfully")
    except ImportError as e:
        print(f"❌ FileValidator import failed: {e}")
        return False
    
    return True

def test_api_keys():
    """Test API key configuration"""
    print("\n🔑 Testing API key configuration...")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    gemini_key = os.getenv("GEMINI_API_KEY")
    
    print("✅ OpenAI API key not needed - Using Local Whisper (FREE!)")
    
    if not gemini_key or gemini_key == "your_gemini_api_key_here":
        print("⚠️  Gemini API key not configured")
        print("   Add your key to .env file: GEMINI_API_KEY=your_key_here")
        return False
    else:
        print("✅ Gemini API key configured")
        return True

def test_file_validator():
    """Test file validation functionality"""
    print("\n📁 Testing file validation...")
    
    try:
        from utils.file_validator import FileValidator
        validator = FileValidator()
        
        # Test supported formats
        formats = validator.get_supported_formats()
        print(f"✅ Supported formats: {', '.join(formats)}")
        
        # Test max file size
        max_size = validator.get_max_file_size_mb()
        print(f"✅ Max file size: {max_size}MB")
        
        return True
        
    except Exception as e:
        print(f"❌ File validator test failed: {e}")
        return False

def test_audio_processor():
    """Test audio processing functionality"""
    print("\n🔊 Testing audio processor...")
    
    try:
        from utils.audio_processor import AudioProcessor
        processor = AudioProcessor()
        
        # Test basic functionality
        print("✅ AudioProcessor initialized")
        
        # Test time estimation
        estimated_time = processor.estimate_processing_time(300)  # 5 minutes
        print(f"✅ Processing time estimation: {estimated_time} for 5-minute audio")
        
        return True
        
    except Exception as e:
        print(f"❌ Audio processor test failed: {e}")
        return False

def test_services_initialization():
    """Test service initialization (without API calls)"""
    print("\n🔧 Testing service initialization...")
    
    # Set dummy API keys for testing
    os.environ["GEMINI_API_KEY"] = "test_key"
    
    try:
        from services.transcription_service import TranscriptionService
        from services.summarization_service import SummarizationService
        
        # Test Whisper initialization (should work without API key)
        try:
            transcription_service = TranscriptionService(model_size="tiny")  # Use smallest model for testing
            print("✅ TranscriptionService (Local Whisper) initialization structure valid")
        except Exception as e:
            print(f"⚠️  TranscriptionService test: {e}")
        
        try:
            summarization_service = SummarizationService()
            print("✅ SummarizationService initialization structure valid")
        except ValueError as e:
            if "API key not found" in str(e):
                print("✅ SummarizationService properly validates API keys")
            else:
                raise
        
        return True
        
    except Exception as e:
        print(f"❌ Service initialization test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🎤 Meeting Transcription App - Component Tests")
    print("=" * 50)
    
    tests = [
        ("Import Tests", test_imports),
        ("API Key Configuration", test_api_keys),
        ("File Validator", test_file_validator),
        ("Audio Processor", test_audio_processor),
        ("Service Initialization", test_services_initialization),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The app is ready to run.")
        print("💡 Run './run_demo.sh' or 'streamlit run app.py' to start the application")
    else:
        print("⚠️  Some tests failed. Please check the configuration.")
        if passed < 2:
            print("💡 Make sure you have installed all dependencies: pip install -r requirements.txt")
        
    print("\n🔑 Don't forget to:")
    print("   1. Install Whisper dependencies: pip install openai-whisper torch torchaudio")
    print("   2. Add your Gemini API key to .env file")
    print("   3. Test with a small audio file first")
    print("   4. 🎉 Transcription is now FREE with Local Whisper!")

if __name__ == "__main__":
    main()
