import os
from gtts import gTTS
from aisd_msgs.srv import Speak
import rclpy
from rclpy.node import Node

class SpeakService(Node):
    def __init__(self):
        super().__init__('speak_service')
        self.srv = self.create_service(Speak, 'speak', self.speak_callback)

    def speak_callback(self, request, response):
        temp_file = "/tmp/tts_output.mp3"
        gTTS(text=request.words, lang='en').save(temp_file)
        os.system(f"ffplay -nodisp -autoexit -loglevel quiet {temp_file}")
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
