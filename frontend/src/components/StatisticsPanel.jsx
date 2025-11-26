import React from "react";
import "../styles/StatisticsPanel.css";

import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faUpload } from "@fortawesome/free-solid-svg-icons";
import { faSearchengin } from "@fortawesome/free-brands-svg-icons";
import { faDrawPolygon } from "@fortawesome/free-solid-svg-icons";
import { faBorderAll } from "@fortawesome/free-solid-svg-icons";

export default function StatisticsPanel({ stats }) {
  const statCards = [
    {
      label: "Total Uploads",
      value: stats.total_uploads,
      icon: <FontAwesomeIcon icon={faUpload} />,
      color: "#fc331dff"
    },
    {
      label: "Total Predictions",
      value: stats.total_predictions,
      icon: <FontAwesomeIcon icon={faSearchengin} />,
      color: "#000000"
    },
    {
      label: "Segmentations",
      value: stats.segmentations,
      icon: <FontAwesomeIcon icon={faDrawPolygon} />,
      color: "#f0b019ff"
    },
    {
      label: "Classifications",
      value: stats.classifications,
      icon: <FontAwesomeIcon icon={faBorderAll} />,
      color: "#ff802bff"
    }
  ];

  return (
    <div className="statistics-container">
      {statCards.map((card, idx) => (
        <div
          key={idx}
          className="stat-card"
          style={{
            borderLeft: `12px solid ${card.color}`
          }}
        >
          <div className="icon-card">
            {card.icon}
          </div>
          <div className="value-card" style={{
            color: card.color,
          }}>
            {card.value}
          </div>
          <div className="label-card">
            {card.label}
          </div>
        </div>
      ))}
    </div>
  );
}