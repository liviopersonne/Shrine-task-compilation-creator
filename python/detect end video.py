import imageio as iio
from PIL import Image
import numpy as np
import os
import cv2

template = cv2.imread('fichiers/Image analysis/shape.png', 0)
methods = [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED, cv2.TM_CCORR_NORMED, cv2.TM_CCOEFF, cv2.TM_CCOEFF_NORMED]

for file in os.listdir('fichiers/Image analysis/end frames'):
    os.remove(f"fichiers/Image analysis/end frames/{file}")

reader = iio.get_reader('fichiers/Image analysis/4.133.mp4')
startp = []
results = []
for i, im in enumerate(reader):
    img = Image.fromarray(im, 'RGB')
    cimg = im[:, :, ::-1].copy()
    cimg = cv2.resize(cimg, (1280, 720))
    cimg = cv2.cvtColor(cimg, cv2.COLOR_BGR2GRAY)

    img2 = cimg[553:605, 719:868]
    results.append((i,float(cv2.matchTemplate(img2, template, cv2.TM_SQDIFF)),im))

results.sort(key=lambda tup: tup[1])
for j in range(10):
    print(results[j][0])
    cv2.imwrite(f'fichiers/Image analysis/end frames/{j}.png', results[j][2])
    cv2.imshow('hello', results[j][2])
    cv2.waitKey(0)
    cv2.destroyAllWindows