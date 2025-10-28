import imageio as iio
import os
import cv2
from tqdm import tqdm
from PIL import ImageFont, ImageDraw, Image
import numpy as np
from moviepy.editor import *

#Things I can improve :
    ##Better interface
    ##Non 30fps
    ##Change iio to cv2
    ##Auto directory
    ##Clean timer

#Define directory
directory = "C:\\Users\\livio\\Desktop\\fichiers_python\\fichiers\\Image analysis"

#os.remove("fichiers/Image analysis/untimed runs/.DS_Store")

#Template for the end frame
template = cv2.imread(os.path.join(directory,"ressources",'shape.png'), 0)
timer = cv2.imread(os.path.join(directory,"ressources",'timer2.png'))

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


        #Open video file
        reader = iio.get_reader(video)
        startp = []
        results = []

        print("Analysing video")
        with tqdm(total=length, bar_format='{l_bar}{bar}|{n}/{total}') as pbar:
            for i, im in enumerate(reader):

                #Detect potential start frames
                if i-1 in startp:
                    if int(im.mean())==0:
                        startp[-1] = i
                    else:
                        startp[-1] = (i-1,im)
                elif int(im.mean())==0:
                    startp.append(i)

                #Detect potential end frames
                cimg = im[:, :, ::-1].copy()
                cimg = cv2.resize(cimg, (1280, 720))
                cimg = cv2.cvtColor(cimg, cv2.COLOR_BGR2GRAY)

                img2 = cimg[553:605, 719:868]
                results.append((i,float(cv2.matchTemplate(img2, template, cv2.TM_SQDIFF)),im))
                pbar.update(1)
        reader.close()



        #Find the real end frame
        results2 = results.copy()
        results.sort(key=lambda tup: tup[1])
        for j in range(len(results)):
            frame = results2[results[j][0]-1] #Find the frame just before the end
            output = np.concatenate((frame[2], results[j][2]), axis=1)
            output = cv2.resize(output, (960, 270))
            cv2.imshow('end frame', output)
            cv2.waitKey(1)
            confirm = int(input("This good ? (0/1) "))
            cv2.destroyWindow('end frame')
            if confirm == 1:
                end = results[j][0]
                break


        #Find the real start frame
        for g in startp:
            n,im = g
            cimg = im[:, :, ::-1].copy()
            cimg = cv2.resize(cimg, (960, 540))
            cv2.imshow('start frame', cimg)
            cv2.waitKey(1)
            confirm = int(input("This good ? (0/1) "))
            cv2.destroyWindow('start frame')
            cv2.waitKey(1)
            if confirm == 1:
                start = n
                break

        print("Start :",start,"End :",end)
        duration = format(round((end-start)/30,3), '.3f')
        print("Time :",duration)


        #Create file with timer
        destination2 = os.path.join(directory,"timed runs",f"{duration} temp timer {file}")
        fourcc = cv2.VideoWriter_fourcc('m', 'p', '4', 'v')
        out = cv2.VideoWriter(destination2, fourcc, 30.0, (1920,1080))

        print("exporting video")
        with tqdm(total=length, bar_format='{l_bar}{bar}|{n}/{total}') as pbar:
            for i in range(length):
                ret, frame = cap.read()
                frame = cv2.resize(frame, (1920, 1080))
                if i<start:
                    time = 0
                elif i<end:
                    time = (i-start)*(1/30)
                else:
                    time = (end-start)*(1/30)
                time = f"{str(int(time//60)).zfill(2)}:{format((time%60),'.3f').zfill(6)}".replace('.',',')
                font = cv2.FONT_HERSHEY_SIMPLEX
                cv2.rectangle(frame, (827,60), (1089,61), (0,0,0), 50)
                frame = cv2.addWeighted(timer,1,frame,1,1)
                cv2.putText(frame, time, (881, 71), font, 1, (255, 255, 255), 2, cv2.LINE_4)
                out.write(frame)
                pbar.update(1)
        cv2.waitKey(1)
        cap.release()
        out.release()


        #Move and change file name
        destination1 = os.path.join(directory,"timed runs",f"{duration} {file}")
        os.replace(video,destination1)

        ##Export audio
        destination3 = os.path.join(directory,"timed runs",f"{duration} timer {file}")
        movie = VideoFileClip(destination1)
        aud = CompositeAudioClip([movie.audio])

        new = VideoFileClip(destination2)
        new.audio = movie.audio

        print("adding audio")
        new.write_videofile(destination3)

        os.remove(destination2)












def comp():
    print("Sorting files")
    files = []
    length = 0
    for file in os.listdir(os.path.join(directory, "timed runs")):
        if "timer" in file:
            a = file.split(" ")
            files.append(a)
            video = os.path.join(directory, "timed runs",file)
            length += int(cv2.VideoCapture(video).get(7))

    files.sort(key= lambda X: float(X[0]))


