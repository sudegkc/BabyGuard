
function CameraPanel() {
  return (
    <div className="panel camera-panel">
      <div className="panel-heading">
        <h3>Live Camera</h3>
        <span className="live-label">● LIVE</span>
      </div>

      <div className="camera-placeholder">
        <span>📷</span>
        <h3>Camera Preview</h3>
        <p>Waiting for camera connection</p>
      </div>
    </div>
  )
}

export default CameraPanel
