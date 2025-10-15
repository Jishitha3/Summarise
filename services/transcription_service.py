import whisper
import os
import tempfile
import logging
import torch
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class TranscriptionService:
    """Service for transcribing audio using Local Whisper (Free)"""
    
    def __init__(self, model_size="small"):
        """
        Initialize the transcription service with local Whisper
        
        Args:
            model_size: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
                       'small' is a good balance of speed and accuracy
        """
        self.model_size = model_size
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        
        logger.info(f"TranscriptionService initialized with model: {model_size}, device: {self.device}")
        self._load_model()
    
    def _load_model(self):
        """Load the Whisper model (lazy loading)"""
        try:
            if self.model is None:
                logger.info(f"Loading Whisper {self.model_size} model...")
                self.model = whisper.load_model(self.model_size, device=self.device)
                logger.info(f"Whisper {self.model_size} model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {str(e)}")
            raise Exception(f"Failed to load Whisper model: {str(e)}")
    
    def transcribe(self, audio_file_path: str, language: Optional[str] = None) -> str:
        """
        Transcribe audio file using local Whisper
        
        Args:
            audio_file_path: Path to the audio file
            language: Optional language code (e.g., 'en', 'es', 'fr')
        
        Returns:
            Transcribed text
        """
        try:
            self._load_model()
            
            # Transcribe with Whisper
            result = self.model.transcribe(
                audio_file_path,
                language=language,
                verbose=False,
                fp16=False  # Use fp32 for better compatibility
            )
            
            transcript = result["text"].strip()
            logger.info(f"Successfully transcribed audio file: {audio_file_path}")
            logger.info(f"Detected language: {result.get('language', 'unknown')}")
            
            return transcript
                
        except Exception as e:
            logger.error(f"Transcription failed for {audio_file_path}: {str(e)}")
            raise Exception(f"Transcription failed: {str(e)}")
    
    def transcribe_with_timestamps(self, audio_file_path: str, language: Optional[str] = None) -> Dict[str, Any]:
        """
        Transcribe audio with timestamp information
        
        Args:
            audio_file_path: Path to the audio file
            language: Optional language code
        
        Returns:
            Dictionary containing transcript and segments with timestamps
        """
        try:
            self._load_model()
            
            # Transcribe with detailed output
            result = self.model.transcribe(
                audio_file_path,
                language=language,
                verbose=True,
                fp16=False,
                word_timestamps=True
            )
            
            # Format segments for consistency
            formatted_segments = []
            for segment in result.get("segments", []):
                formatted_segments.append({
                    "start": segment.get("start", 0),
                    "end": segment.get("end", 0),
                    "text": segment.get("text", "").strip()
                })
            
            return {
                "text": result["text"].strip(),
                "segments": formatted_segments,
                "language": result.get("language", "unknown"),
                "duration": self._get_audio_duration(audio_file_path)
            }
                
        except Exception as e:
            logger.error(f"Transcription with timestamps failed for {audio_file_path}: {str(e)}")
            raise Exception(f"Transcription failed: {str(e)}")
    
    def _get_audio_duration(self, file_path: str) -> float:
        """Get audio duration using librosa"""
        try:
            import librosa
            y, sr = librosa.load(file_path)
            return len(y) / sr
        except ImportError:
            logger.warning("Librosa not available for duration calculation")
            return 0.0
        except Exception as e:
            logger.warning(f"Could not get audio duration: {str(e)}")
            return 0.0
    
    def validate_audio_file(self, file_path: str) -> bool:
        """
        Validate if the audio file is suitable for transcription
        
        Args:
            file_path: Path to the audio file
        
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check if file exists and is readable
            if not os.path.exists(file_path):
                logger.error(f"File does not exist: {file_path}")
                return False
            
            # Check file size (reasonable limit for local processing)
            file_size = os.path.getsize(file_path)
            max_size = 100 * 1024 * 1024  # 100MB for local processing
            
            if file_size > max_size:
                logger.error(f"File too large: {file_size} bytes (max: {max_size})")
                return False
            
            # Try to get duration
            duration = self._get_audio_duration(file_path)
            if duration > 3600:  # 1 hour limit
                logger.warning(f"Long audio file: {duration:.1f} seconds")
            
            return True
            
        except Exception as e:
            logger.error(f"Audio file validation failed: {str(e)}")
            return False
    
    def get_supported_formats(self) -> list:
        """Get list of supported audio formats"""
        return ['mp3', 'wav', 'm4a', 'flac', 'ogg', 'aac', 'mp4', 'webm']
    
    def get_available_models(self) -> list:
        """Get list of available Whisper models"""
        return ['tiny', 'base', 'small', 'medium', 'large']
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model"""
        model_info = {
            'tiny': {'size': '39 MB', 'speed': 'Very Fast', 'accuracy': 'Basic'},
            'base': {'size': '74 MB', 'speed': 'Fast', 'accuracy': 'Good'},
            'small': {'size': '244 MB', 'speed': 'Medium', 'accuracy': 'Better'},
            'medium': {'size': '769 MB', 'speed': 'Slow', 'accuracy': 'High'},
            'large': {'size': '1550 MB', 'speed': 'Very Slow', 'accuracy': 'Best'}
        }
        
        return {
            'current_model': self.model_size,
            'device': self.device,
            'model_details': model_info.get(self.model_size, {}),
            'all_models': model_info
        }
    
    def change_model(self, model_size: str):
        """
        Change the Whisper model
        
        Args:
            model_size: New model size to use
        """
        if model_size in self.get_available_models():
            self.model_size = model_size
            self.model = None  # Force reload
            logger.info(f"Model changed to: {model_size}")
            self._load_model()
        else:
            raise ValueError(f"Invalid model size: {model_size}")
    
    def estimate_processing_time(self, duration_seconds: float) -> str:
        """
        Estimate processing time based on audio duration and model
        
        Args:
            duration_seconds: Audio duration in seconds
        
        Returns:
            Estimated processing time as string
        """
        # Rough estimates based on model size (CPU)
        speed_multipliers = {
            'tiny': 0.1,    # Very fast
            'base': 0.2,    # Fast  
            'small': 0.3,   # Medium
            'medium': 0.5,  # Slow
            'large': 0.8    # Very slow
        }
        
        # GPU is typically 3-5x faster
        multiplier = speed_multipliers.get(self.model_size, 0.3)
        if self.device == "cuda":
            multiplier *= 0.3
        
        estimated_time = duration_seconds * multiplier
        
        if estimated_time < 60:
            return f"{int(estimated_time)} seconds"
        elif estimated_time < 3600:
            minutes = int(estimated_time / 60)
            seconds = int(estimated_time % 60)
            return f"{minutes}m {seconds}s"
        else:
            hours = int(estimated_time / 3600)
            minutes = int((estimated_time % 3600) / 60)
            return f"{hours}h {minutes}m"
