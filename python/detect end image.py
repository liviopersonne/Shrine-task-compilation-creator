import numpy as np
import cv2

names = ["base image.png","base image 2.png","base image 3.png"]
template = cv2.imread('fichiers/Image analysis/shape.png', 0)

methods = [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED, cv2.TM_CCORR_NORMED, cv2.TM_CCOEFF, cv2.TM_CCOEFF_NORMED]

for method in methods:
    results = []
    for name in names:
        img = cv2.resize(cv2.imread(f'fichiers/Image analysis/{name}', 0), (1280, 720))
        img2 = img[553:605, 719:868]

        results.append(float(cv2.matchTemplate(img2, template, method)))
    print(results)
    if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
        print(max(results))
    else:
        print(min(results))









