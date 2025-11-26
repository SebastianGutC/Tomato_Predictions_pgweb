import React, { useState } from "react";
import TabNavigation from "./components/TabNavigation";
import PredictionPage from "./pages/PredictionPage";
import AdminPanel from "./pages/AdminPanel";
import "./styles/App.css";

export default function App() {
  const [activeTab, setActiveTab] = useState("prediction");

  return (
    <div className="app-container">
      <header className="app-header">
        <h1 className="header-title" >Tomato Predictions</h1>
        <p>
          Tomato Segmentation and Classification System
        </p>
      </header>

      <TabNavigation activeTab={activeTab} setActiveTab={setActiveTab} />

      <main className="page-content">
        {activeTab === "prediction" && <PredictionPage />}
        {activeTab === "admin" && <AdminPanel />}
      </main>
      
    </div>
  );
}
