import os
import cv2
from tqdm import tqdm
from PIL import ImageFont, ImageDraw, Image
import numpy as np
from moviepy.editor import *
from math import sin, pi, cos
from moviepy.audio.fx.audio_fadeout import audio_fadeout
from random import randint

#Things I can improve :
    ##Better interface
    ##Auto directory
    ##Threading ?

    ##Alert sound


#Define directory
directory = "C:/Users/livio/Desktop/programmation/fichiers/Shrine task compilation creator"

#os.remove("fichiers/Image analysis/untimed runs/.DS_Store")

#Template for the end frame
template = cv2.imread(os.path.join(directory,"ressources",'shape.png'), 0)
timer = cv2.imread(os.path.join(directory,"ressources",'timer2.png'))

def time():

    timedRuns = 0
    exportedRuns = 0
    totalRuns = len(os.listdir(os.path.join(directory, "untimed runs")))



    while timedRuns < totalRuns:

        runs = []
        runframes = []

        #Get videos
        for jaaj in range(8):  #Divides analysing by chunks
            try:
                file = os.listdir(os.path.join(directory, "untimed runs"))[jaaj]
            except IndexError:
                break

            timedRuns += 1
            error = False
            print(f"Analysing run {timedRuns}/{totalRuns} {file}")
            #print(file)
            video = os.path.join(directory, "untimed runs",file)

            #Find length of video (for the progress bar)
            cap = cv2.VideoCapture(video)

            width = int(cap.get(3))
            height = int(cap.get(4))
            fps = cap.get(5)
            length = int(cap.get(7))
            #print(width,height,fps,length)

            if round(fps) != 30:
                print("FPS error", fps, file)
                error = True


            if not error:
                with tqdm(total=length, bar_format='{l_bar}{bar}|{n}/{total}') as pbar:
                    startp = []
                    results = []
                    p = 0
                    success,image = cap.read()
                    cmpt = 1
                    pbar.update(1)
                    while success:
                        success,im = cap.read()
                        if success:
                            d = im.mean()-p
                            p = im.mean()

                            #Detect potential start frames
                            if cmpt-1 in startp:
                                if p < 10 and d < 2:
                                    startp[-1] = cmpt
                                else:
                                    startp[-1] = (cmpt-1,im)
                            elif p < 10 and d < 2:
                                startp.append(cmpt)

                            #Detect potential end frames
                            cimg = im[:, :, ::-1].copy()
                            cimg = cv2.resize(cimg, (1280, 720))
                            cimg = cv2.cvtColor(cimg, cv2.COLOR_BGR2GRAY)

                            img2 = cimg[553:605, 719:868]
                            results.append((cmpt,float(cv2.matchTemplate(img2, template, cv2.TM_SQDIFF)),im))


                            cmpt += 1
                            pbar.update(1)

                cap.release()
                runframes.append([file,video,startp,results,length])



        for file,video,startp,results,length in runframes:
            #Find the real end frame
            start, end = 0,0
            results2 = results.copy()
            results.sort(key=lambda tup: tup[1])

            for j in range(len(results)):
                frame = results2[results[j][0]-2] #Find the frame just before the end
                output = np.concatenate((frame[2], results[j][2]), axis=1)
                output = cv2.resize(output, (960, 270))
                cv2.imshow('end frame', output)
                cv2.waitKey(1)
                confirm = int(input("This good ? (0/1/2) "))
                cv2.destroyWindow('end frame')
                if confirm == 1:
                    end = results[j][0]
                    break

                elif confirm == 2:  #Manual time
                    print("https://komali.dev/BotW-IL-Timer/")
                    print(file)
                    start = round(float(input("Start frame : "))*30)-2
                    end = round(float(input("End frame : "))*30)-1
                    break


            #Find the real start frame
            if start == 0:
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

            runs.append([file,start,end,duration,length])



        #Fonts
        fontpath1 = os.path.join(directory,"ressources","arial.ttf")
        font1 = ImageFont.truetype(fontpath1, 40)
        fontpath2 = os.path.join(directory,"ressources","ariali.ttf")
        font2 = ImageFont.truetype(fontpath2, 40)

        for file,start,end,duration,length in runs:
            video = os.path.join(directory, "untimed runs",file)
            cap = cv2.VideoCapture(video)

            #Create file with timer
            destination2 = os.path.join(directory,"timed runs",f"{duration} temp timer {file}")
            fourcc = cv2.VideoWriter_fourcc('m', 'p', '4', 'v')
            out = cv2.VideoWriter(destination2, fourcc, 30.0, (1920,1080))

            exportedRuns += 1
            print(f"exporting video {exportedRuns}/{totalRuns}")
            with tqdm(total=length, bar_format='{l_bar}{bar}|{n}/{total}') as pbar:
                for i in range(length):
                    ret, frame = cap.read()
                    frame = cv2.resize(frame, (1920, 1080))
                    frame2 = frame.copy()

                    if i<start:
                        time = 0
                    elif i<end:
                        time = (i-start)*(1/30)
                    else:
                        time = (end-start)*(1/30)
                    time = f"{str(int(time//60)).zfill(2)}:{format((time%60),'.3f').zfill(6)}".replace('.',',')

                    cv2.rectangle(frame, (827,60), (1089,61), (0,0,0), 50)
                    frame = cv2.addWeighted(frame,0.65,frame2,0.35,-1)

                    frame = cv2.addWeighted(timer,1,frame,1,1)


                    img_pil = Image.fromarray(frame)
                    draw = ImageDraw.Draw(img_pil)
                    draw.text((873, 38),  time, font = font1)

                    frame = np.array(img_pil)

                    #font = cv2.FONT_HERSHEY_SIMPLEX
                    #cv2.putText(frame, time, (881, 71), font1, 1, (255, 255, 255), 2, cv2.LINE_4)
                    out.write(frame)
                    pbar.update(1)
            cv2.waitKey(1)
            cap.release()
            out.release()


            #Move and change file name
            destination1 = os.path.join(directory,"timed runs",f"{duration} {file}")
            os.replace(video,destination1)

            #Export audio
            destination3 = os.path.join(directory,"timed runs",f"{duration} timer {file}")
            movie = VideoFileClip(destination1)
            aud = movie.audio

            #aud = AudioFileClip.subclip(aud, t_start=0, t_end=int(length)/30)


            new = VideoFileClip(destination2)
            new.audio = aud

            print(f"\nadding audio {exportedRuns}/{totalRuns}")


            new.write_videofile(destination3)

            new.close()
            aud.close()
            movie.close()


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
    with open(os.path.join(directory,"compilation","rules.txt"),"r") as file:
        rules = file.readlines()
    description = open(os.path.join(directory, "compilation", "description.txt"), "w")
    description.write(f"Rules :\n{''.join(rules[3:])}\n\n\nResults :\n")
    place = ["1st", "2nd", "3rd"]
    discord = [":placefirstdiamond:",":placesecondsapphire:",":placethirdruby:",":placefourthtopaz:",":placefifthluminousstone:",":placesixthopal:",":placeseventhamber:",":placeeighthflint:"]
    cleanRanks = []

    r = 1
    with open(os.path.join(directory, "compilation", "ranks.txt"), "w") as out:
        out.write("Clean ranks :\n\n")
        for file in files:
            if r != 1:
                d = float(format(float(file[0]) - float(t),".3f"))
            t = format(float(file[0]),".3f")  #time
            p = file[2].replace(".mp4", "")  #player
            if r < 4:
                out.write(f"{place[r-1]} {p} - {t}s\n")
                description.write(f"{place[r-1]} {p} - {t}s\n")
                cleanRanks.append(f"{place[r-1]} {p} - {t}s")
                if r == 1:
                    cleanRanks.append("")
                else:
                    cleanRanks.append(f"+{d}s")
            else:
                out.write(f"{r}th {p} - {t}s\n")
                description.write(f"{r}th {p} - {t}s\n")
                cleanRanks.append(f"{r}th {p} - {t}s")
                cleanRanks.append(f"+{d}s")
            r += 1

    description.write("\n\nTimestamps :\n0:00 Rules\n")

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

    #Write timestamps

    with(open(os.path.join(directory,"compilation","ranks.txt"),"a")) as out:
        out.write("\n\nTimestamps :\n\n")
        out.write("0:00 Rules\n")
        time = 8
        r = len(files)
        for file in files:
            t = format(float(file[0]),".3f")  #time
            p = file[2].replace(".mp4", "")  #player
            stamp = f"{round(time)//60}:{str(round(time)%60).zfill(2)}"

            if r < 4:
                out.write(f"{stamp} {place[r-1]} {p} - {t}s\n")
                description.write(f"{stamp} {place[r-1]} {p} - {t}s\n")
            else:
                out.write(f"{stamp} {r}th {p} - {t}s\n")
                description.write(f"{stamp} {r}th {p} - {t}s\n")
            r -= 1

            name = " ".join([str(x) for x in file])
            video = os.path.join(directory, "timed runs",name)
            video = VideoFileClip(video)
            length2 = video.duration
            video.close()

            time += length2
            time += 0.9

    description.write("\n\nDon't hesitate to join the shrine race / IL discord : https://discord.gg/p38n5tk\nAnd also don't hesitate to check the IL leaderboard https://www.speedrun.com/botw/individual_levels")

    description.close()



