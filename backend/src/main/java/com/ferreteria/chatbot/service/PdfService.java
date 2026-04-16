package com.ferreteria.chatbot.service;

import com.fasterxml.jackson.databind.JsonNode;
import com.ferreteria.chatbot.model.Quote;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.util.UUID;

@Service
@RequiredArgsConstructor
public class PdfService {

    public String generatePdfFromQuote(Quote quote) {
        // En una implementacion real aqui se usaria iTextPDF o Apache PDFBox
        // para renderizar el reporte incluyendo los items del Quote
        String path = "/tmp/quote_" + quote.getId() + ".pdf";
        return path;
    }
}
