# import beberapa libraries yang diperlukan
import cv2
import time
import numpy as np

# import module
import HandTrackingModule as htm

# import library math
import math

# import library pycaw
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

# buat dimensi gambar capture
wCam, hCam = 640, 480

# cek apakah webcam berfungsi
cap = cv2.VideoCapture(5)       # webcam bawaan laptop id=0
# setting id lebar dan tinggi dimensi
cap.set(3, wCam)
cap.set(4, hCam)
# tentukan previous time adalah 0 (nol)
pTime = 0

# membuat object
detector = htm.handDetector(detectionCon=0.7)

# blok kode terkait audio volume control
devices = AudioUtilities.GetSpeakers()
volume = devices.EndpointVolume
# volume.GetMute()                              # kita tidak membutuhkan ini
# volume.GetMasterVolumeLevel()                 # kita tidak membutuhkan ini
volRange = volume.GetVolumeRange()

# tentukan nilai volume range untuk min dan maks
minVol = volRange[0]
maxVol = volRange[1]

# definisikan variable
vol = 0
volBar = 400
volPer = 0

while True:
    success, img = cap.read()   # membaca capture video

    # mencari 'hand'
    img = detector.findHands(img)        # methode findHands() sudah kita buat di module

    # mendapatkan posisi landmark
    lmList = detector.findPosition(img, draw=False)
    if len(lmList) != 0:        # supaya tidak muncul error saat tidak ada tangan yang tercaptured
        # print(lmList[4], lmList[8])        # memunculkan posisi landmark dengan id 4 dan 8

        # membuat variable dari posisi id 4 dan id 8
        x1, y1 = lmList[4][1], lmList[4][2]
        x2, y2 = lmList[8][1], lmList[8][2]

        # menentukan posisi tengah garis diantara id 4 dan id 8
        cx, cy = (x1 + x2) // 2, (y1 + y2) // 2

        # membuat circle (lingkaran penanda) id 4 dan 8
        cv2.circle(img, (x1, y1), 15, (255, 0, 255), cv2.FILLED)
        cv2.circle(img, (x2, y2), 15, (255, 0, 255), cv2.FILLED)

        # membuat garis diantara id 4 dan id 8
        cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 3)

        # membuat circle posisi tengah garis diantara id 4 dan id 8
        cv2.circle(img, (cx, cy), 15, (255, 0, 255), cv2.FILLED)

        length = math.hypot(x2 - x1, y2 - y1)
        # print(length)

        # range panjang garis landmark id 4 dan id 8 adalah 50 – 300
        # range volume dari -65 – 0

        vol = np.interp(length,[50,300],[minVol, maxVol])
        # membuat range volume bar
        volBar = np.interp(length, [50, 300], [400, 150])
        # mengkonversikan persentase untuk ditampilkan pada volume bar
        volPer = np.interp(length, [50, 300], [0,100])

        # print(vol)                # menampilkan range volume saja
        print(int(length), vol)     # menampilkan range panjangnya garis dan range voumenya
        volume.SetMasterVolumeLevel(vol, None)

        # jika tak ada jarak (dalam hal ini <50 ubah menjadi hijau
        if length < 50:
            cv2.circle(img, (cx, cy), 15, (0, 255, 0), cv2.FILLED)

    # membuat garis kotak untuk volume bar
    cv2.rectangle(img, (50, 150), (85, 400), (0, 255, 0), 3)
    # membuat fiiled kotak yang naik turun sesuai dengan nilai range volumenya
    cv2.rectangle(img, (50, int(volBar)), (85, 400), (0, 255, 0), cv2.FILLED)

    # menambahkan teks persentase pada volume bar
    cv2.putText(img, f'{int(volPer)} %', (40, 450), cv2.FONT_HERSHEY_COMPLEX,
                1, (0, 255, 0), 3)

    # menambahkan frame rate
    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime

    # menuliskan frame rate
    cv2.putText(img, f'FPS: {int(fps)}', (40, 50), cv2.FONT_HERSHEY_COMPLEX,
                1, (255, 0, 0), 3)

    cv2.imshow("Img", img)
    cv2.waitKey(1)              # 1 milisec delay