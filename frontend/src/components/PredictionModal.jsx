import React from "react";
import "../styles/PredictionModal.css";

import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faCircleInfo } from "@fortawesome/free-solid-svg-icons";

export default function PredictionModal({ prediction, onClose }) {
  const renderResultDetails = () => {
    if (!prediction.result) return null;

    if (prediction.endpoint === "segment") {
      return (
        <div className="seg-detect">
          <h4>Detecciones de Segmentación:</h4>
          {prediction.result.map((det, idx) => (
            <div key={idx} className="segment-box">
              <strong>Tomato #{idx + 1}</strong>
              <br />
              Confidence Level: {(det.conf * 100).toFixed(1)}%
            </div>
          ))}
        </div>
      );
    }

    if (prediction.endpoint === "classify") {
      return (
        <div className="clas-detect">
          <h4>Resultados de Clasificación:</h4>
          {prediction.result.map((cls, idx) => (
            <div
              key={idx}
              className={`classify-box classify-${cls.class_label}`}
            >
              <strong>Tomate #{idx + 1}</strong>
              <br />
              <span className="classify-label">
                {cls.class_label} ({(cls.class_prob * 100).toFixed(1)}%)
              </span>
              <br />
              <small>BBox: [{cls.bbox.join(", ")}]</small>
            </div>
          ))}
        </div>
      );
    }

    return <pre>{JSON.stringify(prediction.result, null, 2)}</pre>;
  };

  return (
    <div className="modal-overlay">
      <div className="modal-container">

        <button onClick={onClose} className="modal-close-btn">
          ×
        </button>

        <div className="modal-content">
          <h2 className="modal-title">
            <FontAwesomeIcon icon={faCircleInfo} />
            Detalle de Predicción #{prediction.id}
          </h2>

          {prediction.image_b64 && (
            <div className="modal-image-container">
              <h3>Upload image</h3>
              <img
                src={`data:image/png;base64,${prediction.image_b64}`}
                alt="Original"
                className="modal-image"
              />
            </div>
          )}

          <div>
            {renderResultDetails()}
          </div>
        </div>
      </div>
    </div>
  );
}
