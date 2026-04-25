import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ChatProvider } from './context/ChatContext';
import { ChatWindow } from './components/ChatWindow';

import { Landing } from './components/Landing';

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
