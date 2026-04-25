import './Landing.css';
import { Menu, Search, Camera, User, ShoppingCart, Sparkles, MapPin, Grid } from 'lucide-react';
import { useNavigate } from 'react-router-dom';

export const Landing = () => {
    const navigate = useNavigate();

    return (
        <div className="landing-page-container">
            {/* Top Header */}
            <header className="landing-header">
                <div className="header-top">
                    <div className="logo-container">
                        <div className="valentino-logo">
                            <span className="logo-red">Ferretería</span>
                            <span className="logo-black">VALENTINO</span>
                        </div>
                    </div>

                    <button className="menu-btn">
                        <Menu size={24} />
                        <span>Menú</span>
                    </button>

                    <div className="search-bar-container">
                        <input type="text" placeholder="Buscar en Ferretería Valentino" className="search-input" />
                        <button className="camera-btn"><Camera size={20} /></button>
                        <button className="search-submit-btn"><Search size={20} /></button>
                    </div>

                    <div className="header-actions">
                        <div className="action-item">
                            <User size={24} />
                            <div className="action-text">
                                <span className="text-small">Hola,</span>
                                <span className="text-bold">Inicia sesión</span>
                            </div>
                        </div>
                        <div className="action-item">
                            <span className="text-bold">Mi<br />cuenta</span>
                        </div>
                        <div className="action-item">
                            <ShoppingCart size={24} />
                        </div>
                    </div>
                </div>

                {/* Sub Header Navigation */}
                <div className="header-bottom">
                    <div className="location-selector">
                        <MapPin size={16} />
                        <span>Ingresa tu ubicación</span>
                    </div>
                    <nav className="sub-nav">
                        <a href="#">Servicios</a>
                        <a href="#">Ofertas</a>
                    </nav>
                    <div className="sub-nav-right">
                        <a href="#">Círculo de Especialistas</a>
                        <a href="#">Contáctanos</a>
                    </div>
                </div>
            </header>

            {/* Main Banner */}
            <section className="hero-banner-section">
                <div className="hero-banner">
                    <div className="hero-content">
                        <div className="hero-badge">
                            <Grid size={32} />
                            <div className="hero-badge-text">
                                <span className="badge-light">Servicios</span>
                                <span className="badge-bold">hogar</span>
                            </div>
                        </div>
                    </div>
                    {/* Abstract background shapes */}
                    <div className="hero-shapes">
                        <div className="shape shape-1"></div>
                        <div className="shape shape-2"></div>
                        <div className="shape shape-3"></div>
                    </div>
                </div>
            </section>

            {/* Services Content */}
            <main className="services-section">
                <h2 className="services-title">Servicios de armado e instalación:</h2>
                <p className="services-description">
                    En Ferretería Valentino te ofrecemos los mejores expertos en instalación y armado para todos los ambientes de tu hogar. Nos encargamos de hacer realidad tus ideas con calidad y profesionalismo. Nuestro equipo de especialistas está listo para brindarte un servicio excepcional, asegurando que cada detalle quede perfecto. Elige el servicio que más necesitas y déjanos transformar tu espacio con la confianza de contar con los mejores. ¡Haz de tu hogar el lugar que siempre soñaste con Ferretería Valentino!
                </p>

                <div className="services-grid">
                    <div className="service-item">
                        <div className="service-img-wrapper">
                            <img src="https://images.unsplash.com/photo-1540569014015-19a7be504e3a?auto=format&fit=crop&w=150&q=80" alt="Diseño y remodelación" />
                        </div>
                        <span className="service-label">Diseño y remodelación</span>
                    </div>
                    <div className="service-item">
                        <div className="service-img-wrapper">
                            <img src="https://images.unsplash.com/photo-1581094794329-c8112a89af12?auto=format&fit=crop&w=150&q=80" alt="Centro de Decoración" />
                        </div>
                        <span className="service-label">Centro de Decoración</span>
                    </div>
                    <div className="service-item">
                        <div className="service-img-wrapper">
                            <img src="https://images.unsplash.com/photo-1581898125016-168a27d21d60?auto=format&fit=crop&w=150&q=80" alt="Centro de Puertas y..." />
                        </div>
                        <span className="service-label">Centro de Puertas y...</span>
                    </div>
                    <div className="service-item">
                        <div className="service-img-wrapper">
                            <img src="https://images.unsplash.com/photo-1621905252507-b35492cc74b4?auto=format&fit=crop&w=150&q=80" alt="Servicios" />
                        </div>
                        <span className="service-label">Servicios</span>
                    </div>
                    <div className="service-item">
                        <div className="service-img-wrapper">
                            <img src="https://images.unsplash.com/photo-1584622650111-993a426fbf0a?auto=format&fit=crop&w=150&q=80" alt="Baños" />
                        </div>
                        <span className="service-label">Baños</span>
                    </div>
                </div>
            </main>

            {/* Floating Action Button */}
            <button
                className="floating-chat-btn"
                onClick={() => navigate('/chat')}
                title="Acceso al agente de Ferreteria_chatbot"
            >
                <Sparkles size={20} className="sparkle-icon" />
                <span>AsesorIA</span>
            </button>
        </div>
    );
};
