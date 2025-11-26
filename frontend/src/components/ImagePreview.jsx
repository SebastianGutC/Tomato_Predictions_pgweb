import React from "react";

export default function ImagePreview({ src, title }) {
  return (
    <div style={{ marginTop: 20, textAlign: "center" }}>
      <h3 style={{ color: "#181818ff" }}>{title}</h3>
      <img
        src={src}
        alt={title}
        style={{
          maxWidth: "100%",
          maxHeight: "400px",
          border: "3px solid #e0e0e0",
          borderRadius: "8px",
          boxShadow: "0 4px 6px rgba(0,0,0,0.1)"
        }}
      />
    </div>
  );
}
