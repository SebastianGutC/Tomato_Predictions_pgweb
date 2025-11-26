import React, { useState, useEffect } from "react";
import { fetchPredictions, fetchPredictionDetail, fetchStatistics } from "../api";
import PredictionCard from "../components/PredictionCard";
import PredictionModal from "../components/PredictionModal";
import StatisticsPanel from "../components/StatisticsPanel";
import "../styles/AdminPanel.css";

import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import { faArrowRotateRight } from "@fortawesome/free-solid-svg-icons";
import { faSpinner } from "@fortawesome/free-solid-svg-icons";


export default function AdminPanel() {
  const [predictions, setPredictions] = useState([]);
  const [statistics, setStatistics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedPrediction, setSelectedPrediction] = useState(null);
  const [showModal, setShowModal] = useState(false);
  const [filter, setFilter] = useState("all");

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [predsData, statsData] = await Promise.all([
        fetchPredictions(),
        fetchStatistics()
      ]);
      
      setPredictions(predsData.predictions || []);
      setStatistics(statsData);
    } catch (error) {
      console.error("Error loading data:", error);
      alert("Error loading data from server");
    } finally {
      setLoading(false);
    }
  };

  const handleViewDetail = async (predId) => {
    try {
      const detail = await fetchPredictionDetail(predId);
      setSelectedPrediction(detail);
      setShowModal(true);
    } catch (error) {
      console.error("Error loading prediction detail:", error);
      alert("Error loading prediction detail");
    }
  };

  const filteredPredictions = predictions.filter(pred => {
    if (filter === "all") return true;
    return pred.endpoint === filter;
  });

  if (loading) {
    return (
      <div className="loading-container" >
        <div className="load-icon">
          <FontAwesomeIcon icon={faSpinner} />
        </div>
        <p>Loading data...</p>
      </div>
    );
  }

  return (
    <div>
      <div className="title-content">
        <h2 className="page-title">
          Admin Panel
        </h2>
        <button onClick={loadData} className="btn-refresh">
          <FontAwesomeIcon icon={faArrowRotateRight} />
        Refresh
        </button>
      </div>

      {statistics && <StatisticsPanel stats={statistics} />}

      <div className="filter">
        <h3>Prediction Filter</h3>
        <div className="filter-buttons">
          <FilterButton
            label="All"
            active={filter === "all"}
            onClick={() => setFilter("all")}
            count={predictions.length}
          />
          <FilterButton
            label="Segmentation"
            active={filter === "segment"}
            onClick={() => setFilter("segment")}
            count={predictions.filter(p => p.endpoint === "segment").length}
          />
          <FilterButton
            label="Classification"
            active={filter === "classify"}
            onClick={() => setFilter("classify")}
            count={predictions.filter(p => p.endpoint === "classify").length}
          />
        </div>
      </div>

      <div className="predictions-grid">
        <h3>
          Registered Predictions ({filteredPredictions.length})
        </h3>
        
        {filteredPredictions.length === 0 ? (
          <div className="predictions-empty" >
            <p className="icon-empty"></p>
            <p>No hay predicciones {filter !== "all" ? `de tipo "${filter}"` : ""}</p>
          </div>
        ) : (
          <div className="predictions-container">
            {filteredPredictions.map((pred) => (
              <PredictionCard
                key={pred.id}
                prediction={pred}
                onViewDetail={handleViewDetail}
              />
            ))}
          </div>
        )}
      </div>

      {showModal && selectedPrediction && (
        <PredictionModal
          prediction={selectedPrediction}
          onClose={() => {
            setShowModal(false);
            setSelectedPrediction(null);
          }}
        />
      )}
    </div>
  );
}

function FilterButton({ label, active, onClick, count }) {
  return (
    <button
      onClick={onClick}
      className={`filter-btn ${active ? "active" : ""}`}
    >
      {label}
      <span className="filter-span">{count}</span>
    </button>
  );
}

