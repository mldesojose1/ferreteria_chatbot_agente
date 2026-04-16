def export_to_pdf(quote_id: str) -> str:
    # Llamaría al backend Java, pero por simplicidad retornamos URL
    return f"/api/v1/quotes/{quote_id}/pdf"
