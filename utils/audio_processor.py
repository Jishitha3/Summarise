import os
import tempfile
import logging
from typing import Optional, Dict, Any
try:
    from pydub import AudioSegment
    HAS_PYDUB = True
except ImportError:
    HAS_PYDUB = False
    
try:
    import librosa
    HAS_LIBROSA = True
except ImportError:
    HAS_LIBROSA = False

logger = logging.getLogger(__name__)

class AudioProcessor:
    """Handle audio file processing and analysis"""
    
    SUPPORTED_FORMATS = ['mp3', 'wav', 'm4a', 'flac', 'ogg', 'aac']
    MAX_FILE_SIZE = 25 * 1024 * 1024  # 25MB (OpenAI Whisper limit)
    MAX_DURATION = 3600  # 1 hour in seconds
    
    def __init__(self):
        """Initialize the audio processor"""
        self.temp_dir = tempfile.gettempdir()
        logger.info("AudioProcessor initialized")
        
        if not HAS_PYDUB:
            logger.warning("PyDub not available - audio analysis features limited")
        if not HAS_LIBROSA:
            logger.warning("Librosa not available - advanced audio analysis not available")
    
    def get_audio_info(self, file_path: str) -> Dict[str, Any]:
        """
        Get comprehensive audio file information
        
        Args:
            file_path: Path to audio file
        
        Returns:
            Dictionary with audio information
        """
        info = {
            "file_size_mb": 0,
            "duration_seconds": 0,
            "format": "unknown",
            "channels": 0,
            "sample_rate": 0,
            "bit_depth": 0
        }
        
        try:
            # Basic file info
            file_size = os.path.getsize(file_path)
            info["file_size_mb"] = round(file_size / (1024 * 1024), 2)
            info["format"] = file_path.split('.')[-1].lower()
            
            # Audio analysis with PyDub
            if HAS_PYDUB:
                try:
                    audio = AudioSegment.from_file(file_path)
                    info.update({
                        "duration_seconds": round(len(audio) / 1000.0, 2),
                        "channels": audio.channels,
                        "sample_rate": audio.frame_rate,
                        "bit_depth": audio.sample_width * 8
                    })
                except Exception as e:
                    logger.warning(f"PyDub analysis failed: {str(e)}")
            
            # Advanced analysis with librosa (if available)
            if HAS_LIBROSA:
                try:
                    y, sr = librosa.load(file_path, sr=None)
                    info.update({
                        "duration_seconds": round(len(y) / sr, 2),
                        "sample_rate": sr,
                        "total_samples": len(y)
                    })
                    
                    # Audio quality metrics
                    info["rms_energy"] = float(librosa.feature.rms(y=y).mean())
                    info["zero_crossing_rate"] = float(librosa.feature.zero_crossing_rate(y).mean())
                    
                except Exception as e:
                    logger.warning(f"Librosa analysis failed: {str(e)}")
            
            logger.info(f"Audio analysis completed for {file_path}")
            return info
            
        except Exception as e:
            logger.error(f"Failed to get audio info: {str(e)}")
            return info
    
    def validate_audio_file(self, file_path: str) -> Dict[str, Any]:
        """
        Validate audio file for processing
        
        Args:
            file_path: Path to audio file
        
        Returns:
            Dictionary with validation results
        """
        validation = {
            "is_valid": False,
            "errors": [],
            "warnings": [],
            "file_info": {}
        }
        
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                validation["errors"].append("File does not exist")
                return validation
            
            # Get file info
            file_info = self.get_audio_info(file_path)
            validation["file_info"] = file_info
            
            # Check file size
            if file_info["file_size_mb"] > (self.MAX_FILE_SIZE / (1024 * 1024)):
                validation["errors"].append(f"File too large: {file_info['file_size_mb']:.2f}MB (max: {self.MAX_FILE_SIZE / (1024 * 1024):.0f}MB)")
            
            # Check duration
            if file_info["duration_seconds"] > self.MAX_DURATION:
                validation["errors"].append(f"Audio too long: {file_info['duration_seconds']:.1f}s (max: {self.MAX_DURATION}s)")
            
            # Check format
            if file_info["format"] not in self.SUPPORTED_FORMATS:
                validation["errors"].append(f"Unsupported format: {file_info['format']} (supported: {', '.join(self.SUPPORTED_FORMATS)})")
            
            # Warnings for quality
            if file_info["sample_rate"] < 16000:
                validation["warnings"].append(f"Low sample rate: {file_info['sample_rate']}Hz (recommended: ≥16kHz)")
            
            if file_info["channels"] > 2:
                validation["warnings"].append(f"Multiple channels detected: {file_info['channels']} (will be processed as mono)")
            
            # Mark as valid if no errors
            validation["is_valid"] = len(validation["errors"]) == 0
            
            return validation
            
        except Exception as e:
            logger.error(f"Audio validation failed: {str(e)}")
            validation["errors"].append(f"Validation failed: {str(e)}")
            return validation
    
    def convert_to_wav(self, input_path: str, output_path: Optional[str] = None) -> str:
        """
        Convert audio file to WAV format for better compatibility
        
        Args:
            input_path: Path to input audio file
            output_path: Optional output path (if None, generates automatic name)
        
        Returns:
            Path to converted WAV file
        """
        if not HAS_PYDUB:
            raise Exception("PyDub not available - cannot convert audio format")
        
        try:
            audio = AudioSegment.from_file(input_path)
            
            # Generate output path if not provided
            if output_path is None:
                base_name = os.path.splitext(os.path.basename(input_path))[0]
                output_path = os.path.join(self.temp_dir, f"{base_name}_converted.wav")
            
            # Convert to mono if stereo (better for transcription)
            if audio.channels > 1:
                audio = audio.set_channels(1)
            
            # Normalize sample rate to 16kHz (good balance for transcription)
            if audio.frame_rate != 16000:
                audio = audio.set_frame_rate(16000)
            
            # Export as WAV
            audio.export(output_path, format="wav")
            
            logger.info(f"Successfully converted audio to WAV: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Audio conversion failed: {str(e)}")
            raise Exception(f"Audio conversion failed: {str(e)}")
    
    def optimize_for_transcription(self, input_path: str) -> str:
        """
        Optimize audio file for transcription (mono, 16kHz, normalized)
        
        Args:
            input_path: Path to input audio file
        
        Returns:
            Path to optimized audio file
        """
        if not HAS_PYDUB:
            logger.warning("PyDub not available - returning original file")
            return input_path
        
        try:
            audio = AudioSegment.from_file(input_path)
            
            # Convert to mono
            if audio.channels > 1:
                audio = audio.set_channels(1)
                logger.info("Converted to mono")
            
            # Set optimal sample rate for transcription
            if audio.frame_rate != 16000:
                audio = audio.set_frame_rate(16000)
                logger.info("Resampled to 16kHz")
            
            # Normalize audio level
            audio = audio.normalize()
            logger.info("Normalized audio levels")
            
            # Generate output path
            base_name = os.path.splitext(os.path.basename(input_path))[0]
            output_path = os.path.join(self.temp_dir, f"{base_name}_optimized.wav")
            
            # Export optimized version
            audio.export(output_path, format="wav")
            
            logger.info(f"Audio optimized for transcription: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Audio optimization failed: {str(e)}")
            # Return original file if optimization fails
            return input_path
    
    def cleanup_temp_files(self, file_paths: list) -> None:
        """
        Clean up temporary files
        
        Args:
            file_paths: List of file paths to remove
        """
        for file_path in file_paths:
            try:
                if os.path.exists(file_path) and self.temp_dir in file_path:
                    os.remove(file_path)
                    logger.info(f"Cleaned up temp file: {file_path}")
            except Exception as e:
                logger.error(f"Failed to cleanup file {file_path}: {str(e)}")
    
    def estimate_processing_time(self, duration_seconds: float) -> str:
        """
        Estimate processing time based on audio duration
        
        Args:
            duration_seconds: Audio duration in seconds
        
        Returns:
            Estimated processing time as string
        """
        # Rough estimation: transcription takes about 1/10 of audio duration
        # Plus additional time for summarization
        transcription_time = duration_seconds / 10
        summarization_time = 30  # Fixed time for summarization
        
        total_time = transcription_time + summarization_time
        
        if total_time < 60:
            return f"{int(total_time)} seconds"
        elif total_time < 3600:
            minutes = int(total_time / 60)
            seconds = int(total_time % 60)
            return f"{minutes}m {seconds}s"
        else:
            hours = int(total_time / 3600)
            minutes = int((total_time % 3600) / 60)
            return f"{hours}h {minutes}m"
