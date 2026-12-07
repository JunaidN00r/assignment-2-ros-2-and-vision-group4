#!/usr/bin/env python
from ament_index_python.packages import get_package_share_directory 
from sys import byteorder
import sys
from array import array
from struct import pack
import os
import time
import pyaudio
import wave
import audioop

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


THRESHOLD = 500
CHUNK_SIZE = 1024
FORMAT = pyaudio.paInt16

class RecordingPublisher(Node):
    def __init__(self):
        super().__init__('recording_publisher')
        self.publisher_ = self.create_publisher(String, 'recording', 10)
        self.listening = False
        self.create_timer(1,self.listen) # check once per second

    def listen(self):
        if self.listening:
            return
        else:
            self.listening = True
        ##################################
        # TODO (not required for Assignment 3) Change the audio_path to a parameter
        ##################################
        audio_path = get_package_share_directory('aisd_hearing')
        audio_path =  audio_path + "/recordings"
        device = 12
        rate = 48000
        while 1:
            current_time = str(self.get_clock().now().nanoseconds)
            audio_file = "{}/{}.wav".format(audio_path, current_time)

            try:
                record_to_file(audio_file, rate=rate, device=device)
            except Exception as e:
                print("Error recording audio: {}".format(e))
                sys.exit(1)
        
            msg = String()
            msg.data = audio_file
            self.publisher_.publish(msg)
            time.sleep(8)

##############################
# There are 6 methods needed from unr_deepspeech_client.py
def record_to_file(path, rate=16000, device=None):
    data = record(rate, device)
    data = normalize(data)
    write_wav_to_file(path, data, rate)

def record(rate=16000, device=None):
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT,
                    channels=1,
                    rate=rate,
                    input=True,
                    frames_per_buffer=CHUNK_SIZE,
                    input_device_index=device)
    
    print("* recording")
    frames = []
    
    # Record for 8 seconds (adjust this number if you want longer/shorter recordings)
    for i in range(0, int(rate / CHUNK_SIZE * 8)):
        data = stream.read(CHUNK_SIZE, exception_on_overflow=False)
        frames.append(data)
        
    print("* done recording")
    
    stream.stop_stream()
    stream.close()
    p.terminate()
    
    return b''.join(frames)

def is_silent(data):
    return max(data) < THRESHOLD

def normalize(data):
    # Normalization logic if needed
    return data

def write_wav_to_file(path, data, rate):
    wf = wave.open(path, 'wb')
    wf.setnchannels(1)
    wf.setsampwidth(2) # 16-bit
    wf.setframerate(rate)
    wf.writeframes(data)
    wf.close()

def find_device(args):
    p = pyaudio.PyAudio()
    info = p.get_host_api_info_by_index(0)
    numdevices = info.get('deviceCount')
    
    device = -1
    
    if len(args) > 1 and args[1] != "--ros-args":
        if args[1] == "-1":
            print("\nListing audio devices and exiting: ")
            # Print audio devices
            # Ref: https://stackoverflow.com/a/39677871
            for i in range(0, numdevices):
                if (p.get_device_info_by_host_api_device_index(0, i).get('maxInputChannels')) > 0:
                    print("Input Device id ", i, " - ", p.get_device_info_by_host_api_device_index(0, i).get('name'))
            sys.exit(0)
        else:
            try:
                device = int(args[1])
            except ValueError:
                print("Invalid audio device id.")
                print("usage: ros2 run aisd_hearing recording_publisher [audio_device_index]")
                sys.exit(1)
    elif len(args) == 1 or (len(args) > 1 and args[1] == "--ros-args"): # search for default device        
        for i in range(0, numdevices):
             if (p.get_device_info_by_host_api_device_index(0, i).get('maxInputChannels')) > 0:
                 if p.get_device_info_by_host_api_device_index(0, i).get('name') == 'default':
                     device = i
                     print("Using device {}".format(i))
                     break
        if device == -1:
            print("Unable to find default device. Here are the available audio devices: ")
            for i in range(0, numdevices):
                if (p.get_device_info_by_host_api_device_index(0, i).get('maxInputChannels')) > 0:
                    print("Input Device id ", i, " - ", p.get_device_info_by_host_api_device_index(0, i).get('name'))
            sys.exit(1)
    else:
        print("usage: ros2 run aisd_hearing recording_publisher [audio_device_index]")
        sys.exit(1)

    return device
        
def main(args=None):
    rclpy.init(args=args)
    # Look for the class name defined at the top of your file.
    # It is likely called RecordingPublisher
    node = RecordingPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
if __name__ == "__main__":
    main()
