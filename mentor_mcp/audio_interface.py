"""
Audio Interface Module for Speech-to-Text and Text-to-Speech
Provides STT and TTS capabilities for voice interaction with the Mentor MCP agent.
"""

import os
import wave
import tempfile
import threading
import time
from typing import Optional, Callable, Any
import numpy as np

try:
    import whisper
    import pyttsx3
    import pyaudio
    AUDIO_AVAILABLE = True
except ImportError as e:
    print(f"Audio dependencies not available: {e}")
    print("Please install: pip install openai-whisper pyttsx3 pyaudio")
    AUDIO_AVAILABLE = False


class AudioInterface:
    """Handles speech-to-text and text-to-speech operations."""
    
    def __init__(self, 
                 whisper_model: str = "base",
                 voice_rate: int = 180,
                 voice_volume: float = 0.8):
        """
        Initialize the audio interface.
        
        Args:
            whisper_model: Whisper model size ('tiny', 'base', 'small', 'medium', 'large')
            voice_rate: Speech rate for TTS (words per minute)
            voice_volume: Volume level for TTS (0.0 to 1.0)
        """
        if not AUDIO_AVAILABLE:
            raise ImportError("Audio dependencies not installed. Please install: pip install openai-whisper pyttsx3 pyaudio")
        
        self.whisper_model = whisper_model
        self.voice_rate = voice_rate
        self.voice_volume = voice_volume
        
        # Initialize Whisper model
        print(f"Loading Whisper model '{whisper_model}'...")
        self.whisper_model_obj = whisper.load_model(whisper_model)
        print("Whisper model loaded successfully!")
        
        # Initialize TTS engine
        self.tts_engine = pyttsx3.init()
        self._configure_tts()
        
        # Audio recording parameters
        self.chunk = 1024
        self.format = pyaudio.paInt16
        self.channels = 1
        self.rate = 16000
        
        # Recording state
        self.is_recording = False
        self.audio_frames = []
        self.audio = pyaudio.PyAudio()
        
    def _configure_tts(self):
        """Configure the text-to-speech engine."""
        # Set speech rate
        self.tts_engine.setProperty('rate', self.voice_rate)
        
        # Set volume
        self.tts_engine.setProperty('volume', self.voice_volume)
        
        # Try to set a better voice if available
        voices = self.tts_engine.getProperty('voices')
        if voices:
            # Prefer female voices for better clarity
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    self.tts_engine.setProperty('voice', voice.id)
                    break
    
    def speech_to_text(self, audio_file_path: Optional[str] = None) -> str:
        """
        Convert speech to text using Whisper.
        
        Args:
            audio_file_path: Path to audio file. If None, records from microphone.
            
        Returns:
            Transcribed text
        """
        if audio_file_path is None:
            audio_file_path = self._record_audio()
        
        try:
            # Transcribe using Whisper
            result = self.whisper_model_obj.transcribe(audio_file_path)
            return result["text"].strip()
        except Exception as e:
            print(f"Error in speech-to-text: {e}")
            return ""
        finally:
            # Clean up temporary file if we created one
            if audio_file_path and os.path.exists(audio_file_path) and "temp_audio" in audio_file_path:
                try:
                    os.remove(audio_file_path)
                except:
                    pass
    
    def text_to_speech(self, text: str, blocking: bool = True):
        """
        Convert text to speech.
        
        Args:
            text: Text to convert to speech
            blocking: If True, waits for speech to complete
        """
        if not text.strip():
            return
            
        def speak():
            self.tts_engine.say(text)
            self.tts_engine.runAndWait()
        
        if blocking:
            speak()
        else:
            # Run in a separate thread to avoid blocking
            threading.Thread(target=speak, daemon=True).start()
    
    def _record_audio(self, duration: float = 10.0) -> str:
        """
        Record audio from microphone.
        
        Args:
            duration: Recording duration in seconds
            
        Returns:
            Path to recorded audio file
        """
        print(f"Recording for {duration} seconds... Speak now!")
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
        temp_file_path = temp_file.name
        temp_file.close()
        
        # Record audio
        stream = self.audio.open(
            format=self.format,
            channels=self.channels,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk
        )
        
        frames = []
        for _ in range(0, int(self.rate / self.chunk * duration)):
            data = stream.read(self.chunk)
            frames.append(data)
        
        stream.stop_stream()
        stream.close()
        
        # Save to file
        with wave.open(temp_file_path, 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(self.audio.get_sample_size(self.format))
            wf.setframerate(self.rate)
            wf.writeframes(b''.join(frames))
        
        print("Recording complete!")
        return temp_file_path
    
    def interactive_recording(self, 
                            on_start: Optional[Callable] = None,
                            on_stop: Optional[Callable] = None,
                            silence_threshold: float = 0.02,
                            silence_duration: float = 2.5) -> str:
        """
        Record audio with voice activity detection.
        
        Args:
            on_start: Callback when recording starts
            on_stop: Callback when recording stops
            silence_threshold: Audio level threshold for silence detection
            silence_duration: Duration of silence before stopping (seconds)
            
        Returns:
            Transcribed text
        """
        print("Starting interactive recording... Press Ctrl+C to stop")
        
        if on_start:
            on_start()
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.wav')
        temp_file_path = temp_file.name
        temp_file.close()
        
        # Record with voice activity detection
        stream = self.audio.open(
            format=self.format,
            channels=self.channels,
            rate=self.rate,
            input=True,
            frames_per_buffer=self.chunk
        )
        
        frames = []
        silence_start = None
        recording_started = False
        
        try:
            while True:
                data = stream.read(self.chunk)
                audio_data = np.frombuffer(data, dtype=np.int16)
                
                # Calculate RMS (Root Mean Square) for volume level
                rms = np.sqrt(np.mean(audio_data**2))
                
                if rms > silence_threshold:
                    if not recording_started:
                        print("🎤 Recording...")
                        recording_started = True
                    frames.append(data)
                    silence_start = None
                elif recording_started:
                    if silence_start is None:
                        silence_start = time.time()
                    elif time.time() - silence_start > silence_duration:
                        print("🔇 Silence detected, stopping recording...")
                        break
                    frames.append(data)
                elif not recording_started:
                    # Show we're listening
                    print(".", end="", flush=True)
                    
        except KeyboardInterrupt:
            print("\n⏹️  Recording stopped by user")
        
        stream.stop_stream()
        stream.close()
        
        if on_stop:
            on_stop()
        
        if not frames:
            print("No audio recorded")
            if os.path.exists(temp_file_path):
                os.remove(temp_file_path)
            return ""
        
        # Save to file
        with wave.open(temp_file_path, 'wb') as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(self.audio.get_sample_size(self.format))
            wf.setframerate(self.rate)
            wf.writeframes(b''.join(frames))
        
        print(f"Recording saved to {temp_file_path}")
        return temp_file_path
    
    def cleanup(self):
        """Clean up resources."""
        if hasattr(self, 'audio'):
            self.audio.terminate()
        if hasattr(self, 'tts_engine'):
            self.tts_engine.stop()
    
    def __del__(self):
        """Cleanup on deletion."""
        self.cleanup()


# Convenience functions for quick access
def quick_stt(audio_file: str = None, model: str = "base") -> str:
    """Quick speech-to-text conversion."""
    if not AUDIO_AVAILABLE:
        return "Audio not available"
    
    interface = AudioInterface(whisper_model=model)
    result = interface.speech_to_text(audio_file)
    interface.cleanup()
    return result

def quick_tts(text: str, rate: int = 180, volume: float = 0.8):
    """Quick text-to-speech conversion."""
    if not AUDIO_AVAILABLE:
        print("Audio not available")
        return
    
    interface = AudioInterface(voice_rate=rate, voice_volume=volume)
    interface.text_to_speech(text)
    interface.cleanup()
