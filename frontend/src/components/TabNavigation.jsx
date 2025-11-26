import React from "react";
import "../styles/TabNavigation.css";

export default function TabNavigation({ activeTab, setActiveTab }) {
  const tabs = [
    { id: "prediction", label: "Prediction"},
    { id: "admin", label: "Administration"}
  ];

  return (
    <nav className="tab-nav">
      <div className="tab-buttons">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            className={activeTab === tab.id ? "active" : ""}
          >
            {tab.label}
          </button>
        ))}
      </div>
    </nav>
  );
}