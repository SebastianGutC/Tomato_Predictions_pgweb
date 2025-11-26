
from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
from PIL import Image
from sqlalchemy import desc
import base64
import os
from .config import UPLOAD_FOLDER
from .models.utils import save_upload_file, mask_to_base64_pil
from .models.segmenter import predict_segment
from .models.classifier import predict_class
from .models.draws import draw_segmentation, draw_classification, image_np_to_base64
from .db import SessionLocal, engine
from .db_models import Base, Upload, Prediction

print("\n=== FLASK BACKEND CARGADO CORRECTAMENTE ===\n")
Base.metadata.create_all(bind=engine)

app = Flask(__name__)
CORS(app)

@app.after_request
def apply_cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "POST, GET, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response

@app.route("/")
def root():
    return jsonify({"status": "running"})

# ------------------------------ SEGMENT ------------------------------
@app.route("/predict/segment", methods=["POST"])
def route_segment():
    print("➡️ POST /predict/segment")
    if "file" not in request.files:
        return jsonify({"error": "no file provided"}), 400
    
    file = request.files["file"]
    fname, path = save_upload_file(file)
    pil = Image.open(path).convert("RGB")
    np_img = np.array(pil)
    
    # PREDICT - Segmentar tomates
    detections = predict_segment(np_img)
    
    if not detections:
        return jsonify({"error": "No se detectó ningún tomate en la imagen"}), 400
    
    # Convertimos máscaras a base64 y ELIMINAMOS el ndarray
    cleaned = []
    for d in detections:
        new_d = {
            "conf": float(d["conf"]),
            "mask_b64": mask_to_base64_pil(d["mask"]) if d.get("mask") is not None else None
        }
        cleaned.append(new_d)
    
    # Imagen dibujada SOLO con máscaras poligonales (sin bbox)
    img_drawn = draw_segmentation(np_img, detections)
    img_b64 = image_np_to_base64(img_drawn)
    
    # Guardar BD
    db = SessionLocal()
    upload = Upload(filename=fname, filepath=path)
    db.add(upload)
    db.commit()
    db.refresh(upload)
    pred = Prediction(upload_id=upload.id, endpoint="segment", result=cleaned)
    db.add(pred)
    db.commit()
    db.close()
    
    return jsonify({
        "upload_id": upload.id,
        "detections": cleaned,
        "image_b64": img_b64
    })

# ------------------------------ CLASSIFY ------------------------------
@app.route("/predict/classify", methods=["POST"])
def route_classify():
    print("➡️ POST /predict/classify")
    if "file" not in request.files:
        return jsonify({"error": "no file provided"}), 400
    
    file = request.files["file"]
    fname, path = save_upload_file(file)
    pil = Image.open(path).convert("RGB")
    np_img = np.array(pil)
    
    # PRIMERO: Segmentar para encontrar tomates
    detections = predict_segment(np_img)
    
    if not detections:
        return jsonify({"error": "No se detectó ningún tomate en la imagen"}), 400
    
    # SEGUNDO: Clasificar cada tomate detectado
    results = []
    det_with_classes = []
    
    for d in detections:
        bbox = d["bbox"]
        x1, y1, x2, y2 = map(int, bbox)
        
        # Validar bbox
        if x2 <= x1 or y2 <= y1:
            continue
            
        # Recortar región del tomate
        crop = np_img[y1:y2, x1:x2]
        
        if crop.size == 0:
            continue
        
        # Clasificar el recorte
        cls = predict_class(crop)
        
        # Para guardar en BD
        res = {
            "bbox": bbox.tolist() if isinstance(bbox, np.ndarray) else bbox,
            "conf": float(d["conf"]),
            "class_label": cls["label"],
            "class_prob": float(cls["probability"])
        }
        results.append(res)
        
        # Para dibujar
        det_with_classes.append({
            "bbox": bbox,
            "conf": d["conf"],
            "class_label": cls["label"],
            "class_prob": cls["probability"]
        })
    
    if not results:
        return jsonify({"error": "No se pudieron clasificar los tomates detectados"}), 400
    
    # Dibujar con las clases y colores
    img_drawn = draw_classification(np_img, det_with_classes)
    img_b64 = image_np_to_base64(img_drawn)
    
    # DB
    db = SessionLocal()
    upload = Upload(filename=fname, filepath=path)
    db.add(upload)
    db.commit()
    db.refresh(upload)
    pred = Prediction(upload_id=upload.id, endpoint="classify", result=results)
    db.add(pred)
    db.commit()
    db.close()
    
    return jsonify({
        "upload_id": upload.id,
        "classifications": results,
        "image_b64": img_b64
    })

