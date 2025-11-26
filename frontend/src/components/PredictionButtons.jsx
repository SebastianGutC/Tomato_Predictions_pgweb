import React from "react";
import "../styles/PredictionButtons.css";

export default function PredictionButtons({ onSegment, onClassify, loading }) {
  return (
    <div className="prediction-buttons">
      <button
        className={`predict-btn segment-btn ${loading ? "disabled" : ""}`}
        onClick={onSegment}
        disabled={loading}
      >
        {loading ? "⏳ Processing..." : "Segment"}
      </button>

      <button
        className={`predict-btn classify-btn ${loading ? "disabled" : ""}`}
        onClick={onClassify}
        disabled={loading}
      >
        {loading ? "⏳ Processing..." : "Classify"}
      </button>
    </div>
  );
}
