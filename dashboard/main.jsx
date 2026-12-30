import { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';

function App() {
  const [alerts, setAlerts] = useState([]);
  const [error, setError] = useState(false);
  useEffect(() => {
    const load = () => fetch('http://localhost:3000/alerts')
      .then((r) => r.json())
      .then((d) => { setAlerts(d); setError(false); })
      .catch(() => setError(true));
    load();
    const id = setInterval(load, 3000);
    return () => clearInterval(id);
  }, []);
  return (
    <main style={{ fontFamily: 'sans-serif', maxWidth: 640, margin: '2rem auto', padding: 16 }}>
      <h1 style={{ borderBottom: '8px solid #f5b800' }}>Helmet alerts</h1>
      {error && <p>Cannot reach the alert service. Check that it is running.</p>}
      {!error && !alerts.length && <p>No violations yet.</p>}
      <ul>{alerts.map((a) => (
        <li key={a.camera + a.time}>{new Date(a.time * 1000).toLocaleTimeString()}: {a.count} without helmet at {a.camera}</li>
      ))}</ul>
    </main>
  );
}
createRoot(document.getElementById('root')).render(<App />);
