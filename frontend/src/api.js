const API = "http://localhost:5000";

// Los Endspoints para las predicciones
export async function postFile(endpoint, file) {
  const fd = new FormData();
  fd.append("file", file);
  const res = await fetch(`${API}${endpoint}`, { method: "POST", body: fd });
  return res.json();
}

// Los endpoints para el panel de administración

/**
 * Obtiene todas las predicciones de la base de datos
 */
export async function fetchPredictions() {
  const res = await fetch(`${API}/api/admin/predictions`);
  if (!res.ok) {
    throw new Error(`HTTP error! status: ${res.status}`);
  }
  return res.json();
}

/**
 * Obtiene el detalle completo de una predicción por ID
 */
export async function fetchPredictionDetail(predictionId) {
  const res = await fetch(`${API}/api/admin/predictions/${predictionId}`);
  if (!res.ok) {
    throw new Error(`HTTP error! status: ${res.status}`);
  }
  return res.json();
}

/**
 * Obtiene estadísticas generales del sistema
 */
export async function fetchStatistics() {
  const res = await fetch(`${API}/api/admin/statistics`);
  if (!res.ok) {
    throw new Error(`HTTP error! status: ${res.status}`);
  }
  return res.json();
}

/**
 * Elimina una predicción por ID
 */
export async function deletePrediction(predictionId) {
  const res = await fetch(`${API}/api/admin/predictions/${predictionId}`, {
    method: "DELETE"
  });
  if (!res.ok) {
    throw new Error(`HTTP error! status: ${res.status}`);
  }
  return res.json();
}

/**
 * Obtiene todos los uploads
 */
export async function fetchUploads() {
  const res = await fetch(`${API}/api/admin/uploads`);
  if (!res.ok) {
    throw new Error(`HTTP error! status: ${res.status}`);
  }
  return res.json();
}