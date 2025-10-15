#!/bin/bash

# Demo script for Meeting Transcription & Summarization App
echo "🎤 Meeting Transcription & Summarization Demo"
echo "=============================================="
echo ""

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo "❌ Virtual environment not found. Please run setup first."
    exit 1
fi

# Check if .env file exists
if [ ! -f ".env" ]; then
    echo "⚠️  Environment file not found. Copying from template..."
    cp .env.example .env
    echo "📝 Please edit .env file and add your API keys:"
    echo "   - OPENAI_API_KEY (for Whisper transcription)"
    echo "   - GEMINI_API_KEY (for AI summarization)"
    echo ""
fi

# Start the Streamlit app
echo "🚀 Starting the Meeting Transcription App..."
echo "📱 The app will open in your browser at: http://localhost:8501"
echo ""
echo "Features available:"
echo "  ✅ Upload meeting audio files (MP3, WAV, M4A, etc.)"
echo "  ✅ AI transcription with OpenAI Whisper"
echo "  ✅ Intelligent summarization with Google Gemini"
echo "  ✅ Action items extraction"
echo "  ✅ Key decisions highlighting"
echo "  ✅ Download transcripts and reports"
echo ""
echo "Press Ctrl+C to stop the application"
echo ""

# Run the app
.venv/bin/streamlit run app.py
