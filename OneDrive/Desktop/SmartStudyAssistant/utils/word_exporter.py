"""
Word-Exporter für Lernpläne
Erstellt editierbare DOCX-Dateien
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from io import BytesIO
from datetime import datetime


def create_study_plan_docx(study_plan: dict, exams: list) -> bytes:
    """
    Erstellt ein Word-Dokument mit dem Lernplan
    
    Args:
        study_plan: Generierter Lernplan
        exams: Liste der Prüfungen
        
    Returns:
        bytes: Word-Dokument als BytesIO
    """
    
    # Neues Dokument
    doc = Document()
    
    # Titel
    title = doc.add_heading('📚 Smart Study - Lernplan', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Erstellungsdatum
    date_para = doc.add_paragraph()
    date_para.add_run(f'Erstellt am: {datetime.now().strftime("%d.%m.%Y")}').italic = True
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_paragraph()  # Leerzeile
    
    # Zusammenfassung
    doc.add_heading('📝 Zusammenfassung', 1)
    summary = study_plan.get('summary', 'Kein Zusammenfassung vorhanden.')
    doc.add_paragraph(summary)
    
    doc.add_page_break()
    
    # Prüfungsübersicht
    doc.add_heading('🎯 Deine Prüfungen', 1)
    
    # Tabelle erstellen
    table = doc.add_table(rows=1, cols=5)
    table.style = 'Light Grid Accent 1'
    
    # Header
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = 'Fach'
    hdr_cells[1].text = 'Typ'
    hdr_cells[2].text = 'Datum'
    hdr_cells[3].text = 'Schwierigkeit'
    hdr_cells[4].text = 'Lernstunden'
    
    # Prüfungen hinzufügen
    for exam in exams:
        row_cells = table.add_row().cells
        row_cells[0].text = exam['subject']
        row_cells[1].text = exam.get('type', 'Klausur')
        
        # Datum formatieren
        exam_date = exam['date']
        if hasattr(exam_date, 'strftime'):
            row_cells[2].text = exam_date.strftime('%d.%m.%Y')
        else:
            row_cells[2].text = str(exam_date)
        
        row_cells[3].text = '⭐' * exam['difficulty']
        row_cells[4].text = f"{exam['study_hours_needed']}h"
    
    doc.add_page_break()
    
    # Detaillierter Wochenplan
    doc.add_heading('📅 Detaillierter Lernplan', 1)
    
    if 'daily_schedule' in study_plan and study_plan['daily_schedule']:
        for day in study_plan['daily_schedule']:
            # Tag als Überschrift
            day_heading = doc.add_heading(f"{day['date']} - {day.get('day_of_week', '')}", 2)
            
            # Sessions für diesen Tag
            if 'sessions' in day and day['sessions']:
                for session in day['sessions']:
                    # Session-Block
                    session_para = doc.add_paragraph()
                    session_para.add_run(f"{session['time']} - {session['subject']}").bold = True
                    
                    doc.add_paragraph(f"📚 Thema: {session['topic']}")
                    doc.add_paragraph(f"⏱️ Dauer: {session['duration']}")
                    
                    if 'notes' in session and session['notes']:
                        notes_para = doc.add_paragraph(f"💡 Hinweis: {session['notes']}")
                        notes_para.runs[0].font.color.rgb = RGBColor(128, 128, 128)
                    
                    doc.add_paragraph()  # Leerzeile
            else:
                doc.add_paragraph("Keine Lernsessions geplant.")
            
            doc.add_paragraph("─" * 50)  # Trennlinie
    else:
        doc.add_paragraph("Kein Tagesplan vorhanden.")
    
    # Tipps und Hinweise
    doc.add_page_break()
    doc.add_heading('💡 Tipps für erfolgreiches Lernen', 1)
    
    tips = [
        "Halte dich an deinen Plan, aber bleib flexibel wenn nötig",
        "Mache regelmäßige Pausen (z.B. Pomodoro-Technik: 25 min Lernen, 5 min Pause)",
        "Wiederhole bereits gelernte Themen regelmäßig (Spaced Repetition)",
        "Lerne aktiv: Zusammenfassungen schreiben, Karteikarten erstellen, anderen erklären",
        "Achte auf ausreichend Schlaf und gesunde Ernährung",
        "Nutze verschiedene Lernmethoden je nach Thema",
        "Belohne dich nach erreichten Meilensteinen"
    ]
    
    for tip in tips:
        doc.add_paragraph(tip, style='List Bullet')
    
    # Notizen-Bereich
    doc.add_page_break()
    doc.add_heading('📝 Notizen und Anpassungen', 1)
    doc.add_paragraph("Hier kannst du eigene Notizen, Anpassungen oder Reflexionen eintragen:")
    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph()
    
    # In BytesIO schreiben
    docx_bytes = BytesIO()
    doc.save(docx_bytes)
    docx_bytes.seek(0)
    
    return docx_bytes.getvalue()
