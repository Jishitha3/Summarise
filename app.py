import streamlit as st
import os
import tempfile
import time
from datetime import datetime
from dotenv import load_dotenv

# Import our custom modules
from services.transcription_service import TranscriptionService
from services.summarization_service import SummarizationService
from utils.audio_processor import AudioProcessor
from utils.file_validator import FileValidator

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="Meeting Transcription & Summarization",
    page_icon="🎤",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #1f77b4;
        margin-bottom: 30px;
    }
    .upload-section {
        border: 2px dashed #cccccc;
        border-radius: 10px;
        padding: 20px;
        text-align: center;
        margin: 20px 0;
    }
    .result-section {
        background-color: #f8f9fa;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
        color: #333333;
        border: 1px solid #dee2e6;
    }
    .action-item {
        background-color: #fff3cd;
        padding: 10px;
        border-left: 4px solid #ffc107;
        margin: 5px 0;
        border-radius: 5px;
        color: #856404;
    }
    .key-decision {
        background-color: #d1ecf1;
        padding: 10px;
        border-left: 4px solid #17a2b8;
        margin: 5px 0;
        border-radius: 5px;
        color: #0c5460;
    }
    .participant {
        background-color: #d4edda;
        padding: 5px 10px;
        border-radius: 15px;
        margin: 2px;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

def initialize_services():
    """Initialize the transcription and summarization services"""
    try:
        # Initialize with local Whisper (free!)
        whisper_model = os.getenv("WHISPER_MODEL", "small")
        transcription_service = TranscriptionService(model_size=whisper_model)
        summarization_service = SummarizationService()
        audio_processor = AudioProcessor()
        file_validator = FileValidator()
        return transcription_service, summarization_service, audio_processor, file_validator
    except Exception as e:
        st.error(f"Failed to initialize services: {str(e)}")
        st.stop()

def main():
    """Main application function"""
    
    # Header
    st.markdown("<h1 class='main-header'>🎤 Meeting Transcription & Summarization</h1>", unsafe_allow_html=True)
    st.markdown("Upload your meeting audio and get AI-powered transcription and intelligent summaries with action items!")
    
    # Initialize services
    transcription_service, summarization_service, audio_processor, file_validator = initialize_services()
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key status - Only Gemini needed now!
        gemini_key = os.getenv("GEMINI_API_KEY")
        
        st.subheader("API Status")
        st.success("✅ Local Whisper (FREE!) - No API key needed")
        
        if gemini_key and gemini_key != "your_gemini_api_key_here":
            st.success("✅ Gemini API Key configured")
        else:
            st.error("❌ Gemini API Key missing")
            st.info("Add your Gemini API key to .env file")
        
        st.divider()
        
        # Whisper model selection
        st.subheader("🎤 Whisper Model")
        available_models = ['tiny', 'base', 'small', 'medium', 'large']
        current_model = transcription_service.model_size
        
        model_info = transcription_service.get_model_info()
        st.info(f"Current: **{current_model}** ({model_info['model_details'].get('size', 'Unknown size')})")
        st.info(f"Device: **{model_info['device']}**")
        
        # Model performance info
        with st.expander("Model Comparison"):
            for model, info in model_info['all_models'].items():
                status = "🔹" if model == current_model else "⚪"
                st.write(f"{status} **{model}**: {info['size']} - {info['speed']} - {info['accuracy']}")
        
        st.divider()
        
        # Processing options
        st.subheader("Processing Options")
        include_timestamps = st.checkbox("Include timestamps", value=False)
        detailed_summary = st.checkbox("Detailed summary", value=True)
        extract_participants = st.checkbox("Extract participants", value=True)
        
        st.divider()
        
        # Supported formats
        st.subheader("Supported Formats")
        st.info("MP3, WAV, M4A, FLAC, OGG, AAC")
        st.info("Max size: 100MB (local processing)")
        st.info("💡 No API costs - completely FREE!")
        
        # Show estimated processing time
        if 'last_duration' in st.session_state:
            duration = st.session_state.last_duration
            estimated_time = transcription_service.estimate_processing_time(duration)
            st.info(f"⏱️ Est. processing time: {estimated_time}")
    
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📁 Upload Audio File")
        
        uploaded_file = st.file_uploader(
            "Choose an audio file",
            type=['mp3', 'wav', 'm4a', 'flac', 'ogg'],
            help="Upload your meeting audio file (max 25MB)"
        )
        
        if uploaded_file is not None:
            # File validation
            if file_validator.validate_uploaded_file(uploaded_file):
                st.success(f"✅ File uploaded: {uploaded_file.name}")
                
                # Display file info
                file_size_mb = len(uploaded_file.getvalue()) / (1024 * 1024)
                st.info(f"File size: {file_size_mb:.2f} MB")
                
                # Store duration for estimation
                if hasattr(uploaded_file, 'name'):
                    # Rough estimation: 1MB ≈ 1 minute for audio
                    estimated_duration = file_size_mb * 60
                    st.session_state.last_duration = estimated_duration
                
                # Audio player
                st.audio(uploaded_file)
                
                # Process button
                if st.button("🚀 Process Meeting", type="primary", use_container_width=True, key="process_meeting_btn"):
                    process_meeting(
                        uploaded_file,
                        transcription_service,
                        summarization_service,
                        audio_processor,
                        include_timestamps,
                        detailed_summary,
                        extract_participants
                    )
            else:
                st.error("❌ Invalid file format or size")
    
    with col2:
        st.header("📊 Recent Results")
        
        # Display session state results if available
        if 'last_result' in st.session_state:
            display_results(st.session_state.last_result)
        else:
            st.info("No recent results. Upload and process an audio file to see results here.")

def process_meeting(uploaded_file, transcription_service, summarization_service, audio_processor, include_timestamps, detailed_summary, extract_participants):
    """Process the uploaded meeting audio file"""
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Save uploaded file
        status_text.text("💾 Saving uploaded file...")
        progress_bar.progress(10)
        
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            temp_file_path = tmp_file.name
        
        # Step 2: Validate and process audio
        status_text.text("🔊 Processing audio file...")
        progress_bar.progress(20)
        
        audio_info = audio_processor.get_audio_info(temp_file_path)
        
        # Step 3: Transcribe audio
        status_text.text("🎤 Transcribing audio with Local Whisper (FREE!)...")
        progress_bar.progress(40)
        
        if include_timestamps:
            transcript_data = transcription_service.transcribe_with_timestamps(temp_file_path)
            transcript = transcript_data['text']
        else:
            transcript = transcription_service.transcribe(temp_file_path)
        
        progress_bar.progress(70)
        
        # Step 4: Generate summary
        status_text.text("🧠 Generating summary with Gemini...")
        progress_bar.progress(80)
        
        summary_data = summarization_service.generate_summary(
            transcript,
            detailed=detailed_summary,
            extract_participants=extract_participants
        )
        
        progress_bar.progress(100)
        status_text.text("✅ Processing complete!")
        
        # Compile results
        result = {
            'filename': uploaded_file.name,
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'transcript': transcript,
            'summary': summary_data['summary'],
            'key_decisions': summary_data['key_decisions'],
            'action_items': summary_data['action_items'],
            'participants': summary_data.get('participants', []),
            'audio_info': audio_info
        }
        
        # Store in session state
        st.session_state.last_result = result
        
        # Clean up temporary file
        os.unlink(temp_file_path)
        
        # Display results
        st.success("🎉 Meeting processed successfully!")
        display_results(result)
        
    except Exception as e:
        st.error(f"❌ Processing failed: {str(e)}")
        # Clean up on error
        if 'temp_file_path' in locals():
            try:
                os.unlink(temp_file_path)
            except:
                pass

def display_results(result):
    """Display the processing results"""
    
    st.markdown("---")
    st.header("📋 Results")
    
    # Tabs for different sections
    tab1, tab2, tab3, tab4 = st.tabs(["📝 Transcript", "📊 Summary", "✅ Action Items", "🎯 Key Decisions"])
    
    with tab1:
        st.subheader("Meeting Transcript")
        st.markdown(f"**File:** {result['filename']}")
        st.markdown(f"**Processed:** {result['timestamp']}")
        
        if 'audio_info' in result and result['audio_info']:
            audio_info = result['audio_info']
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Duration", f"{audio_info.get('duration_seconds', 0):.1f}s")
            with col2:
                st.metric("Sample Rate", f"{audio_info.get('frame_rate', 0)} Hz")
            with col3:
                st.metric("Channels", audio_info.get('channels', 0))
        
        st.markdown("### Transcript")
        st.markdown(f'<div class="result-section" style="background-color: #ffffff; color: #000000; border: 1px solid #dee2e6;">{result["transcript"]}</div>', unsafe_allow_html=True)
    
    with tab2:
        st.subheader("Meeting Summary")
        st.markdown(f'<div class="result-section" style="background-color: #ffffff; color: #000000; border: 1px solid #dee2e6;">{result["summary"]}</div>', unsafe_allow_html=True)
        
        if result.get('participants'):
            st.subheader("👥 Participants")
            for participant in result['participants']:
                st.markdown(f'<span class="participant">{participant}</span>', unsafe_allow_html=True)
    
    with tab3:
        st.subheader("Action Items")
        if result['action_items']:
            for i, item in enumerate(result['action_items'], 1):
                if isinstance(item, dict):
                    st.markdown(f'''
                    <div class="action-item">
                        <strong>#{i}: {item.get('task', item)}</strong><br>
                        {f"👤 Assignee: {item['assignee']}<br>" if item.get('assignee') else ""}
                        {f"📅 Deadline: {item['deadline']}<br>" if item.get('deadline') else ""}
                        {f"⚠️ Priority: {item['priority']}" if item.get('priority') else ""}
                    </div>
                    ''', unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="action-item"><strong>#{i}:</strong> {item}</div>', unsafe_allow_html=True)
        else:
            st.info("No action items identified in this meeting.")
    
    with tab4:
        st.subheader("Key Decisions")
        if result['key_decisions']:
            for i, decision in enumerate(result['key_decisions'], 1):
                st.markdown(f'<div class="key-decision"><strong>#{i}:</strong> {decision}</div>', unsafe_allow_html=True)
        else:
            st.info("No key decisions identified in this meeting.")
    
    # Download options
    st.markdown("---")
    st.subheader("📥 Download Results")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Download Transcript", key="download_transcript_btn"):
            st.download_button(
                label="Download as TXT",
                data=result['transcript'],
                file_name=f"transcript_{result['filename']}.txt",
                mime="text/plain",
                key="download_transcript_file"
            )
    
    with col2:
        if st.button("📊 Download Summary", key="download_summary_btn"):
            summary_text = f"""Meeting Summary - {result['filename']}
Processed: {result['timestamp']}

SUMMARY:
{result['summary']}

KEY DECISIONS:
{chr(10).join(f"• {decision}" for decision in result['key_decisions'])}

ACTION ITEMS:
{chr(10).join(f"• {item if isinstance(item, str) else item.get('task', str(item))}" for item in result['action_items'])}

PARTICIPANTS:
{chr(10).join(f"• {participant}" for participant in result.get('participants', []))}
"""
            st.download_button(
                label="Download as TXT",
                data=summary_text,
                file_name=f"summary_{result['filename']}.txt",
                mime="text/plain",
                key="download_summary_file"
            )
    
    with col3:
        if st.button("📋 Download All", key="download_all_btn"):
            all_text = f"""COMPLETE MEETING REPORT - {result['filename']}
Processed: {result['timestamp']}

{'='*50}
TRANSCRIPT
{'='*50}
{result['transcript']}

{'='*50}
SUMMARY
{'='*50}
{result['summary']}

{'='*50}
KEY DECISIONS
{'='*50}
{chr(10).join(f"• {decision}" for decision in result['key_decisions'])}

{'='*50}
ACTION ITEMS
{'='*50}
{chr(10).join(f"• {item if isinstance(item, str) else item.get('task', str(item))}" for item in result['action_items'])}

{'='*50}
PARTICIPANTS
{'='*50}
{chr(10).join(f"• {participant}" for participant in result.get('participants', []))}
"""
            st.download_button(
                label="Download Complete Report",
                data=all_text,
                file_name=f"meeting_report_{result['filename']}.txt",
                mime="text/plain",
                key="download_all_file"
            )

if __name__ == "__main__":
    main()
