import { BrowserRouter as Router, Routes, Route, useNavigate } from 'react-router-dom';
import { ChatProvider } from './context/ChatContext';
import { ChatWindow } from './components/ChatWindow';

const Landing = () => {
  const navigate = useNavigate();
  return (
    <div style={{ height: '100vh', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center' }}>
      <h1 style={{ fontSize: '3rem', color: 'var(--color-primary)' }}>FerreBot</h1>
      <p style={{ color: 'var(--color-text-muted)', fontSize: '1.2rem', marginBottom: 'var(--spacing-lg)' }}>Tu asistente virtual de ferretería</p>
      <button className="btn btn-primary" style={{ fontSize: '1.1rem' }} onClick={() => navigate('/chat')}>
        Iniciar Chat
      </button>
    </div>
  );
};

const App = () => {
  return (
    <ChatProvider>
      <Router>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/chat" element={<ChatWindow />} />
          {/* Aca podria ir la ruta /quote/:id compartida */}
        </Routes>
      </Router>
    </ChatProvider>
  );
};

export default App;
