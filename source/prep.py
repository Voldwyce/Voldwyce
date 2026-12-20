import cv2, numpy as np, sys
def prep(src, dst, gamma=0.55, clip=2.5):
    im=cv2.imread(src); lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB)
    L=lab[...,0]; cl=cv2.createCLAHE(clipLimit=clip,tileGridSize=(8,8)).apply(L)
    lo,hi=np.percentile(cl,1),np.percentile(cl,99.7)
    x=np.clip((cl.astype(np.float32)-lo)/(hi-lo),0,1)**gamma
    lab[...,0]=(x*255).astype(np.uint8)
    out=cv2.cvtColor(lab,cv2.COLOR_LAB2BGR)
    hsv=cv2.cvtColor(out,cv2.COLOR_BGR2HSV); hsv[...,1]=cv2.multiply(hsv[...,1],1.25); out=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
    cv2.imwrite(dst,out)
if __name__=="__main__": prep(sys.argv[1],sys.argv[2])
