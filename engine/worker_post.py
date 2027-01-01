import numpy as np, cv2

def fxaa(img):
    """Cheap FXAA-like: blend toward a small blur only on luma edges."""
    f = img.astype(np.float32)
    luma = f @ np.array([0.114, 0.587, 0.299], np.float32)
    gx = cv2.Sobel(luma, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(luma, cv2.CV_32F, 0, 1, ksize=3)
    e = np.clip((np.abs(gx) + np.abs(gy)) / 180.0, 0, 1)[..., None] * 0.75
    blur = cv2.GaussianBlur(f, (3, 3), 0.8)
    return (f * (1 - e) + blur * e).astype(np.uint8)


