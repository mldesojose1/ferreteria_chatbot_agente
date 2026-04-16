-- Script para crear la base de datos de ferreteria_chatbot

-- Conectarse a postgres o a una base de datos base (ej. postgres) antes de ejecutar el CREATE DATABASE.
-- CREATE DATABASE no puede ejecutarse dentro de un bloque de transacción, por lo que suele correrse de manera independiente.

CREATE DATABASE ferreteria_chatbot
    WITH 
    OWNER = postgres -- Opcional, ajusta el owner según tus credenciales
    ENCODING = 'UTF8'
    CONNECTION LIMIT = -1;

COMMENT ON DATABASE ferreteria_chatbot IS 'Base de datos para el chatbot de la ferretería';
