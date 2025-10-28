import imageio as iio
from PIL import Image
import numpy as np
import os

#im = iio.imread('fichiers/Image analysis/gpb.png')
#print(im.shape)

reader = iio.get_reader('fichiers/Image analysis/4.300.mp4')
startp = []
for i, im in enumerate(reader):
    #print('Mean of frame %i is %1.1f' % (i, im.mean()))
    #print(f"Mean of frame {i} is {round(im.mean(),2)}")
    if i-1 in startp:
        if round(im.mean(),2)==0:
            startp[-1] = i
        else:
            startp[-1] = (i-1,im)
    elif round(im.mean(),2)==0:
        startp.append(i)

for file in os.listdir('fichiers/Image analysis/start frames'):
    os.remove(f"fichiers/Image analysis/start frames/{file}")

for g in startp:
    n,im = g
    img = Image.fromarray(im, 'RGB')
    img.save(f'fichiers/Image analysis/start frames/{n}.png')
    #img.show()

#im = Image.open('fichiers/Image analysis/gpb.png')
#im.show()