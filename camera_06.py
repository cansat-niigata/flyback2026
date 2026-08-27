import numpy as np
import cv2
from picamera2 import Picamera2
import os

picam2 = Picamera2()

sk=0
sk_g=0

width=352
height=288
fps=15
area_threshold=1/3  
area_threshold_n=1/6    

os.system("v4l2-ctl --set-ctrl wide_dynamic_range=1 -d /dev/v4l-subdev0")
print("Setting HDR to ON")

picam2.configure(picam2.create_preview_configuration(main={"format": 'XRGB8888', "size": (width, height)}))
picam2.start()


def red_detect(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    #hsv_min = np.array([0, 200, 132])
    hsv_min = np.array([0,120,80])
    hsv_max = np.array([1, 255, 255])
    mask1 = cv2.inRange(hsv, hsv_min, hsv_max)

    #hsv_min = np.array([163, 200, 75])
    hsv_min = np.array([163,120,80])
    hsv_max = np.array([179, 255, 255])
    mask2 = cv2.inRange(hsv, hsv_min, hsv_max)

    return mask1+mask2


def blob(binary_img):
    label=cv2.connectedComponentsWithStats(binary_img)
    
    n = label[0] - 1
    data = np.delete(label[2], 0, 0)
    center = np.delete(label[3], 0, 0)
    maxblob = {}
    try:
        max_index = np.argmax(data[:, 4])
        maxblob["upper_left"] = (data[:, 0][max_index], data[:, 1][max_index]) 
        maxblob["width"] = data[:, 2][max_index]  
        maxblob["height"] = data[:, 3][max_index]  
        maxblob["area"] = data[:, 4][max_index]  
        maxblob["center"] = center[max_index]  
    except Exception as e:
        print(e)
    
    return maxblob



def camera_y():
    global width,height,fps,sk_g
    try:
        while(True):
            frame = picam2.capture_array()
            mask=red_detect(frame)
            target=blob(mask) 
            cv2.imshow("mask", mask)
            cv2.imshow('frame',frame)
            cv2.waitKey(1)
            
            try:
                center_x=int(target["center"][0])
                center_y=int(target["center"][1])
                if target["area"]<2:
                    val=0
                else:
                    val=1
            except Exception as e:
                val=0
                print(e)
                
            if val==1:
                cv2.circle(frame, (center_x, center_y), 18, (0, 200, 0),thickness=2, lineType=cv2.LINE_AA)
                cv2.circle(frame, (center_x, center_y), 12, (0, 200, 0),thickness=1, lineType=cv2.LINE_AA)
                cv2.line(frame,(center_x,center_y-18),(center_x,center_y+18),(0,200,0),1)
                cv2.line(frame,(center_x-18,center_y),(center_x+18,center_y),(0,200,0),1)
                cv2.putText(frame,'PURLE',(center_x-14, center_y-25),cv2.FONT_HERSHEY_PLAIN,1.0,(255,255,255),lineType=cv2.LINE_AA)
                cv2.putText(mask,'(x,y)=('+str(center_x)+','+str(center_y)+')',(10,70),cv2.FONT_HERSHEY_PLAIN,1.2,(255,255,255),lineType=cv2.LINE_AA)
            #cv2.line(frame,((int)(height/3),0),((int)(height/3),width),(0,0,0),3) 
            #cv2.line(frame,((int)((height/3)*2),0),((int)((height/3)*2),width),(0,0,0),3) 
            cv2.line(frame, (0, int(height/3)), (width, int(height/3)), (0, 0, 0), 3)
            cv2.line(frame, (0, int((height/3)*2)), (width, int((height/3)*2)), (0, 0, 0), 3)
            
            cv2.putText(frame,'CAM_window',(10,20),cv2.FONT_HERSHEY_PLAIN,1.0,(255,255,255),lineType=cv2.LINE_AA)
            cv2.putText(frame,'state:',(10,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
            
            if sk_g<3:
                if val==1:
                    ############################################# center(y) #############################################
                    if center_y>=(int)(height/3) and center_y<=(int)((height/3)*2):
                        cv2.putText(frame,'center',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                        print("center_y")
                    ############################################# back #############################################
                    elif center_y<(int)(height/3) and center_y>=0:
                        cv2.putText(frame,'back',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                        print("ga ahead")
                    ############################################# go ahead #############################################
                    elif center_y>(int)((height/3)*2) and center_y<=height:
                        cv2.putText(frame,'go ahead',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                        print("back")
                    ############################################ nowhere(y) ############################################
                else:
                    cv2.putText(frame,'search',(80,40),cv2.FONT_HERSHEY_PLAIN,1.3,(255,255,255),lineType=cv2.LINE_AA)
                    print("search_y")
    
    except KeyboardInterrupt:
        print("KeyboardInterrupt")
    finally:
        picam2.stop()
        cv2.destroyAllWindows()

        
        os.system("v4l2-ctl --set-ctrl wide_dynamic_range=0 -d /dev/v4l-subdev0")
        print("Setting HDR to OFF")


def main():
        camera_y()

if __name__ == "__main__":
    main()
