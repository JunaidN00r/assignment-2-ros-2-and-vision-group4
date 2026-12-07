import io
from gtts import gTTS
from pydub import AudioSegment
from pydub.playback import play
from aisd_msgs.srv import Speak
import rclpy
from rclpy.node import Node

class SpeakService(Node):
    def __init__(self):
        super().__init__('speak_service')
        # Create the service server that listens for Speak requests
        self.srv = self.create_service(Speak, 'speak', self.speak_callback)

    def speak_callback(self, request, response):
        # Create an in-memory MP3 file using Google Text-to-Speech
        with io.BytesIO() as f:
            gTTS(text=request.words, lang='en').write_to_fp(f)
            f.seek(0)
            # Load the MP3 data and play it out loud
            song = AudioSegment.from_file(f, format="mp3")
            play(song)
            # Send a success response back to the client
            response.response = "OK"
            return response

def main(args=None):
    rclpy.init(args=args)
    speak_service = SpeakService()
    rclpy.spin(speak_service)
    speak_service.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
