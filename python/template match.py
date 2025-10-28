import numpy as np
import cv2

img = cv2.resize(cv2.imread('fichiers/Image analysis/base image.png', 0), (1280, 720))
#cv2.imwrite('fichiers/Image analysis/output.png', img)
template = cv2.imread('fichiers/Image analysis/shape.png', 0)
h,w = template.shape

methods = [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED, cv2.TM_CCORR_NORMED, cv2.TM_CCOEFF, cv2.TM_CCOEFF_NORMED]
font = cv2.FONT_HERSHEY_SIMPLEX
org = (50, 50)
fontScale = 1
color = (255, 0, 0)
thickness = 3

for method in methods:
    img2 = img.copy()

    result = cv2.matchTemplate(img2, template, method)
    min_val, max_val, min_loc, max_loc = cv2.minMaxLoc(result)
    if method in [cv2.TM_SQDIFF, cv2.TM_SQDIFF_NORMED]:
        location = min_loc
        best = f"s {min_val}"
    else:
        best = f"b {max_val}"
        location = max_loc

    bottom_right = (location[0] + w, location[1] + h)
    print(best, location, bottom_right)

    cv2.rectangle(img2, location, bottom_right, 255, 5)
    cv2.putText(img2, str(method), org, font, fontScale, color, thickness, cv2.LINE_AA)
    cv2.imshow('Match', img2)
    cv2.waitKey(0)
    cv2.destroyAllWindows

print(0)







