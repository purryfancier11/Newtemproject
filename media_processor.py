# media_processor.py
import pytesseract
import whisper
from pydub import AudioSegment
import os
from PIL import Image
import configparser
import torch

class MediaProcessor:
    def __init__(self, config_path='config.ini'):
        config = configparser.ConfigParser()
        config.read(config_path, encoding='utf-8')
        
        tesseract_path = config.get('tesseract', 'tesseract_cmd_path', fallback=None)
        if tesseract_path and os.path.exists(tesseract_path):
            pytesseract.pytesseract.tesseract_cmd = tesseract_path
            print(f"✅ Tesseract 경로 설정 완료: {tesseract_path}")
        else:
            print("⚠️ config.ini에 Tesseract 경로가 없거나 잘못되었습니다. 자동 탐색을 시도합니다.")

        try:
            device = "cuda" if torch.cuda.is_available() else "cpu"
            model_size = "small" if device == "cuda" else "base"
            print(f"🎤 Whisper 모델 로딩 중 ({model_size}, {device})...")
            self.whisper_model = whisper.load_model(model_size, device=device)
            self.device = device
            print("✅ Whisper 모델 로딩 완료.")
        except Exception as e:
            print(f"❌ Whisper 모델 로딩 실패: {e}")
            self.whisper_model = None

    def ocr_image(self, image_path):
        if not os.path.exists(image_path): return ""
        try:
            image = Image.open(image_path)
            text = pytesseract.image_to_string(image, lang='kor+eng')
            print(f"  - OCR 분석 완료: {os.path.basename(image_path)}")
            return text.strip()
        except Exception as e:
            print(f"   OCR 오류 ({os.path.basename(image_path)}): {e}")
            return ""

    def transcribe_video(self, video_path):
        if not self.whisper_model or not os.path.exists(video_path): return ""
        
        audio_path = "downloads/temp_audio.wav"
        try:
            audio = AudioSegment.from_file(video_path)
            audio = audio.set_channels(1).set_frame_rate(16000)
            audio.export(audio_path, format="wav")

            result = self.whisper_model.transcribe(audio_path, fp16=(self.device == "cuda"))
            print(f"  - 음성인식 분석 완료: {os.path.basename(video_path)}")
            return result.get('text', '').strip()
        except Exception as e:
            print(f"  Whisper 오류 ({os.path.basename(video_path)}): {e}")
            return ""
        finally:
            if os.path.exists(audio_path): os.remove(audio_path)