# ------------------------------ GET ALL PREDICTIONS ------------------------------
@app.route("/api/admin/predictions", methods=["GET"])
def get_all_predictions():
    """Obtiene todas las predicciones con información de uploads"""
    try:
        db = SessionLocal()
        
        # Query con JOIN para obtener uploads y predicciones
        predictions = db.query(Prediction).join(Upload).order_by(
            desc(Prediction.created_at)
        ).all()
        
        results = []
        for pred in predictions:
            upload = db.query(Upload).filter(Upload.id == pred.upload_id).first()
            
            result = {
                "id": pred.id,
                "upload_id": pred.upload_id,
                "filename": upload.filename,
                "endpoint": pred.endpoint,
                "result": pred.result,  # JSON data
                "created_at": pred.created_at.isoformat(),
                "uploaded_at": upload.uploaded_at.isoformat()
            }
            results.append(result)
        
        db.close()
        return jsonify({"predictions": results, "total": len(results)})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ------------------------------ GET PREDICTION BY ID ------------------------------
@app.route("/api/admin/predictions/<int:pred_id>", methods=["GET"])
def get_prediction_detail(pred_id):
    """Obtiene detalle completo de una predicción incluyendo la imagen"""
    try:
        db = SessionLocal()
        
        prediction = db.query(Prediction).filter(Prediction.id == pred_id).first()
        if not prediction:
            db.close()
            return jsonify({"error": "Prediction not found"}), 404
        
        upload = db.query(Upload).filter(Upload.id == prediction.upload_id).first()
        
        # Leer la imagen original
        image_b64 = None
        if os.path.exists(upload.filepath):
            with open(upload.filepath, "rb") as f:
                image_b64 = base64.b64encode(f.read()).decode("utf-8")
        
        result = {
            "id": prediction.id,
            "upload_id": prediction.upload_id,
            "filename": upload.filename,
            "filepath": upload.filepath,
            "endpoint": prediction.endpoint,
            "result": prediction.result,
            "created_at": prediction.created_at.isoformat(),
            "uploaded_at": upload.uploaded_at.isoformat(),
            "image_b64": image_b64
        }
        
        db.close()
        return jsonify(result)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ------------------------------ GET STATISTICS ------------------------------
@app.route("/api/admin/statistics", methods=["GET"])
def get_statistics():
    """Obtiene estadísticas generales"""
    try:
        db = SessionLocal()
        
        total_uploads = db.query(Upload).count()
        total_predictions = db.query(Prediction).count()
        
        # Contar por tipo de endpoint
        segments = db.query(Prediction).filter(Prediction.endpoint == "segment").count()
        classifications = db.query(Prediction).filter(Prediction.endpoint == "classify").count()
        
        # Obtener las últimas 5 predicciones
        recent = db.query(Prediction).order_by(desc(Prediction.created_at)).limit(5).all()
        recent_list = []
        for pred in recent:
            upload = db.query(Upload).filter(Upload.id == pred.upload_id).first()
            recent_list.append({
                "id": pred.id,
                "filename": upload.filename,
                "endpoint": pred.endpoint,
                "created_at": pred.created_at.isoformat()
            })
        
        stats = {
            "total_uploads": total_uploads,
            "total_predictions": total_predictions,
            "segmentations": segments,
            "classifications": classifications,
            "recent_predictions": recent_list
        }
        
        db.close()
        return jsonify(stats)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ------------------------------ GET UPLOADS ------------------------------
@app.route("/api/admin/uploads", methods=["GET"])
def get_all_uploads():
    """Obtiene todos los uploads"""
    try:
        db = SessionLocal()
        
        uploads = db.query(Upload).order_by(desc(Upload.uploaded_at)).all()
        
        results = []
        for upload in uploads:
            # Contar cuántas predicciones tiene este upload
            pred_count = db.query(Prediction).filter(
                Prediction.upload_id == upload.id
            ).count()
            
            results.append({
                "id": upload.id,
                "filename": upload.filename,
                "filepath": upload.filepath,
                "uploaded_at": upload.uploaded_at.isoformat(),
                "predictions_count": pred_count
            })
        
        db.close()
        return jsonify({"uploads": results, "total": len(results)})
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)


