// App.jsx

import "./App.css";
import React, { useState, useRef } from "react";

// NOTE: Update this URL for your production environment
const API_BASE_URL = "http://localhost:5000";

const App = () => {
  const [file, setFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);
  const [showAdminLogin, setShowAdminLogin] = useState(false);
  const [adminPassword, setAdminPassword] = useState("");
  const [isAdmin, setIsAdmin] = useState(false);
  const [storedResults, setStoredResults] = useState([]);
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile && selectedFile.type.startsWith("video/")) {
      setFile(selectedFile);
      setError(null);
    } else {
      setError("Please select a valid video file.");
      setFile(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError("Please select a video file first.");
      return;
    }
    setUploading(true);
    setError(null);
    setResult(null);

    try {
      const formData = new FormData();
      formData.append("video", file);
      const response = await fetch(`${API_BASE_URL}/api/upload`, {
        method: "POST",
        body: formData,
      });
      if (!response.ok) throw new Error("Upload failed.");
      const data = await response.json();
      if (data.error) {
        setError(data.error);
      } else {
        setResult(data);
      }
    } catch (err) {
      setError("Failed to process the video. Please try again.");
    } finally {
      setUploading(false);
    }
  };
  
  const handleAdminLogin = async (e) => {
    e.preventDefault();
    if (!adminPassword) {
      setError("Please enter the admin password.");
      return;
    }
    try {
      const response = await fetch(`${API_BASE_URL}/api/admin/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password: adminPassword }),
      });
      if (!response.ok) throw new Error("Invalid password.");
      const data = await response.json();
      setStoredResults(data.assessments);
      setIsAdmin(true);
      setShowAdminLogin(false);
      setError(null);
    } catch (err) {
      setError("Invalid admin password.");
    }
  };

  const handleAdminLogout = () => {
    setIsAdmin(false);
    setAdminPassword("");
    setStoredResults([]);
  };

  const handleClearResults = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/admin/clear`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ password: adminPassword }),
      });
      if (!response.ok) throw new Error("Clear failed.");
      setStoredResults([]);
    } catch (err) {
      setError("Failed to clear results.");
    }
  };

  const resetForm = () => {
    setFile(null);
    setResult(null);
    setError(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };
  
  return (
    <div className="app">
      <header className="header">
        <div className="container">
          <div className="logo">
            <div className="logo-icon-wrapper">
              <svg fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z"/>
              </svg>
            </div>
            <h1>Sports Video Assessment</h1>
          </div>
          {!isAdmin && <button onClick={() => setShowAdminLogin(true)} className="btn btn-outline">Admin Login</button>}
        </div>
      </header>

      {showAdminLogin && (
        <div className="modal-overlay">
          <div className="modal">
            <h2 className="modal-title">Admin Login</h2>
            <form onSubmit={handleAdminLogin}>
              <input type="password" placeholder="Enter admin password" value={adminPassword} onChange={(e) => setAdminPassword(e.target.value)} className="input"/>
              {error && <p className="error-text">{error}</p>}
              <div className="modal-actions">
                <button type="submit" className="btn btn-primary">Login</button>
                <button type="button" onClick={() => { setShowAdminLogin(false); setError(null); }} className="btn btn-secondary">Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}

      <main className="container">
        <div className="layout-grid">
          <div className="main-content">
            <div className="card">
              <h2>Upload Video for Assessment</h2>
              <label htmlFor="video-upload" className="upload-box">
                <input ref={fileInputRef} type="file" accept="video/*" onChange={handleFileChange} className="hidden" id="video-upload"/>
                <div className="upload-box-content">
                  <svg className="upload-icon" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12"/>
                  </svg>
                  <p className="upload-text-main">{file ? file.name : "Click to upload or drag and drop"}</p>
                  <p className="upload-text-sub">MP4, MOV, AVI up to 500MB</p>
                </div>
              </label>

              {error && !showAdminLogin && <div className="error-banner">{error}</div>}

              <div className="action-buttons">
                <button onClick={handleUpload} disabled={!file || uploading} className="btn btn-primary">
                  {uploading ? (
                    <>
                      <svg className="spinner" fill="none" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle><path fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path></svg>
                      <span>Processing...</span>
                    </>
                  ) : (
                    <>
                      <svg fill="none" stroke="currentColor" viewBox="0 0 24 24"><path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z"/></svg>
                      <span>Assess Video</span>
                    </>
                  )}
                </button>
                {file && <button onClick={resetForm} className="btn btn-secondary">Clear</button>}
              </div>

              {result && (
                <div className="results-card">
                  <h3>Assessment Results</h3>
                  <div className="result-item">
                    <span>Detected Sport:</span>
                    <span className="result-value-main">{result.predictedAction}</span>
                  </div>
                  <div className="metrics-grid">
                    {Object.entries(result.metrics).map(([key, value]) => (
                      <div key={key} className="metric-item">
                        <span className="metric-key">{key.replace(/_/g, " ")}</span>
                        <span className="metric-value">{typeof value === "number" ? value.toFixed(2) : value}</span>
                      </div>
                    ))}
                  </div>
                  <div className="final-rating">
                    <span>Final Rating:</span>
                    <div className="rating-score">
                      <span>{result.finalRating}</span>/ 10
                    </div>
                  </div>
                </div>
              )}
            </div>
          </div>

          {isAdmin && (
            <div className="sidebar">
              <div className="card admin-panel">
                <div className="admin-header">
                  <h2>Admin Panel</h2>
                  <button onClick={handleAdminLogout} className="btn-logout">Logout</button>
                </div>
                <div className="admin-summary">
                  <span>Total Assessments:</span>
                  <span>{storedResults.length}</span>
                </div>
                {storedResults.length > 0 ? (
                  <div className="admin-list">
                    {storedResults.map((item, index) => (
                      <div key={index} className="admin-item">
                        <span className="admin-item-date">{new Date(item.timestamp).toLocaleString()}</span>
                        <span className="admin-item-file">{item.filename}</span>
                        <span className="admin-item-result">{item.result.predictedAction} - {item.result.finalRating}/10</span>
                      </div>
                    ))}
                  </div>
                ) : (
                  <div className="admin-empty">No assessment results yet.</div>
                )}
                <button onClick={handleClearResults} className="btn btn-danger">Clear All Results</button>
              </div>
            </div>
          )}
        </div>

       <div className="info-section">
          <h2>Popular Sports Insights</h2>
          <div className="info-grid">
            <div className="info-card">
              <img src="https://source.unsplash.com/400x250/?football" alt="Football" className="info-card-img" />
              <div className="info-card-content"> {/* NEW WRAPPER HERE */}
                <h3>Football</h3>
                <p>The world’s most popular sport, played in over 200 countries. Focuses on teamwork, stamina, and strategy.</p>
              </div>
            </div>
            <div className="info-card">
              <img src="https://source.unsplash.com/400x250/?basketball" alt="Basketball" className="info-card-img" />
              <div className="info-card-content"> {/* NEW WRAPPER HERE */}
                <h3>Basketball</h3>
                <p>Fast-paced indoor game emphasizing agility, coordination, and teamwork. Originated in the U.S.</p>
              </div>
            </div>
            <div className="info-card">
              <img src="https://source.unsplash.com/400x250/?cricket" alt="Cricket" className="info-card-img" />
              <div className="info-card-content"> {/* NEW WRAPPER HERE */}
                <h3>Cricket</h3>
                <p>A bat-and-ball game loved across Asia, UK, and Australia. Requires endurance, focus, and precision.</p>
              </div>
            </div>
          </div>
        </div>
      </main>

      <footer className="footer">
        <p>Sports Video Assessment System © {new Date().getFullYear()} - For authorized use only</p>
      </footer>
    </div>
  );
};

export default App;