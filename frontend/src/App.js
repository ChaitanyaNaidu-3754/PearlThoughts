import React, { useState } from 'react'
import axios from 'axios'

function App() {
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const apiUrl = process.env.REACT_APP_API_URL || ''

  const onFileChange = (e) => {
    setFile(e.target.files[0])
  }

  const sendCsv = async () => {
    if (!file) return alert('Select CSV first')
    setLoading(true)
    try {
      const reader = new FileReader()
      reader.onload = async (evt) => {
        const csvText = evt.target.result
        // send raw csv as body
        const resp = await axios.post(apiUrl, csvText, {
          headers: { 'Content-Type': 'text/csv' }
        })
        setResult(resp.data)
        setLoading(false)
      }
      reader.readAsText(file)
    } catch (err) {
      console.error(err)
      setLoading(false)
      alert('Error sending file: ' + err.message)
    }
  }

  return (
    <div style={{ padding: 20, fontFamily: 'Arial' }}>
      <h2>CSV Upload / EDA / Predict Demo</h2>
      <p>API URL: <code>{apiUrl || 'REACT_APP_API_URL not set'}</code></p>
      <input type="file" accept=".csv" onChange={onFileChange} />
      <div style={{ marginTop: 10 }}>
        <button onClick={sendCsv} disabled={loading || !apiUrl}>Upload & Run</button>
      </div>

      {loading && <p>Processing...</p>}

      {result && (
        <div style={{ marginTop: 20 }}>
          <h3>Summary</h3>
          <pre style={{ maxHeight: 200, overflow: 'auto' }}>{JSON.stringify(result.summary, null, 2)}</pre>

          <h3>Images</h3>
          <div style={{ display: 'flex', gap: 10 }}>
            {Object.entries(result.images_base64 || {}).map(([col, b64]) => (
              <div key={col}>
                <strong>{col}</strong>
                <br />
                <img src={`data:image/png;base64,${b64}`} alt={col} style={{ maxWidth: 300 }} />
              </div>
            ))}
          </div>

          {result.model && (
            <div style={{ marginTop: 20 }}>
              <h3>Model</h3>
              <pre>{JSON.stringify(result.model, null, 2)}</pre>
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default App
