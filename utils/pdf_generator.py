"""
PDF Generator - Erstellt druckbare Studienpläne für Studenten
Optimiert für Schweizer Format (DD.MM.YYYY)
"""

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, 
    Spacer, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from datetime import datetime
from typing import Dict, List, Any
import io


class StudyPlanPDFGenerator:
    """Generiert professionelle PDF-Studienpläne"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        
        # Farben-Schema - ZUERST definieren!
        self.color_primary = colors.HexColor('#2C3E50')      # Dunkelblau
        self.color_secondary = colors.HexColor('#3498DB')    # Hellblau
        self.color_accent = colors.HexColor('#E74C3C')       # Rot für wichtig
        self.color_success = colors.HexColor('#27AE60')      # Grün
        self.color_light_bg = colors.HexColor('#ECF0F1')     # Hellgrau
        self.color_text = colors.HexColor('#2C3E50')         # Dunkelgrau
        
        # Custom Styles - DANACH erstellen!
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Definiert Custom Styles für das PDF"""
        
        # Title Style (größer und moderner)
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=28,
            textColor=self.color_primary,
            spaceAfter=20,
            spaceBefore=10,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # Subtitle
        self.styles.add(ParagraphStyle(
            name='CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=self.color_secondary,
            spaceAfter=20,
            spaceBefore=5,
            alignment=TA_CENTER,
            fontName='Helvetica'
        ))
        
        # Section Header
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=self.color_primary,
            spaceAfter=12,
            spaceBefore=20,
            fontName='Helvetica-Bold',
            borderWidth=2,
            borderColor=self.color_secondary,
            borderPadding=5
        ))
        
        # Subsection Header
        self.styles.add(ParagraphStyle(
            name='SubsectionHeader',
            parent=self.styles['Heading3'],
            fontSize=13,
            textColor=self.color_primary,
            spaceAfter=8,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # Body Text
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=15,
            textColor=self.color_text,
            spaceAfter=6,
            alignment=TA_LEFT
        ))
        
        # Justified Text (für längere Abschnitte)
        self.styles.add(ParagraphStyle(
            name='JustifiedText',
            parent=self.styles['Normal'],
            fontSize=10,
            leading=15,
            textColor=self.color_text,
            spaceAfter=8,
            alignment=TA_JUSTIFY
        ))
        
        # Small Text
        self.styles.add(ParagraphStyle(
            name='SmallText',
            parent=self.styles['Normal'],
            fontSize=8,
            leading=11,
            textColor=colors.HexColor('#7f8c8d')
        ))
        
        # Emphasis (für wichtige Hinweise)
        self.styles.add(ParagraphStyle(
            name='Emphasis',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=self.color_accent,
            fontName='Helvetica-Bold',
            spaceAfter=8
        ))
    
    def create_pdf(
        self, 
        study_plan: Dict[str, Any], 
        exams: List[Dict[str, Any]]
    ) -> bytes:
        """
        Erstellt PDF aus Lernplan
        
        Args:
            study_plan: Generierter Lernplan
            exams: Liste der Prüfungen
            
        Returns:
            PDF als Bytes
        """
        
        # BytesIO Buffer für PDF
        buffer = io.BytesIO()
        
        # PDF Dokument erstellen
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2*cm,
            title="Smart Study Assistant - Lernplan"
        )
        
        # Story (Content) zusammenstellen
        story = []
        
        # Header mit Linie
        story.append(Paragraph("🎓 Smart Study Assistant", self.styles['CustomTitle']))
        story.append(Paragraph("Dein personalisierter Studienplan", self.styles['CustomSubtitle']))
        story.append(HRFlowable(width="100%", thickness=2, color=self.color_secondary, spaceAfter=20))
        
        # Zusammenfassung in Box
        summary = study_plan.get('summary', 'Dein Studienplan wurde erstellt')
        summary_text = f"""
        <para align="justify">
        <b>Übersicht:</b> {summary}
        </para>
        """
        story.append(Paragraph(summary_text, self.styles['JustifiedText']))
        story.append(Spacer(1, 0.3*inch))
        
        # Key Stats Table (moderner)
        stats_data = [
            ['📅 Erstellt am:', datetime.now().strftime('%d.%m.%Y um %H:%M Uhr')],
            ['📚 Anzahl Leistungen:', str(len(exams))],
            ['⏱️ Gesamte Arbeitsstunden:', f"{study_plan.get('total_study_hours', 0):.1f}h"],
            ['📆 Planungszeitraum:', self._get_plan_duration(study_plan)],
            ['🎯 ECTS gesamt:', f"{sum(e.get('ects_credits', 0) for e in exams)} Credits"]
        ]
        
        stats_table = Table(stats_data, colWidths=[5*cm, 11*cm])
        stats_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), self.color_light_bg),
            ('TEXTCOLOR', (0, 0), (-1, -1), self.color_text),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, self.color_secondary),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
        ]))
        
        story.append(stats_table)
        story.append(Spacer(1, 0.4*inch))
        
        # Prüfungs-Timeline mit Icons
        story.append(Paragraph("� Deine akademischen Leistungen", self.styles['SectionHeader']))
        story.append(Spacer(1, 0.1*inch))
        
        # Icons für Typen
        type_icons = {
            'Klausur/Prüfung': '📝',
            'Hausarbeit': '📄',
            'Präsentation': '🎤',
            'Projekt': '💼',
            'Seminararbeit': '📚',
            'Mündliche Prüfung': '🗣️'
        }
        
        exam_data = [['Typ', 'Fach/Modul', 'Datum', 'ECTS', 'Schwierigkeit', 'Stunden']]
        
        for exam in sorted(exams, key=lambda x: x['date']):
            exam_type = exam.get('type', 'Klausur/Prüfung')
            icon = type_icons.get(exam_type, '📝')
            difficulty_stars = '★' * exam['difficulty']
            ects = exam.get('ects_credits', 0)
            ects_display = f"{ects} CP" if ects > 0 else '-'
            
            exam_data.append([
                f"{icon} {exam_type}",
                exam['subject'],
                exam['date'].strftime('%d.%m.%Y'),
                ects_display,
                difficulty_stars,
                f"{exam['study_hours_needed']}h"
            ])
        
        exam_table = Table(exam_data, colWidths=[3*cm, 4*cm, 2.5*cm, 2*cm, 2.5*cm, 2*cm])
        exam_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), self.color_secondary),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 1, self.color_secondary),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.color_light_bg]),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
        ]))
        
        story.append(exam_table)
        story.append(Spacer(1, 0.3*inch))
        
        # PageBreak vor Tagesplan
        story.append(PageBreak())
        
        # Detaillierter Wochenplan
        story.append(Paragraph("📆 Detaillierter Studienplan pro Tag", self.styles['SectionHeader']))
        story.append(HRFlowable(width="100%", thickness=1, color=self.color_secondary, spaceAfter=15))
        
        daily_schedule = study_plan.get('daily_schedule', [])
        
        for day in daily_schedule:
            # Tag Header (fett und mit Hintergrund)
            date_str = day.get('date', 'N/A')
            day_of_week = day.get('day_of_week', '')
            
            day_header_text = f"""
            <para align="left" backColor="{self.color_light_bg}" borderColor="{self.color_secondary}" 
                  borderWidth="1" borderPadding="5">
            <b>{date_str}</b> - {day_of_week}
            </para>
            """
            story.append(Paragraph(day_header_text, self.styles['SubsectionHeader']))
            story.append(Spacer(1, 0.05*inch))
            
            # Sessions für den Tag
            sessions = day.get('sessions', [])
            
            if sessions:
                session_data = [['Zeit', 'Fach', 'Thema/Aktivität', 'Dauer', 'Typ']]
                
                for session in sessions:
                    topic = session.get('topic', 'N/A')
                    if len(topic) > 50:
                        topic = topic[:47] + '...'
                    
                    activity_type = session.get('activity', session.get('type', 'Lernen'))
                    
                    session_data.append([
                        session.get('time', 'N/A'),
                        session.get('subject', 'N/A')[:20],
                        topic,
                        session.get('duration', 'N/A'),
                        activity_type
                    ])
                
                session_table = Table(session_data, colWidths=[2.5*cm, 3.5*cm, 6.5*cm, 1.5*cm, 2*cm])
                session_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), self.color_primary),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('ALIGN', (3, 0), (3, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 0.5, self.color_secondary),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.color_light_bg]),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
                ]))
                
                story.append(session_table)
                
                # Notes für Sessions (schöner formatiert)
                for session in sessions:
                    if 'notes' in session and session['notes']:
                        note_text = f"<i>💡 Hinweis: {session['notes']}</i>"
                        story.append(Spacer(1, 0.03*inch))
                        story.append(Paragraph(note_text, self.styles['SmallText']))
            
            else:
                rest_text = "<i>✨ Freier Tag - Nutze die Zeit zur Erholung!</i>"
                story.append(Paragraph(rest_text, self.styles['SmallText']))
            
            story.append(Spacer(1, 0.2*inch))
        
        # PageBreak vor Tipps
        story.append(PageBreak())
        
        # Lerntipps (in Boxen)
        tips = study_plan.get('tips', [])
        if tips:
            story.append(Paragraph("💡 Lerntipps & Empfehlungen für Studenten", self.styles['SectionHeader']))
            story.append(HRFlowable(width="100%", thickness=1, color=self.color_secondary, spaceAfter=15))
            
            for i, tip in enumerate(tips, 1):
                tip_text = f"""
                <para backColor="{self.color_light_bg}" borderColor="{self.color_secondary}" 
                      borderWidth="1" borderPadding="8" spaceAfter="10">
                <b>{i}.</b> {tip}
                </para>
                """
                story.append(Paragraph(tip_text, self.styles['CustomBody']))
                story.append(Spacer(1, 0.05*inch))
        
        # Motivations-Box
        story.append(Spacer(1, 0.3*inch))
        motivation_text = """
        <para align="center" backColor="#d4edda" borderColor="#27ae60" 
              borderWidth="2" borderPadding="15">
        <b>🎓 Du schaffst das! 🎓</b><br/>
        Bleib dran, halte dich an deinen Plan und gönn dir regelmäßig Pausen.<br/>
        Erfolg ist die Summe kleiner Anstrengungen, die Tag für Tag wiederholt werden.
        </para>
        """
        story.append(Paragraph(motivation_text, self.styles['CustomBody']))
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        footer_text = f"<i>Erstellt mit Smart Study Assistant am {datetime.now().strftime('%d.%m.%Y um %H:%M Uhr')}</i>"
        story.append(Paragraph(footer_text, self.styles['SmallText']))
        
        # PDF generieren
        doc.build(story, onFirstPage=self._add_page_number, onLaterPages=self._add_page_number)
        
        # PDF Bytes zurückgeben
        pdf_bytes = buffer.getvalue()
        buffer.close()
        
        return pdf_bytes
    
    def _add_page_number(self, canvas_obj, doc):
        """Fügt Seitenzahlen und Footer hinzu"""
        page_num = canvas_obj.getPageNumber()
        text = f"Seite {page_num}"
        
        canvas_obj.saveState()
        
        # Seitenzahl rechts
        canvas_obj.setFont('Helvetica', 9)
        canvas_obj.setFillColor(colors.HexColor('#7f8c8d'))
        canvas_obj.drawRightString(A4[0] - 2*cm, 1.5*cm, text)
        
        # Logo/Branding links
        canvas_obj.setFont('Helvetica-Oblique', 8)
        canvas_obj.drawString(2*cm, 1.5*cm, "Smart Study Assistant")
        
        canvas_obj.restoreState()
    
    def _get_plan_duration(self, study_plan: Dict[str, Any]) -> str:
        """Berechnet Planungszeitraum"""
        daily_schedule = study_plan.get('daily_schedule', [])
        
        if not daily_schedule:
            return "N/A"
        
        start_date = daily_schedule[0].get('date', 'N/A')
        end_date = daily_schedule[-1].get('date', 'N/A')
        
        return f"{start_date} bis {end_date}"


def create_study_plan_pdf(
    study_plan: Dict[str, Any], 
    exams: List[Dict[str, Any]]
) -> bytes:
    """
    Convenience-Funktion zum Erstellen eines PDFs
    
    Args:
        study_plan: Generierter Lernplan
        exams: Liste der Prüfungen
        
    Returns:
        PDF als Bytes
    """
    generator = StudyPlanPDFGenerator()
    return generator.create_pdf(study_plan, exams)
