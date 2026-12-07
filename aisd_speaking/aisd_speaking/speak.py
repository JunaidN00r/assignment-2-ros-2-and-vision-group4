import subprocess
from gtts import gTTS
from aisd_msgs.srv import Speak
import rclpy
from rclpy.node import Node

class SpeakService(Node):
    def __init__(self):
        super().__init__('speak_service')
        self.srv = self.create_service(Speak, 'speak', self.speak_callback)

    def speak_callback(self, request, response):
        if not request.words.strip():
            response.response = "Ignored"
            return response

        mp3_file = "/tmp/tts_output.mp3"
        wav_file = "/tmp/tts_output.wav"

        try:
            # 1. Generate the MP3
            gTTS(text=request.words, lang='en').save(mp3_file)
            
            # 2. Convert to WAV using ffmpeg
            subprocess.run(["ffmpeg", "-y", "-i", mp3_file, wav_file], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # 3. Play using paplay (the PulseAudio player)
            # We capture the output so if it fails, we can read the error.
            result = subprocess.run(["aplay", wav_file], capture_output=True, text=True)
            
            if result.returncode != 0:
                self.get_logger().error(f"paplay failed: {result.stderr}")
                response.response = "ERROR"
            else:
                response.response = "OK"
                
        except Exception as e:
            self.get_logger().error(f"Exception: {e}")
            response.response = "ERROR"
        
        return response

def main(args=None):
    rclpy.init(args=args)
    speak_service = SpeakService()
    rclpy.spin(speak_service)
    speak_service.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
