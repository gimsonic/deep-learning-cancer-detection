"""Shared preprocessing. No model loading, prediction, or training in this module.

8-bit TIFFs must be axial CT exports windowed to [-1000, 400] HU.
Other encodings require an explicit intensity mode; lost HU cannot be recovered.
"""
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageOps

CANVAS_SIZE = 512
HU_WINDOW = (-1000., 400.)
PREPROCESS_VERSION = 'ct-window-v1'


def normalize_intensity(array, mode='auto'):
    a = np.asarray(array)
    if a.ndim == 3:
        if a.shape[-1] not in (3, 4):
            raise ValueError('Expected a grayscale CT image, not a volume in the channel axis.')
        if not np.allclose(a[...,0], a[...,1], atol=2) or not np.allclose(a[...,0],a[...,2],atol=2):
            raise ValueError('Colour images are unsupported. Export grayscale axial CT.')
        a = a[...,0]
    if a.ndim != 2 or min(a.shape) < 32 or max(a.shape) > 8192:
        raise ValueError('Expected a 2D CT slice with each dimension between 32 and 8192 pixels.')
    if not np.isfinite(a).all():
        raise ValueError('The image contains NaN or infinite pixel values.')
    if mode == 'auto':
        if a.dtype == np.uint8 or (a.dtype.kind == 'u' and a.max() <= 255):
            mode = 'windowed8'
        else:
            raise ValueError('Ambiguous TIFF intensity encoding. Specify hu, unit, uint16, or windowed8.')
    x = a.astype(np.float32)
    if mode == 'hu':
        x = (x - HU_WINDOW[0]) / (HU_WINDOW[1] - HU_WINDOW[0])
    elif mode == 'windowed8':
        if x.min() < 0 or x.max() > 255:
            raise ValueError('windowed8 requires pixels in [0,255].')
        x /= 255.
    elif mode == 'uint16':
        if x.min() < 0 or x.max() > 65535:
            raise ValueError('uint16 requires pixels in [0,65535].')
        x /= 65535.
    elif mode == 'unit':
        if x.min() < 0 or x.max() > 1:
            raise ValueError('unit requires pixels in [0,1].')
    else:
        raise ValueError('Unknown intensity mode: '+mode)
    x = np.clip(x,0,1)
    if x.std() < .005:
        raise ValueError('Blank or nearly constant input cannot be analyzed.')
    return x


def to_canvas(image, size=CANVAS_SIZE):
    h,w = image.shape
    scale = min(size/w,size/h)
    nw,nh = max(1,round(w*scale)),max(1,round(h*scale))
    resized = cv2.resize(image,(nw,nh),interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_LINEAR)
    left,top=(size-nw)//2,(size-nh)//2
    out=np.zeros((size,size),np.float32)
    out[top:top+nh,left:left+nw]=resized
    return out,{'original_width':w,'original_height':h,'scale_x':nw/w,'scale_y':nh/h,'left':left,'top':top}


def read_tiff(path, mode='auto', frame=0):
    path=Path(path)
    if path.suffix.lower() not in ('.tif','.tiff'):
        raise ValueError('The input must be a .tif or .tiff file.')
    with Image.open(path) as im:
        count=getattr(im,'n_frames',1)
        if not 0 <= frame < count:
            raise ValueError(f'Frame must be between 0 and {count-1}.')
        im.seek(frame)
        a=np.asarray(ImageOps.exif_transpose(im)).copy()
    out,meta=to_canvas(normalize_intensity(a,mode))
    meta.update({'frames':count,'frame':frame,'intensity_mode':mode,'preprocess_version':PREPROCESS_VERSION})
    return out,meta


def extract_patch(canvas, x, y, size=96):
    # Zero padding uses the same outside-window value as the full CT canvas.
    padded=np.pad(canvas,((size,size),(size,size)))
    ix,iy=int(round(x))+size,int(round(y))+size
    patch=padded[iy-size//2:iy+size//2,ix-size//2:ix+size//2]
    if patch.shape != (size,size):
        raise ValueError('Candidate centre is outside the image.')
    return patch.astype(np.float32)


def detector_input(canvas):
    resized=cv2.resize(canvas,(384,384),interpolation=cv2.INTER_AREA)
    # Match the audited uint8 training cache exactly.
    return np.round(resized*255).astype(np.float32)/255.


def original_point(x,y,meta):
    return [(x-meta['left'])/meta['scale_x'],(y-meta['top'])/meta['scale_y']]


def candidate_input(canvas,x,y):
    views=[cv2.resize(extract_patch(canvas,x,y,size),(128,128),interpolation=cv2.INTER_LINEAR) for size in (64,96,160)]
    return np.round(np.stack(views)*255).astype(np.float32)/255.
