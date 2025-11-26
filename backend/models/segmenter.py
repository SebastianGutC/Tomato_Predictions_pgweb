
import numpy as np
from ultralytics import YOLO
from backend.config import SEGMENTER_PATH

# Cargar modelo de segmentación YOLO (se hace una vez al importar)
seg_model = YOLO(SEGMENTER_PATH)

def predict_segment(np_img, imgsz=640, conf_thres=0.25):

    # Predicción con YOLO
    results = seg_model.predict(np_img, imgsz=imgsz, conf=conf_thres, verbose=True)
    
    
    if not results:
        print("No hay resultados de YOLO")
        return []
    
    res = results[0]
    
    # Debug: Ver qué tiene el resultado
    print(f"   Tiene boxes: {hasattr(res, 'boxes')}")
    print(f"   Tiene masks: {hasattr(res, 'masks')}")
    
    if hasattr(res, 'boxes') and res.boxes is not None:
        print(f"   Número de boxes: {len(res.boxes)}")
        if len(res.boxes) > 0:
            print(f"   Clases detectadas: {res.boxes.cls.cpu().numpy()}")
            print(f"   Confianzas: {res.boxes.conf.cpu().numpy()}")
    
    detections = []
    
    # Si el modelo tiene máscaras de segmentación
    if hasattr(res, "masks") and res.masks is not None:
        masks = res.masks.data.cpu().numpy()  # (n, H_mask, W_mask)
        boxes = res.boxes.xyxy.cpu().numpy()   # (n, 4)
        confs = res.boxes.conf.cpu().numpy()   # (n,)
        
        for i in range(len(masks)):
            mask = masks[i].astype(bool)
            bbox = boxes[i].astype(int).tolist()
            conf = float(confs[i])
            
            detections.append({
                "bbox": bbox,
                "conf": conf,
                "mask": mask
            })
        
        return detections
    
    # Fallback: si solo hay bounding boxes (no máscaras)
    if hasattr(res, "boxes") and res.boxes is not None and len(res.boxes) > 0:
        boxes = res.boxes.xyxy.cpu().numpy()
        confs = res.boxes.conf.cpu().numpy()
        
        for i in range(len(boxes)):
            bbox = boxes[i].astype(int).tolist()
            conf = float(confs[i])
            
            detections.append({
                "bbox": bbox,
                "conf": conf,
                "mask": None
            })
        
        return detections
    
    return []
