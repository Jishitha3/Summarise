# Meeting Transcription & Summarization Web App

A powerful web application built with Streamlit that transcribes meeting audio files using **LOCAL** OpenAI Whisper (completely FREE) and generates intelligent summaries with action items using Google Gemini.

## Video link 
- https://drive.google.com/file/d/145018fjHNhA9lGJvUB6HIds7xLK71Qul/view?usp=sharing

## 🎯 Features

- **🎤 Audio Transcription**: High-accuracy transcription using **LOCAL** OpenAI Whisper (100% FREE)
- **🧠 AI Summarization**: Intelligent meeting summaries using Google Gemini
- **✅ Action Items**: Automatically extracts tasks, assignees, and deadlines
- **🎯 Key Decisions**: Highlights important decisions made during meetings
- **👥 Participant Detection**: Identifies meeting participants mentioned by name
- **📊 Interactive Web UI**: Clean, intuitive Streamlit interface
- **📥 Easy Downloads**: Export transcripts, summaries, and reports
- **🔊 Multiple Formats**: Supports MP3, WAV, M4A, FLAC, OGG, AAC

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- Google Gemini API key (for summarization)
- **NO OpenAI API key needed** - Uses local Whisper (FREE!)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd meeting-transcription-app
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   cp .env.example .env
   ```
   
   Edit the `.env` file and add your Gemini API key:
   ```env
   # OPENAI_API_KEY is NO LONGER REQUIRED - Using Local Whisper (FREE!)
   GEMINI_API_KEY=your_gemini_api_key_here
   ```

4. **Run the application**
   ```bash
   streamlit run app.py
   ```
   
   Or use the demo script:
   ```bash
   ./run_demo.sh
   ```

5. **Open your browser**
   Navigate to `http://localhost:8501`

## 🔑 API Keys Setup

### ~~OpenAI API Key~~ (NO LONGER NEEDED!)
✅ **Transcription is now completely FREE** using local Whisper model!

### Gemini API Key
1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file as `GEMINI_API_KEY`

## 📖 Usage Guide

### 1. Upload Audio File
- Drag and drop or click to select your meeting audio file
- Supported formats: MP3, WAV, M4A, FLAC, OGG, AAC
- Maximum file size: 25MB
- Maximum duration: 1 hour

### 2. Configure Processing Options
Use the sidebar to customize:
- **Whisper Model**: Choose model size (tiny, base, small, medium, large)
- **Include timestamps**: Add time markers to transcription
- **Detailed summary**: Generate comprehensive vs. concise summaries
- **Extract participants**: Identify meeting participants by name

### 3. Process Meeting
Click "🚀 Process Meeting" to:
1. Transcribe audio using **LOCAL** OpenAI Whisper (FREE!)
2. Generate summary using Google Gemini
3. Extract action items and key decisions
4. Identify participants and topics

### 4. View Results
Results are organized in tabs:
- **📝 Transcript**: Full meeting transcription
- **📊 Summary**: AI-generated meeting summary
- **✅ Action Items**: Tasks with assignees and deadlines
- **🎯 Key Decisions**: Important decisions made

### 5. Download Results
Export your results as:
- Text transcript
- Summary report
- Complete meeting report

## 🏗️ Project Structure

```
meeting-transcription-app/
├── app.py                          # Main Streamlit application
├── requirements.txt                # Python dependencies
├── .env.example                   # Environment variables template
├── README.md                      # This file
├── run_demo.sh                    # Demo script
├── test_setup.py                  # Setup verification script
├── .github/
│   └── copilot-instructions.md   # Project instructions
├── services/
│   ├── __init__.py
│   ├── transcription_service.py  # OpenAI Whisper integration
│   └── summarization_service.py  # Google Gemini integration
└── utils/
    ├── __init__.py
    ├── audio_processor.py         # Audio file processing
    └── file_validator.py          # File validation utilities
```

## 🔧 Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `GEMINI_API_KEY` | Google Gemini API key | Yes |
| `WHISPER_MODEL` | Local Whisper model size (tiny, base, small, medium, large) | No |
| `WHISPER_DEVICE` | Processing device (auto, cpu, cuda) | No |
| `MAX_UPLOAD_SIZE` | Maximum file size (default: 100MB) | No |
| `SUPPORTED_FORMATS` | Comma-separated audio formats | No |

### Audio File Limits

- **File Size**: Maximum 100MB (increased for local processing)
- **Duration**: Maximum 1 hour (adjustable in config)
- **Formats**: MP3, WAV, M4A, FLAC, OGG, AAC
- **Quality**: Minimum 16kHz sample rate recommended

## 🛠️ Development

### Testing the Setup

```bash
python test_setup.py
```

This will verify:
- All dependencies are installed
- Services can be initialized
- File validation works
- API key configuration

### Running in Development Mode

```bash
# Install development dependencies
pip install -r requirements.txt

# Run with debug mode
streamlit run app.py --logger.level=debug
```

## 💰 Cost Estimation

### ~~OpenAI Whisper Pricing~~ (NO LONGER APPLICABLE!)
✅ **Transcription is now 100% FREE** using local Whisper model!

### Google Gemini Pricing
- Free tier: 1500 requests per day
- Very generous limits for meeting summaries

### Total Cost Example
- 30-minute meeting: **$0.00** for transcription + **FREE** for summarization (within limits)
- **Essentially FREE for most users!**

## 🔒 Security & Privacy

- **API Keys**: Store securely in environment variables
- **File Processing**: Temporary files are automatically cleaned up
- **No Data Storage**: Audio files and transcripts are not permanently stored
- **Local Processing**: All processing happens on your machine

## 🚀 Demo

To run a quick demo:

```bash
./run_demo.sh
```

This will:
1. Check your environment setup
2. Verify API keys are configured
3. Start the Streamlit application
4. Open it in your browser

## 🐛 Troubleshooting

### Common Issues

**1. "API key not found" error**
- Check your `.env` file exists in the project root
- Verify API keys are correctly set
- Restart the application after adding keys

**2. "File too large" error**
- Ensure file is under 25MB
- Consider compressing audio or splitting long recordings

**3. "Unsupported format" error**
- Convert to supported format (MP3, WAV, etc.)
- Check file extension is correct

**4. "Processing failed" error**
- Check internet connection
- Verify API keys are valid and have sufficient credits
- Try with a smaller/shorter audio file

### Debug Mode
```bash
streamlit run app.py --logger.level=debug
```

## 📝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 🙏 Acknowledgments

- [OpenAI Whisper](https://openai.com/research/whisper) for excellent speech recognition
- [Google Gemini](https://ai.google.dev/) for powerful language understanding
- [Streamlit](https://streamlit.io/) for the amazing web framework
- [PyDub](https://pydub.com/) for audio processing capabilities

---

**Made with ❤️ for better meeting productivity**