#Video
    print("Writing rules")
    destination = os.path.join(directory,"compilation","temp.mp4")
    fourcc = cv2.VideoWriter_fourcc('m', 'p', '4', 'v')
    out = cv2.VideoWriter(destination, fourcc, 30.0, (1920,1080))

    black = os.path.join(directory,"ressources","blackscreen.png")
    black = cv2.imread(black)
    fontpath = os.path.join(directory,"ressources","HyliaSerif.ttf")
    font = ImageFont.truetype(fontpath, 50)
    font2 = ImageFont.truetype(fontpath, 40)
    font3 = ImageFont.truetype(fontpath, 120)
    font4 = ImageFont.truetype(fontpath, 80)
    font5 = ImageFont.truetype(fontpath, 200)

    sheikah = os.path.join(directory,"ressources","sheikah4.png")
    sheikah = cv2.imread(sheikah)
    coeur = os.path.join(directory,"ressources","coeur.png")
    coeur = cv2.imread(coeur)


    #Write rules
    W, H, hh = (1920,1080, 0)


    txt2 = [] #text, width, height

    for txt in rules:
        if txt[0] == ":":
            thisfont = font3
        else:
            thisfont = font

        ascent, descent = thisfont.getmetrics()
        w = thisfont.getmask(txt).getbbox()[2]
        h = thisfont.getmask(txt).getbbox()[3] + descent
        hh += h

        txt2.append([txt,w,h])

    with tqdm(total=240, bar_format='{l_bar}{bar}|{n}/{total}') as pbar:
        for i in range(220):

            img_pil = Image.fromarray(sheikah)
            decal = i/2
            decal2 = ((i-180)/2)**2/70-50

            background = img_pil.crop((0+decal, 660-decal-decal2, 960+decal, 1200-decal-decal2))


            background = background.resize((1920,1080))


            draw = ImageDraw.Draw(background)

            c = 0
            for txt in txt2:
                inc = c * hh / len(txt2)

                if txt[0][0] == ":":
                    thisfont = font3
                    writetxt = "  " + txt[0][1:-2]
                else:
                    thisfont = font
                    writetxt = txt[0]


                draw.text(((W-txt[1])/2,(H-txt[2]-hh)/2 + inc),  writetxt, font = thisfont)
                c += 1

            img = np.array(background)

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
    place = ["1st", "2nd", "3rd"]
    colors = [(55,175,212,255),(192,192,192,255),(77,120,151,255)]
    rank = len(files)
    with tqdm(total=length, bar_format='{l_bar}{bar}|{n}/{total}') as pbar:
        for file in files:
            if rank != len(files):
                d = format(float(file[0]) - t, '.3f') #difference
            t = float(file[0])  #time
            p = file[2].replace(".mp4", "")  #player

            name = " ".join([str(x) for x in file])
            video = os.path.join(directory, "timed runs",name)
            tracklist.append(video)


            #Find length of video (for the progress bar)
            cap = cv2.VideoCapture(video)
            length2 = int(cap.get(7))


            if rank < 4:
                text_str = f"{place[rank-1]} {p}"
                color = colors[rank-1]
            else:
                text_str = f"{rank}th {p}"
                color = (255,255,255,255)


            #Find text size
            ascent, descent = font.getmetrics()
            ascent2, descent2 = font2.getmetrics()

            text_width = font.getmask(text_str).getbbox()[2]
            text_height = font.getmask(text_str).getbbox()[3] + descent
            if rank != len(files):
                d_width = font2.getmask(d).getbbox()[2]
                d_height = font2.getmask(d).getbbox()[3] + descent2



            for i in range(length2):
                ret, frame = cap.read()
                frame = cv2.resize(frame, (1920, 1080))
                frame2 = frame.copy()

                #Shape
                #Function -30 --> text_width + 43

                if i > 90 and i < 125:
                    m = (i-90)/35
                    dif = text_width+73
                    adv = int((1+2.70158*(m-1)**3+1.70158*(m-1)**2) * dif -30)
                elif i < 91:
                    adv = -30
                else:
                    adv = text_width+43

                cv2.rectangle(frame, (-30,300), (adv,310), (0,0,0), 50)




                frame = cv2.addWeighted(frame,0.75,frame2,0.25,-1)

                img_pil = Image.fromarray(frame)
                draw = ImageDraw.Draw(img_pil)

                #Side text
                draw.text((30, 273),  text_str, font = font, fill = color)
                img = np.array(img_pil)

                if i < 110:
                    alpha = 0
                elif i < 135:
                    alpha = (i - 110) / 25
                else:
                    alpha = 1

                img = cv2.addWeighted(img, alpha, frame, 1-alpha, -1)



                if rank != len(files):
                    if i > length2-100:
                        #Pil manipulating
                        img_pil2 = Image.fromarray(img)
                        shape = img_pil2.crop((0, 0, 1900, 87))
                        draw = ImageDraw.Draw(img_pil2)


                        m = (i-length2+100)/60
                        if m > 1:
                            m = 1

                        #Ease out exp 45 --> 90
                        adv = (1 - 2**(-10*m)) * 45 + 45


                        draw.text(((1920-d_width)/2,adv), d, font = font2, fill=(0,0,255,255))

                        img_pil2.paste(shape)

                        img = np.array(img_pil2)


                if i > length2-26:
                    alpha = (26+i-length2)/26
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

    ##Add ending

    print("Writing ending")
    excess = max(int((len(cleanRanks)-10)/2),0)
    frames = 500 + 60*excess

    timing = 188-frames/30
    start = randint(0,int(timing))
    fairies = os.path.join(directory,"ressources","fairies.mp4")
    fairies = VideoFileClip(fairies).subclip(start,start+frames/30) #limit 188
    u_green = np.array([0, 0, 0])
    l_green = np.array([255, 255, 255])



    with tqdm(total=frames+20, bar_format='{l_bar}{bar}|{n}/{total}') as pbar:
        for i in range(frames):

            img_pil = Image.fromarray(sheikah)
            decal = cos(i/230)*100+140
            decal2 = 180*sin(i/100)+170

            background = img_pil.crop((0+decal, 660-decal-decal2, 960+decal, 1200-decal-decal2))

            background = background.resize((1920,1080))

            #Add fairies
            frame = fairies.get_frame(i/30)
            mask = cv2.inRange(frame, l_green, u_green)
            res = cv2.bitwise_and(frame, frame, mask = mask)

            ima = frame - res
            back = np.where(ima == 0, background, ima)
            background = Image.fromarray(back)



            if i < frames - 200:
                add = background.crop((0,0,1920,330))
                draw = ImageDraw.Draw(background)


                if excess == 0:
                    decaltxt = 0
                else:
                    if i < 100:
                        decaltxt = 0
                    elif i < frames-100:
                        decaltxt = (excess+6)*(-cos(pi*(i-100)/(frames-200))+1)/2
                    else:
                        decaltxt = excess+6


                for j in range(len(cleanRanks)):
                    if not j%2:
                        if j < 5:
                            couleur = colors[j//2]
                        else:
                            couleur = "white"
                        draw.text((200, 400+140*(j//2-decaltxt)),  cleanRanks[j], font = font4, anchor = "lt", fill = couleur)
                    else:
                        draw.text((W-200, 440+140*(j//2-decaltxt)),  cleanRanks[j], font = font, anchor = "rt", fill=(0,0,255,255))

                background.paste(add)
                draw.text((W/2,100), "Ending ranks", font = font5, anchor="mt")

                if i < 65:
                    m = 800*sin(pi*i/130)
                elif i > frames - 240:
                    m = 800-800*sin(pi*(65+1.5*(frames-200-i))/130)
                else:
                    m = 800
                draw.line((960-m,330,960+m,330))


            else:
                draw = ImageDraw.Draw(background)

                draw.text((960,240), "GGs to all participants !", font = font3, anchor = "mm")
                draw.text((960,540), "Thank you for watching !", font = font3, anchor = "mm")
                draw.text((960,840), "See you next task !", font = font3, anchor = "mm")

            img = np.array(background)


            if i < 40:
                alpha = i/40
                img = cv2.addWeighted(img, alpha, black, 1-alpha, -1)
            elif i > frames-60:
                alpha = (frames - i) / 60
                img = cv2.addWeighted(img, alpha, black, 1-alpha, -1)
            elif i > frames-220 and i < frames-180:
                alpha = abs((frames - i - 200) / 40)
                img = cv2.addWeighted(img, alpha, back, 1-alpha, -1)
            elif i > frames-200:
                img = cv2.addWeighted(img, 0.985, coeur, 0.01, -1)


            out.write(img)
            pbar.update(1)

        for i in range(20):
            out.write(black)
            pbar.update(1)

        out.release()
        fairies.close()

    #Write audio
    destination2 = os.path.join(directory,"compilation","compilation.mp4")


    audio = AudioFileClip(os.path.join(directory,"ressources", "shrine_start.mp3"))
    audio = AudioFileClip.subclip(audio, t_start=0, t_end=8)

    silence = AudioFileClip(os.path.join(directory,"ressources", "silence.mp3"))
    silence = AudioFileClip.subclip(silence, t_start=1, t_end=2)
    musique = AudioFileClip(os.path.join(directory,"ressources","music.mp3"))
    musique = AudioFileClip.subclip(musique,t_start=0, t_end=frames/30).volumex(0.7)
    musique = musique.fx(audio_fadeout,1)

    #Create audio subclip
    tracklist2 = []

    for i in range(len(tracklist)):
        cap = cv2.VideoCapture(tracklist[i])
        length = cap.get(7)/30
        cap.release()
        trackAudio = VideoFileClip(tracklist[i]).audio
        trackAudio = AudioFileClip.subclip(trackAudio, t_start=0, t_end=length)
        tracklist[i] = trackAudio
    #trackAudio.close()

    #tracklist = [VideoFileClip(track).audio for track in tracklist]


    for j in range(len(tracklist),0,-1):
        tracklist.insert(j,silence)

    new = VideoFileClip(destination)
    new.audio = concatenate_audioclips([audio] + tracklist + [musique])

    print("Video :", new.duration, "\nAudio :", new.audio.duration, "\nSilence :", silence.duration, "\nSound :", audio.duration)

    print("adding audio")
    new.write_videofile(destination2)

    new.close()



a = int(input("Time ? (0/1) "))
if a == 1:
    time()
a = int(input("Comp ? (0/1) "))
if a == 1:
    comp()



#Image 410.07 --> 12302.1
#Audio 411.31 --> 12339.3
#Silence 1 --> 30
#Rules 8 --> 240
#Difference 37.2

#Real difference from files 37.3

#This image/audio desynch is really annoying but I kinda managed to get around it



#Credit goes to The™ French™ Python™ expert™