#Write ranks in file
    print("Writing ranks")
    place = ["1st", "2nd", "3rd"]
    discord = [":placefirstdiamond:",":placesecondsapphire:",":placethirdruby:",":placefourthtopaz:",":placefifthluminousstone:",":placesixthopal:",":placeseventhamber:",":placeeighthflint:"]

    r = 1
    with open(os.path.join(directory, "compilation", "ranks.txt"), "w") as out:
        out.write("Clean ranks :\n\n")
        for file in files:
            t = format(float(file[0]),".3f")  #time
            p = file[2].replace(".mp4", "")  #player
            if r < 4:
                out.write(f"{place[r-1]} {p} - {t}s\n")
            else:
                out.write(f"{r}th {p} - {t}s\n")
            r += 1

    r = 1
    with open(os.path.join(directory, "compilation", "ranks.txt"), "a") as out:
        out.write("\n\nDiscord ranks :\n\n")
        for file in files:
            t = format(float(file[0]),".3f")  #time
            p = file[2].replace(".mp4", "")  #player
            if r < 9:
                out.write(f"{discord[r-1]} {p} - {t}s\n")
            else:
                out.write(f"{r}th {p} - {t}s\n")
            r += 1


    files.reverse()






#Video
    print("Writing rules")
    destination = os.path.join(directory,"compilation","temp.mp4")
    fourcc = cv2.VideoWriter_fourcc('m', 'p', '4', 'v')
    out = cv2.VideoWriter(destination, fourcc, 30.0, (1920,1080))

    black = os.path.join(directory,"ressources","blackscreen.png")
    black = cv2.imread(black)
    fontpath = os.path.join(directory,"ressources","HyliaSerif.ttf")
    font = ImageFont.truetype(fontpath, 50)


    #Write rules
    with open(os.path.join(directory,"compilation","rules.txt"),"r") as file:
        rules = file.readlines()

    W, H, hh = (1920,1080, 0)
    ascent, descent = font.getmetrics()

    txt2 = [] #text, width, height

    for txt in rules:
        w = font.getmask(txt).getbbox()[2]
        h = font.getmask(txt).getbbox()[3] + descent
        hh += h

        txt2.append([txt,w,h])

    with tqdm(total=240, bar_format='{l_bar}{bar}|{n}/{total}') as pbar:
        for i in range(220):
            img_pil = Image.fromarray(black)
            draw = ImageDraw.Draw(img_pil)

            c = 0
            for txt in txt2:
                inc = c * hh / len(txt2)
                draw.text(((W-txt[1])/2,(H-txt[2]-hh)/2 + inc),  txt[0], font = font)
                c += 1

            img = np.array(img_pil)

            if i < 40:
                alpha = i/40
            elif i > 180:
                alpha = (220 - i) / 40
            else:
                alpha = 1

            img = cv2.addWeighted(img, alpha, black, 1-alpha, -1)

            out.write(img)
            pbar.update(1)

        for i in range(20):
            out.write(black)
            pbar.update(1)




    #Write videos
    print("Writing videos")
    tracklist = []
    rank = len(files)
    with tqdm(total=length, bar_format='{l_bar}{bar}|{n}/{total}') as pbar:
        for file in files:
            if rank != len(files):
                d = format(float(file[0]) - t, '.3f') #difference
            t = float(file[0])  #time
            p = file[2].replace(".mp4", "")  #player

            name = " ".join([str(x) for x in file])
            video = os.path.join(directory, "timed runs",name)
            tracklist += video


            #Find length of video (for the progress bar)
            cap = cv2.VideoCapture(video)
            length2 = int(cap.get(7))


            if rank != len(files):
                text_str = f"#{rank} {p} {str(d)}"
            else:
                text_str = f"#{rank} {p}"

            #Find text size
            ascent, descent = font.getmetrics()

            text_width = font.getmask(text_str).getbbox()[2]
            text_height = font.getmask(text_str).getbbox()[3] + descent



            for i in range(length2):
                ret, frame = cap.read()
                frame = cv2.resize(frame, (1920, 1080))


                cv2.rectangle(frame, (0,300), (text_width+43,310), (0,0,0), 50)

                img_pil = Image.fromarray(frame)
                draw = ImageDraw.Draw(img_pil)
                draw.text((30, 273),  text_str, font = font)
                img = np.array(img_pil)



                if i > length2-50:
                    alpha = (50+i-length2)/50
                    img = cv2.addWeighted(img, 1-alpha, black, alpha, -1)
                if i < 35:
                    alpha = i/35
                    img = cv2.addWeighted(img, alpha, black, 1-alpha, -1)

                out.write(img)
                pbar.update(1)

            for i in range(30):
                out.write(black)


            cv2.waitKey(1)
            cap.release()
            rank -= 1
        out.release()


    ##Write audio
    print("Writing audio")
    destination2 = os.path.join(directory,"compilation","compilation.mp4")


    audio = AudioFileClip(os.path.join(directory,"ressources", "shrine_start.mp3"))
    audio = AudioFileClip.subclip(audio, t_start=0, t_end=8)

    silence = AudioFileClip(os.path.join(directory,"ressources", "silence.mp3"))
    silence = AudioFileClip.subclip(silence, t_start=1, t_end=2)

    names = [" ".join([str(x) for x in file]) for file in files]
    print(names)
    tracklist = [os.path.join(directory, "timed runs",name) for name in names]

    tracklist = [VideoFileClip(i).audio for i in tracklist]

    for j in range(len(tracklist),0,-1):
        tracklist.insert(j,silence)

    new = VideoFileClip(destination)
    new.audio = concatenate_audioclips([audio] + tracklist)

    print("Video :", new.duration, "\nAudio :", new.audio.duration, "\nSilence :", silence.duration, "\nSound :", audio.duration)




    print("adding audio")
    new.write_videofile(destination2)


#Video 78.67
#Audio 78.89

#Audio + 0.22 / 7 frames





















#Credit goes to The™ French™ Python™ expert™