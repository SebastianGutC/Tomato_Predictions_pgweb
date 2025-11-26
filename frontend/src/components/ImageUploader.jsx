import React from "react";

export default function ImageUploader({ onFileChange }) {
  const handleChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      onFileChange(file);
    }
  };

  return (
    <div style={{
      border: "2px dashed #ffc93fff",
      borderRadius: "10px",
      padding: "30px",
      textAlign: "center",
      backgroundColor: "#fffce7ff",
      marginBottom: "20px"
    }}>
      <p style={{ marginBottom: "15px", color: "#666" }}>
        Select a tomato image
      </p>
      <input
        type="file"
        accept="image/*"
        onChange={handleChange}
        style={{
          padding: "5px 2px",
          fontSize: "16px",
          cursor: "pointer"
        }}
      />
    </div>
  );
}
