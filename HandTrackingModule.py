# import libraries
import cv2                  # library opencv
import mediapipe as mp      # library mediapipe
import time                 # to check the frame rate

# create class
class handDetector():
    def __init__(self,mode=False,maxHands=2, complexity=1, detectionCon=0.5, trackCon = 0.5):        # initialization
        self.mode = mode                # create an object and an object has own variables (self.mode)
        self.maxHands = maxHands        # whenever we use variables of an object, we'll call self.something
        self.complexity = complexity
        self.detectionCon = detectionCon        # Con means confidence
        self.trackCon = trackCon

        self.mpHands = mp.solutions.hands
        self.hands = self.mpHands.Hands(self.mode,self.maxHands,self.complexity,self.detectionCon,self.trackCon)
        self.mpDraw = mp.solutions.drawing_utils

    def findHands(self, img, draw=True):
        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # ===== New UPDATES 2 -- add self. in front of results
        self.results = self.hands.process(imgRGB)
        # print(results.multi_hand_landmarks)

        if self.results.multi_hand_landmarks:
            for handLms in self.results.multi_hand_landmarks:
        # =====
                if draw:
                    self.mpDraw.draw_landmarks(img, handLms, self.mpHands.HAND_CONNECTIONS)
        return img

    # ===== UPDATES NEW 1
    # create function to find position landmark
    def findPosition(self, img, handNo=0, draw=True):

        lmList = []     # prepare list for landmark position

        # check whether hand (landmark) is detected or not
        if self.results.multi_hand_landmarks:
            myHand = self.results.multi_hand_landmarks[handNo]      # get particular number landmark, which is handNo=0

            for id, lm in enumerate(myHand.landmark):
                # print(id, lm)
                h, w, c = img.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                # print(id, cx, cy)
                lmList.append([id, cx, cy])
                if draw:
                    cv2.circle(img, (cx, cy), 10, (255, 0, 255), cv2.FILLED)

        return lmList   # return landmark list
    # =====

def main():
    # frame rate (fps)
    pTime = 0       # previous time
    cTime = 0       # current time

    # create video object using webcam
    cap = cv2.VideoCapture(5)   # capture frame using integrated webcam on laptop
                                # we can use webcam number 1 or 2 or 3

    detector = handDetector()   # refers to class " handDetector() " and get images

    while True:
        success, img = cap.read()  # read frames which have been captured

        img = detector.findHands(img)    # put images from detector into method findHands

        # ===== NEW UPDATES 3
        lmList = detector.findPosition(img)
        if len(lmList) != 0:
            print(lmList[4])        # print landmark of end of thumb (number 4)
        # =====

        # before display we create cTime, fps and pTime
        cTime = time.time()
        fps = 1 / (cTime - pTime)
        pTime = cTime

        # show label of fps in string (integer)
        cv2.putText(img, str(int(fps)), (10, 70), cv2.FONT_HERSHEY_PLAIN, 3, (255, 0, 255), 3)

        cv2.imshow("Image", img)
        cv2.waitKey(1)  # delay 1 sec

if __name__ == "__main__":
    main()
