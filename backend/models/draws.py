import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image

# Colores por clase (BGR para OpenCV)
CLASS_COLORS = {
    "unripe": (0, 200, 200),    # Amarillo/Verde
    "ripe": (0, 255, 0),         # Verde brillante
    "damaged": (0, 0, 255),      # Rojo
    "old": (0, 165, 255)         # Naranja
}

def draw_segmentation(np_img, detections):
    """
    Dibuja SOLO máscaras poligonales con la etiqueta 'tomate' y confianza.
    NO dibuja bounding boxes.
    """
    img = np_img.copy()
    
    for d in detections:
        # ---- Dibujar máscara poligonal ----
        if "mask" in d and d["mask"] is not None:
            mask = d["mask"]
            
            # Asegurar que la máscara sea del tamaño correcto
            if mask.shape[:2] != (img.shape[0], img.shape[1]):
                mask = cv2.resize(
                    mask.astype(np.uint8), 
                    (img.shape[1], img.shape[0]), 
                    interpolation=cv2.INTER_NEAREST
                ).astype(bool)
            
            # Encontrar contornos de la máscara
            mask_uint8 = (mask.astype(np.uint8) * 255)
            contours, _ = cv2.findContours(
                mask_uint8, 
                cv2.RETR_EXTERNAL, 
                cv2.CHAIN_APPROX_SIMPLE
            )
            
            # Dibujar contornos poligonales
            cv2.drawContours(img, contours, -1, (0, 255, 0), 2)
            
            # Crear overlay coloreado para la máscara
            colored = img.copy()
            colored[:, :, 0] = np.where(mask, 255, img[:, :, 0])  # B
            colored[:, :, 1] = np.where(mask, 0, img[:, :, 1])    # G
            colored[:, :, 2] = np.where(mask, 0, img[:, :, 2])    # R
            img = cv2.addWeighted(img, 0.7, colored, 0.3, 0)
            
            # ---- Dibujar label "tomate" con confianza ----
            if contours:
                # Obtener el centro del contorno más grande
                largest_contour = max(contours, key=cv2.contourArea)
                M = cv2.moments(largest_contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                else:
                    cx, cy = largest_contour[0][0]
                
                # Label: "tomate (conf)"
                conf = d.get("conf", 0)
                label = f"tomate ({conf:.2f})"
                
                # Dibujar texto con fondo
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.6
                thickness = 2
                
                # Obtener tamaño del texto
                (text_width, text_height), baseline = cv2.getTextSize(
                    label, font, font_scale, thickness
                )
                
                # Dibujar fondo del texto
                cv2.rectangle(
                    img,
                    (cx - 5, cy - text_height - 5),
                    (cx + text_width + 5, cy + 5),
                    (0, 0, 0),
                    -1
                )
                
                # Dibujar texto
                cv2.putText(
                    img, label, (cx, cy),
                    font, font_scale, (0, 255, 0), thickness, cv2.LINE_AA
                )
    
    return img


def draw_classification(np_img, detections):
    """
    Dibuja bounding boxes con colores según la clase y etiquetas de clasificación.
    NO dibuja máscaras.
    """
    img = np_img.copy()
    
    for d in detections:
        # ---- Dibujar bbox con color según clase ----
        if "bbox" in d and "class_label" in d:
            x1, y1, x2, y2 = map(int, d["bbox"])
            
            # Obtener color según la clase
            class_label = d["class_label"]
            color = CLASS_COLORS.get(class_label, (0, 255, 0))
            
            # Dibujar rectángulo
            cv2.rectangle(img, (x1, y1), (x2, y2), color, 3)
            
            # ---- Dibujar label con clase y probabilidad ----
            class_prob = d.get("class_prob", 0)
            label = f"{class_label} ({class_prob:.2f})"
            
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.7
            thickness = 2
            
            # Obtener tamaño del texto
            (text_width, text_height), baseline = cv2.getTextSize(
                label, font, font_scale, thickness
            )
            
            # Dibujar fondo del texto
            cv2.rectangle(
                img,
                (x1, y1 - text_height - 10),
                (x1 + text_width + 10, y1),
                color,
                -1
            )
            
            # Dibujar texto
            cv2.putText(
                img, label,
                (x1 + 5, y1 - 5),
                font, font_scale, (255, 255, 255), thickness, cv2.LINE_AA
            )
    
    return img


def image_np_to_base64(image):
    """Convierte np.array a base64 PNG."""
    pil_img = Image.fromarray(image)
    buff = BytesIO()
    pil_img.save(buff, format="PNG")
    return base64.b64encode(buff.getvalue()).decode("utf-8")

