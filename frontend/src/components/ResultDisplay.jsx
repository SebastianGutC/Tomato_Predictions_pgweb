import React from "react";
import "../styles/ResultDisplay.css";

export default function ResultDisplay({ src, result }) {
  return (
    <div className="result-container">
      <h3 className="result-title">
        Processed Result
      </h3>
      
      {result && result.type === "segment" && (
        <div className="results">
          <p><strong>Type:</strong> Segmentation</p>
          <p><strong>Tomatoes detected:</strong> {result.data.detections?.length || 0}</p>
        </div>
      )}

      {result && result.type === "classify" && (
        <div className="results">
          <p><strong>Type:</strong> Classification</p>
          {result.data.classifications && result.data.classifications.length > 0 && (
            <div>
              {result.data.classifications.map((cls, idx) => (
                <p key={idx}>
                  <strong>Tomate #{idx + 1}:</strong> {cls.class_label} ({(cls.class_prob * 100).toFixed(1)}%)
                </p>
              ))}
            </div>
          )}
        </div>
      )}

      <img
        src={src}
        alt="Resultado procesado"
        className="img-result"
      />
    </div>
  );
}
