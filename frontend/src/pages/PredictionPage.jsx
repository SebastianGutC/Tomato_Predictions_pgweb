import React, { useState } from "react";
import { postFile } from "../api";
import ImageUploader from "../components/ImageUploader";
import ImagePreview from "../components/ImagePreview";
import PredictionButtons from "../components/PredictionButtons";
import ResultDisplay from "../components/ResultDisplay";
import "../styles/PredictionPage.css";

export default function PredictionPage() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [processed, setProcessed] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [lastResult, setLastResult] = useState(null);

  const handleFileChange = (selectedFile) => {
    setFile(selectedFile);
    setPreview(URL.createObjectURL(selectedFile));
    setProcessed(null);
    setError(null);
    setLastResult(null);
  };

  const handlePredict = async (endpoint, type) => {
    if (!file) {
      alert("Please, select an image first");
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await postFile(endpoint, file);
      
      if (response.error) {
        setError(response.error);
        setProcessed(null);
        setLastResult(null);
      } else if (response.image_b64) {
        setProcessed(`data:image/png;base64,${response.image_b64}`);
        setLastResult({ type, data: response });
      } else {
        setError("Backend did not return image_b64");
        console.log(response);
      }
    } catch (err) {
      setError(`Connection error: ${err.message}`);
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <div className="pred-container">
        <h2 className="prediction-title">
          Upload Tomato image for Analysis
        </h2>
        
        <ImageUploader onFileChange={handleFileChange} />

        {preview && (
          <>
            <ImagePreview src={preview} title="Imagen Original" />
            
            <PredictionButtons 
              onSegment={() => handlePredict("/predict/segment", "segment")}
              onClassify={() => handlePredict("/predict/classify", "classify")}
              loading={loading}
            />
          </>
        )}

        {error && (
          <div className="error-box">
            <strong>⚠️ Error:</strong> {error}
          </div>
        )}

        {processed && (
          <ResultDisplay 
            src={processed} 
            result={lastResult}
          />
        )}
      </div>
    </div>
  );
}
