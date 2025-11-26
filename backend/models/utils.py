
import os, io, uuid, base64
from PIL import Image
from backend.config import UPLOAD_FOLDER

def save_upload_file(file_storage):
    ext = os.path.splitext(file_storage.filename)[1].lower() or ".jpg"
    fname = f"{uuid.uuid4().hex}{ext}"
    path = os.path.join(UPLOAD_FOLDER, fname)
    file_storage.save(path)
    return fname, path

def mask_to_base64_pil(mask_array):
    # mask_array: numpy bool or 0-1 -> convert to PNG base64
    from PIL import Image
    import numpy as np
    arr = (mask_array.astype("uint8") * 255)
    pil = Image.fromarray(arr)
    buff = io.BytesIO()
    pil.save(buff, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buff.getvalue()).decode()


