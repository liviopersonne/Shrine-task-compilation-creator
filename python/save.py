import imageio as iio
import os
import cv2
from tqdm import tqdm
from PIL import ImageFont, ImageDraw, Image
import numpy as np

from moviepy.editor import *

#Define directory
directory = "C:\\Users\\livio\\Desktop\\fichiers_python\\fichiers\\Image analysis"

#os.remove("fichiers/Image analysis/untimed runs/.DS_Store")

#Template for the end frame
template = cv2.imread(os.path.join(directory,'shape.png'), 0)
timer = cv2.imread(os.path.join(directory,'timer2.png'))

def time():
    #Get videos
    for file in os.listdir(os.path.join(directory, "untimed runs")):
        print(file)
        video = os.path.join(directory, "untimed runs",file)


        #Find length of video (for the progress bar)
        cap = cv2.VideoCapture(video)

        width = int(cap.get(3))
        height = int(cap.get(4))
        fps = cap.get(5)
        length = int(cap.get(7))
        print(width,height,fps,length)


        #Create file with timer
        destination2 = os.path.join(directory,"timed runs","audio test.mp4")
        fourcc = cv2.VideoWriter_fourcc('m', 'p', '4', 'v')
        out = cv2.VideoWriter(destination2, fourcc, 30.0, (1920,1080))

        with tqdm(total=length, bar_format='{l_bar}{bar}|{n}/{total}') as pbar:
            for i in range(length):
                ret, frame = cap.read()

                frame = cv2.resize(frame, (1920, 1080))

                out.write(frame)
                pbar.update(1)
        cv2.waitKey(1)
        cap.release()
        out.release()

        ##Export audio
        destination3 = os.path.join(directory,"timed runs","audio test2.mp4")
        movie = VideoFileClip(video)
        aud = CompositeAudioClip([movie.audio])
        #movie.audio.write_audiofile(destination3)


        new = VideoFileClip(destination2)
        new.audio = aud
        new.write_videofile(destination3)


time()

#Credit goes to The™ French™ Python™ expert™