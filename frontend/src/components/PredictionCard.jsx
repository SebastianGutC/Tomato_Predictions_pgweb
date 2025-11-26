import React from "react";
import "../styles/PredictionCard.css";

import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faDrawPolygon } from "@fortawesome/free-solid-svg-icons";
import { faBorderAll } from "@fortawesome/free-solid-svg-icons";

export default function PredictionCard({ prediction, onViewDetail }) {
  const getTypeInfo = () => {
    switch (prediction.endpoint) {
      case "segment":
        return {
          icon: <FontAwesomeIcon icon={faDrawPolygon} />,
          label: "Segmentation",
          color: "#f0b019ff",
          detail: `${prediction.result?.length || 0} tomatoes detected`
        };
      case "classify":
        return {
          icon: <FontAwesomeIcon icon={faBorderAll} />,
          label: "Classification",
          color: "#ff802bff",
          detail: prediction.result?.length
            ? `${prediction.result.length} classifications`
            : "View details"
        };
    }
  };

  const typeInfo = getTypeInfo();
  const date = new Date(prediction.created_at);
  const formattedDate = date.toLocaleString("es-ES", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit"
  });

  return (
    <div
      className="prediction-card"
      onClick={() => onViewDetail(prediction.id)}
    >
      <div className="prediction-card-header">
        <span className="prediction-card-icon"
        style={{ color: typeInfo.color }}
        >
          {typeInfo.icon}</span>

        <div>
          <div className="prediction-card-title">{typeInfo.label}</div>
          <div className="prediction-card-id">ID: {prediction.id}</div>
        </div>
      </div>

      <div className="prediction-card-body">
        <div className="prediction-card-section">
          <div className="prediction-card-label">
             Name uploaded
          </div>
          <div className="prediction-card-value">{prediction.filename}</div>
        </div>

        <div className="prediction-card-section">
          <div className="prediction-card-label">Date</div>
          <div className="prediction-card-date">{formattedDate}</div>
        </div>

        <div className="prediction-card-detail-box">
          {typeInfo.detail}
        </div>
      </div>

      <div
        className="prediction-card-footer"
        style={{ color: typeInfo.color }}
      >
        View Details
      </div>
    </div>
  );
}
