"""
Smart Study Assistant - Hauptanwendung
Eine intelligente Lernplanungs-App mit LLM-Integration
"""

import streamlit as st
from datetime import datetime, timedelta
import json
from typing import List, Dict
import os
from dotenv import load_dotenv

# Lokale Imports
from utils.llm_handler import StudyPlanGenerator
from utils.pdf_generator import create_study_plan_pdf
from utils.exam_manager import ExamManager
from utils.availability_page import show_availability_page

# Umgebungsvariablen laden (mit Error Handling)
try:
    load_dotenv()
except Exception as e:
    # Wenn .env Fehler hat, einfach weitermachen
    # API Key kann auch in Sidebar eingegeben werden
    pass

# Seitenkonfiguration
st.set_page_config(
    page_title="Smart Study Assistant",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .exam-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        color: #2C3E50;
    }
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        padding: 1rem;
        border-radius: 5px;
        margin: 1rem 0;
    }
    </style>
""", unsafe_allow_html=True)

# Session State initialisieren
if 'exams' not in st.session_state:
    st.session_state.exams = []
if 'study_plan' not in st.session_state:
    st.session_state.study_plan = None
if 'exam_manager' not in st.session_state:
    st.session_state.exam_manager = ExamManager()
if 'blocked_periods' not in st.session_state:
    st.session_state.blocked_periods = []
if 'weekly_schedule' not in st.session_state:
    st.session_state.weekly_schedule = {}


def main():
    """Hauptfunktion der Anwendung"""
    
    # Header
    st.markdown('<h1 class="main-header">📚 Smart Study Assistant</h1>', unsafe_allow_html=True)
    st.markdown("### Dein intelligenter Begleiter für effektives Lernen")
    
    # Sidebar für Navigation
    with st.sidebar:
        st.markdown("# 📚 Smart Study")
        st.markdown("*Dein KI Lernplaner*")
        st.markdown("---")
        
        st.markdown("### 📍 Navigation")
        page = st.radio(
            "",
            ["🏠 Home", "➕ Prüfung hinzufügen", "� Wochenplan", "�🚫 Blockierte Zeiten", "📝 Lernplan erstellen", "✏️ Plan bearbeiten", "📊 Übersicht"],
            label_visibility="collapsed"
        )
        
        st.markdown("---")
        st.markdown("### ⚙️ Einstellungen")
        
        # API-Key Eingabe
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            value=os.getenv("OPENAI_API_KEY", ""),
            help="Dein OpenAI API-Schlüssel für die LLM-Integration"
        )
        if api_key:
            os.environ["OPENAI_API_KEY"] = api_key
        
        # LLM Model Auswahl
        model = st.selectbox(
            "LLM Modell",
            ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
            help="Wähle das LLM-Modell für die Planung"
        )
        st.session_state.selected_model = model
        
        # Footer
        st.markdown("---")
        st.caption("💡 Token-optimiert")
        st.caption("🎓 Für Studenten")
    
    # Haupt-Content basierend auf Navigation
    if page == "🏠 Home":
        show_home_page()
    elif page == "➕ Prüfung hinzufügen":
        show_add_exam_page()
    elif page == "� Wochenplan":
        show_weekly_schedule_page()
    elif page == "�🚫 Blockierte Zeiten":
        show_blocked_periods_page()
    elif page == "📝 Lernplan erstellen":
        show_generate_plan_page()
    elif page == "✏️ Plan bearbeiten":
        show_edit_plan_page()
    elif page == "📊 Übersicht":
        show_overview_page()


def show_home_page():
    """Home-Seite mit Einführung"""
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("#### 🎯 Was kann der Smart Study Assistant?")
        st.markdown("""
        - ✅ **Leistungen verwalten** – Prüfungen, Hausarbeiten, Präsentationen
        - 🧠 **Intelligente Planung** – KI erstellt deinen optimalen Studienplan
        - � **Blockierte Zeiten** – Ferien, Praktika, Events berücksichtigen
        - �📊 **Adaptive Zeitpläne** – Berücksichtigt ECTS, Schwierigkeit & Typ
        - 📄 **PDF-Export** – Deinen Plan zum Ausdrucken
        - 🔄 **Flexibel** – Plane neu während des Semesters
        - 🎓 **Speziell für Studenten** – Berücksichtigt akademische Anforderungen
        """)
    
    with col2:
        st.markdown("#### 🚀 So funktioniert's")
        st.markdown("""
        1. **Leistungen hinzufügen** – Prüfungen, Hausarbeiten, Projekte
        2. **Blockierte Zeiten** – Ferien, Praktika, Events eintragen
        3. **Details angeben** – Typ, ECTS, Schwierigkeit, Deadline
        4. **Arbeitszeit definieren** – Wieviel Zeit hast du pro Tag/Woche?
        5. **Plan generieren** – KI erstellt deinen personalisierten Studienplan
        6. **Als PDF speichern** – Drucke ihn aus oder speichere digital
        """)
    
    st.markdown("---")
    
    # Quick Stats
    if st.session_state.exams:
        st.markdown("### 📊 Deine aktuellen Prüfungen")
        
        cols = st.columns(3)
        with cols[0]:
            st.metric("Anzahl Prüfungen", len(st.session_state.exams))
        with cols[1]:
            next_exam = min(st.session_state.exams, key=lambda x: x['date'])
            days_until = (next_exam['date'] - datetime.now().date()).days
            st.metric("Nächste Prüfung in", f"{days_until} Tagen")
        with cols[2]:
            avg_difficulty = sum(e['difficulty'] for e in st.session_state.exams) / len(st.session_state.exams)
            st.metric("Durchschn. Schwierigkeit", f"{avg_difficulty:.1f}/5")
    else:
        st.info("👋 Noch keine Prüfungen erfasst. Füge deine erste Prüfung hinzu!")


def show_add_exam_page():
    """Seite zum Hinzufügen von Prüfungen"""
    
    st.markdown("### ➕ Neue Prüfung/Leistung hinzufügen")
    
    with st.form("add_exam_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            exam_type = st.selectbox(
                "Typ der Leistung *",
                ["Klausur/Prüfung", "Hausarbeit", "Präsentation", "Projekt", "Seminararbeit", "Mündliche Prüfung"],
                help="Welche Art von Leistung musst du erbringen?"
            )
            
            exam_subject = st.text_input(
                "Fach/Modul *",
                placeholder="z.B. Mikroökonomie, Software Engineering, Statistik..."
            )
            
            exam_date = st.date_input(
                "Abgabe-/Prüfungsdatum *",
                min_value=datetime.now().date(),
                value=datetime.now().date() + timedelta(days=14),
                format="DD.MM.YYYY"
            )
            
            difficulty = st.slider(
                "Schwierigkeit (1=leicht, 5=sehr schwer) *",
                min_value=1,
                max_value=5,
                value=3,
                help="Wie anspruchsvoll schätzt du diese Leistung ein?"
            )
        
        with col2:
            topics = st.text_area(
                "Themen/Kapitel (optional)",
                placeholder="z.B.\n- Kapitel 1: Einführung\n- Kapitel 2: Methoden\n- Literaturrecherche",
                height=100
            )
            
            # VEREINFACHT: Einfache Skala 1-10 für Aufwand
            estimated_hours = st.slider(
                "Geschätzter Lernaufwand (1=minimal, 10=extrem) *",
                min_value=1,
                max_value=10,
                value=5,
                help="Wie viel Arbeit wird das? 1=sehr wenig, 10=sehr viel"
            )
            
            # Optional: ECTS nur zur Info
            ects_credits = st.number_input(
                "ECTS-Credits (optional, nur zur Info)",
                min_value=0,
                max_value=30,
                value=0,
                help="ECTS-Punkte - nur zur Übersicht, nicht für Berechnung"
            )
            
            notes = st.text_area(
                "Notizen (optional)",
                placeholder="Zusätzliche Informationen, Anforderungen, Tipps vom Dozenten...",
                height=100
            )
        
        submit_button = st.form_submit_button("✅ Leistung hinzufügen", use_container_width=True)
        
        if submit_button:
            if not exam_subject:
                st.error("Bitte gib ein Fach/Modul ein!")
            else:
                # VEREINFACHT: Direkte Umrechnung Aufwand → Stunden
                # 1-10 Skala wird zu realistischen Stunden
                study_hours_needed = estimated_hours * 5  # 1 = 5h, 10 = 50h
                
                exam_data = {
                    'id': len(st.session_state.exams) + 1,
                    'type': exam_type,
                    'subject': exam_subject,
                    'date': exam_date,
                    'difficulty': difficulty,
                    'topics': topics.split('\n') if topics else [],
                    'estimated_effort': estimated_hours,  # Speichere 1-10 Skala
                    'study_hours_needed': study_hours_needed,
                    'ects_credits': ects_credits,
                    'notes': notes
                }
                
                st.session_state.exams.append(exam_data)
                st.success(f"✅ {exam_type} '{exam_subject}' erfolgreich hinzugefügt!")
                st.info(f"💡 Geschätzter Lernaufwand: **{study_hours_needed} Stunden** (Aufwand {estimated_hours}/10)")
                st.balloons()
    
    # Liste der vorhandenen Prüfungen
    if st.session_state.exams:
        st.markdown("---")
        st.markdown("### 📋 Deine Prüfungen & Leistungen")
        
        for idx, exam in enumerate(st.session_state.exams):
            exam_type_icon = {
                'Klausur/Prüfung': '📝',
                'Hausarbeit': '📄',
                'Präsentation': '🎤',
                'Projekt': '💼',
                'Seminararbeit': '📚',
                'Mündliche Prüfung': '🗣️'
            }.get(exam.get('type', 'Klausur/Prüfung'), '📝')
            
            with st.expander(f"{exam_type_icon} {exam.get('type', 'Prüfung')} - {exam['subject']} - {exam['date'].strftime('%d.%m.%Y')}"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.write(f"**Typ:** {exam.get('type', 'Klausur/Prüfung')}")
                    st.write(f"**Datum:** {exam['date'].strftime('%d.%m.%Y')}")
                    days_until = (exam['date'] - datetime.now().date()).days
                    st.write(f"**Verbleibende Tage:** {days_until}")
                
                with col2:
                    st.write(f"**Schwierigkeit:** {'⭐' * exam['difficulty']}")
                    st.write(f"**Arbeitsstunden:** {exam['study_hours_needed']}h")
                    if exam.get('ects_credits', 0) > 0:
                        st.write(f"**ECTS:** {exam['ects_credits']} Credits")
                
                with col3:
                    if st.button("🗑️ Löschen", key=f"delete_{idx}"):
                        st.session_state.exams.pop(idx)
                        st.rerun()
                
                if exam['topics']:
                    st.write("**Themen:**")
                    for topic in exam['topics']:
                        if topic.strip():
                            st.write(f"  • {topic}")
                
                if exam['notes']:
                    st.write(f"**Notizen:** {exam['notes']}")


def show_weekly_schedule_page():
    """Seite für individuellen Wochenplan"""
    
    st.markdown("### 📅 Dein individueller Wochenplan")
    st.markdown("*Trage hier ein, wie dein typischer Wochenablauf aussieht. Die KI berücksichtigt dies beim Lernplan.*")
    
    # Info-Box mit Beispiel
    with st.expander("💡 Beispiel: Markus' Woche"):
        st.markdown("""
        **Montag:** Vorlesung 8-16 Uhr, Fussballtraining 18-20 Uhr  
        **Dienstag:** Vorlesung 8-16 Uhr, Gym 17-18:30 Uhr → **kann danach lernen!**  
        **Mittwoch:** Job 8-17 Uhr  
        **Donnerstag:** Vorlesung 8-16 Uhr, Gym 17-18:30 Uhr → **kann danach lernen!**  
        **Freitag:** Job 8-17 Uhr  
        **Samstag:** Flexibel, meistens 4-6h Lernzeit  
        **Sonntag:** Flexibel, meistens 3-5h Lernzeit  
        """)
    
    st.markdown("---")
    
    # Wochenplan für jeden Tag
    days = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
    
    for day in days:
        with st.expander(f"📆 {day}", expanded=False):
            # Initialisiere Session State für diesen Tag
            if day not in st.session_state.weekly_schedule:
                st.session_state.weekly_schedule[day] = []
            
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.markdown(f"**Aktivitäten für {day}:**")
            
            # Zeige bestehende Aktivitäten
            for idx, activity in enumerate(st.session_state.weekly_schedule[day]):
                col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                
                with col1:
                    st.write(f"**{activity['type']}**")
                with col2:
                    st.write(f"{activity['start_time']} - {activity['end_time']}")
                with col3:
                    if activity.get('notes'):
                        st.write(f"*{activity['notes']}*")
                with col4:
                    if st.button("🗑️", key=f"delete_{day}_{idx}"):
                        st.session_state.weekly_schedule[day].pop(idx)
                        st.rerun()
            
            # Formular zum Hinzufügen
            with st.form(f"add_activity_{day}"):
                st.markdown("##### ➕ Aktivität hinzufügen")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    activity_type = st.selectbox(
                        "Typ",
                        ["🎓 Vorlesung", "💼 Job/Arbeit", "⚽ Sport/Training", "🏋️ Gym", 
                         "👥 Verein", "👨‍👩‍👧 Familie", "🎯 Sonstiges"],
                        key=f"type_{day}"
                    )
                
                with col2:
                    start_time = st.time_input(
                        "Von",
                        value=datetime.strptime("08:00", "%H:%M").time(),
                        key=f"start_{day}"
                    )
                
                with col3:
                    end_time = st.time_input(
                        "Bis",
                        value=datetime.strptime("17:00", "%H:%M").time(),
                        key=f"end_{day}"
                    )
                
                notes = st.text_input(
                    "Notizen (optional)",
                    placeholder="z.B. 'kann danach noch lernen', 'komplett erschöpft', etc.",
                    key=f"notes_{day}"
                )
                
                submitted = st.form_submit_button("Aktivität hinzufügen")
                
                if submitted:
                    if start_time >= end_time:
                        st.error("❌ Endzeit muss nach Startzeit liegen!")
                    else:
                        st.session_state.weekly_schedule[day].append({
                            'type': activity_type,
                            'start_time': start_time.strftime("%H:%M"),
                            'end_time': end_time.strftime("%H:%M"),
                            'notes': notes
                        })
                        st.success(f"✅ Aktivität zu {day} hinzugefügt!")
                        st.rerun()
    
    # Zusammenfassung
    st.markdown("---")
    st.markdown("### 📊 Wöchentliche Übersicht")
    
    total_busy_hours = 0
    for day in days:
        if day in st.session_state.weekly_schedule:
            day_hours = 0
            for activity in st.session_state.weekly_schedule[day]:
                start = datetime.strptime(activity['start_time'], "%H:%M")
                end = datetime.strptime(activity['end_time'], "%H:%M")
                hours = (end - start).seconds / 3600
                day_hours += hours
            
            if day_hours > 0:
                st.write(f"**{day}:** {day_hours:.1f}h blockiert → ca. **{max(0, 12 - day_hours):.1f}h** verfügbar zum Lernen")
                total_busy_hours += day_hours
    
    avg_learning_time = max(0, (7 * 12 - total_busy_hours) / 7)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total blockiert/Woche", f"{total_busy_hours:.1f}h")
    with col2:
        st.metric("Ø Lernzeit/Tag", f"{avg_learning_time:.1f}h")
    with col3:
        available_percent = (avg_learning_time / 12) * 100
        st.metric("Verfügbarkeit", f"{available_percent:.0f}%")


def show_blocked_periods_page():
    """Seite für blockierte Zeiträume (Ferien, Events, etc.)"""
    
    st.markdown("### 🚫 Blockierte Zeiträume verwalten")
    st.markdown("*Trage hier Zeiträume ein, in denen du NICHT lernen kannst (Ferien, Praktika, Events, etc.)*")
    
    # Formular zum Hinzufügen
    with st.form("add_blocked_period_form"):
        st.markdown("#### ➕ Neuen Zeitraum hinzufügen")
        
        col1, col2 = st.columns(2)
        
        with col1:
            block_type = st.selectbox(
                "Typ *",
                ["🏖️ Ferien/Urlaub", "💼 Praktikum", "🎉 Event/Fest", "🏥 Krankheit/Arzt", 
                 "✈️ Reise", "👨‍👩‍👧 Familie", "💻 Job/Arbeit", "📚 Blockkurs", "🎯 Sonstiges"],
                help="Was ist der Grund für die blockierte Zeit?"
            )
            
            block_name = st.text_input(
                "Bezeichnung *",
                placeholder="z.B. Weihnachtsferien, Spanien-Urlaub, Prüfungswoche..."
            )
            
        with col2:
            start_date = st.date_input(
                "Von *",
                min_value=datetime.now().date(),
                value=datetime.now().date(),
                format="DD.MM.YYYY"
            )
            
            end_date = st.date_input(
                "Bis *",
                min_value=datetime.now().date(),
                value=datetime.now().date() + timedelta(days=7),
                format="DD.MM.YYYY"
            )
        
        # GEÄNDERT: Konkrete Lernzeit pro Tag statt "Intensität"
        col1, col2 = st.columns(2)
        
        with col1:
            available_hours = st.number_input(
                "Verfügbare Lernzeit pro Tag",
                min_value=0,
                max_value=12,
                value=0,
                step=1,
                help="Wie viele Stunden kannst du pro Tag in diesem Zeitraum lernen? (0 = komplett blockiert)"
            )
        
        with col2:
            # Zeige total verfügbare Stunden
            days_count = (end_date - start_date).days + 1
            total_hours = available_hours * days_count
            st.metric("Total verfügbare Stunden", f"{total_hours}h", 
                     delta=f"{days_count} Tage" if days_count > 0 else None)
        
        notes = st.text_area(
            "Notizen (optional)",
            placeholder="Zusätzliche Informationen..."
        )
        
        submit = st.form_submit_button("✅ Zeitraum hinzufügen", use_container_width=True)
        
        if submit:
            if not block_name:
                st.error("Bitte gib eine Bezeichnung ein!")
            elif start_date > end_date:
                st.error("Start-Datum muss vor End-Datum liegen!")
            else:
                days_count = (end_date - start_date).days + 1
                total_available_hours = available_hours * days_count
                
                blocked_period = {
                    'id': len(st.session_state.blocked_periods) + 1,
                    'type': block_type,
                    'name': block_name,
                    'start_date': start_date,
                    'end_date': end_date,
                    'available_hours_per_day': available_hours,  # NEU: Stunden/Tag
                    'total_available_hours': total_available_hours,  # NEU: Total
                    'notes': notes,
                    'days_count': days_count
                }
                
                st.session_state.blocked_periods.append(blocked_period)
                
                if available_hours == 0:
                    st.success(f"✅ Zeitraum '{block_name}' ({days_count} Tage) - komplett blockiert")
                else:
                    st.success(f"✅ Zeitraum '{block_name}' ({days_count} Tage) - {available_hours}h/Tag verfügbar")
                    st.info(f"💡 Total {total_available_hours} Stunden in diesem Zeitraum nutzbar")
    
    # Übersicht der blockierten Zeiträume
    if st.session_state.blocked_periods:
        st.markdown("---")
        st.markdown("### 📅 Deine blockierten Zeiträume")
        
        # Sortiert nach Datum
        sorted_periods = sorted(st.session_state.blocked_periods, key=lambda x: x['start_date'])
        
        # Statistiken
        total_blocked_days = sum(p['days_count'] for p in sorted_periods)
        total_available_hours = sum(p.get('total_available_hours', 0) for p in sorted_periods)
        completely_blocked = [p for p in sorted_periods if p.get('available_hours_per_day', 0) == 0]
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Zeiträume gesamt", len(sorted_periods))
        with col2:
            st.metric("Betroffene Tage", total_blocked_days)
        with col3:
            st.metric("Verfügbare Stunden", f"{total_available_hours}h")
        
        st.markdown("---")
        
        # Timeline-View
        for idx, period in enumerate(sorted_periods):
            days_until = (period['start_date'] - datetime.now().date()).days
            
            # Status-Farbe
            if days_until < 0:
                status = "🟢 Vorbei"
                status_color = "#d4edda"
            elif days_until <= 7:
                status = "🔴 Steht bevor"
                status_color = "#f8d7da"
            elif days_until <= 30:
                status = "🟡 Bald"
                status_color = "#fff3cd"
            else:
                status = "🔵 In Zukunft"
                status_color = "#d1ecf1"
            
            # Verfügbarkeit Icon & Text
            hours_per_day = period.get('available_hours_per_day', 0)
            if hours_per_day == 0:
                availability_icon = '🚫'
                availability_text = 'Komplett blockiert'
            elif hours_per_day <= 2:
                availability_icon = '⚠️'
                availability_text = f'{hours_per_day}h/Tag verfügbar'
            else:
                availability_icon = '✅'
                availability_text = f'{hours_per_day}h/Tag verfügbar'
            
            with st.expander(
                f"{period['type']} - {period['name']} "
                f"({period['start_date'].strftime('%d.%m.%Y')} - {period['end_date'].strftime('%d.%m.%Y')})"
            ):
                col1, col2 = st.columns([2, 1])
                
                with col1:
                    st.markdown(f"""
                    <div style="background-color: {status_color}; padding: 15px; border-radius: 5px; margin-bottom: 10px;">
                        <b>Status:</b> {status}<br>
                        <b>Dauer:</b> {period['days_count']} Tage<br>
                        <b>Zeitraum:</b> {period['start_date'].strftime('%d.%m.%Y')} - {period['end_date'].strftime('%d.%m.%Y')}<br>
                        <b>Verfügbarkeit:</b> {availability_icon} {availability_text}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    if hours_per_day > 0:
                        st.info(f"💡 Total {period.get('total_available_hours', 0)} Stunden in diesem Zeitraum verfügbar")
                    
                    if period['notes']:
                        st.write(f"**Notizen:** {period['notes']}")
                
                with col2:
                    if st.button("🗑️ Löschen", key=f"delete_period_{idx}", use_container_width=True):
                        st.session_state.blocked_periods.pop(idx)
                        st.rerun()
        
        # Kalender-Übersicht (einfach)
        st.markdown("---")
        st.markdown("#### 📊 Blockierte Tage im Überblick")
        
        # Gruppierung nach Monat
        from collections import defaultdict
        months = defaultdict(int)
        
        for period in sorted_periods:
            current_date = period['start_date']
            while current_date <= period['end_date']:
                month_key = current_date.strftime('%B %Y')
                months[month_key] += 1
                current_date += timedelta(days=1)
        
        if months:
            for month, days in sorted(months.items()):
                st.write(f"**{month}:** {days} Tage blockiert")
    
    else:
        st.info("👋 Noch keine blockierten Zeiträume erfasst. Füge Ferien, Events oder andere Termine hinzu!")


def show_generate_plan_page():
    """Seite zur Lernplan-Generierung"""
    
    st.markdown("### 📅 Lernplan generieren")
    
    if not st.session_state.exams:
        st.warning("⚠️ Du hast noch keine Prüfungen hinzugefügt. Bitte füge zuerst Prüfungen hinzu.")
        return
    
    if not os.getenv("OPENAI_API_KEY"):
        st.error("🔑 Bitte gib deinen OpenAI API-Key in der Sidebar ein!")
        return
    
    # Lernpräferenzen
    st.markdown("#### ⚙️ Lernpräferenzen")
    
    # Info über Wochenplan
    if st.session_state.weekly_schedule:
        total_activities = sum(len(activities) for activities in st.session_state.weekly_schedule.values())
        if total_activities > 0:
            st.success(f"✅ Dein Wochenplan mit {total_activities} Aktivitäten wird berücksichtigt!")
        else:
            st.info("ℹ️ Gehe zu '📅 Wochenplan' um deinen individuellen Alltag (Vorlesungen, Job, Sport, etc.) einzutragen.")
    else:
        st.info("ℹ️ Gehe zu '📅 Wochenplan' um deinen individuellen Alltag (Vorlesungen, Job, Sport, etc.) einzutragen.")
    
    # Info über blockierte Zeiträume
    if st.session_state.blocked_periods:
        blocked_days = sum(p['days_count'] for p in st.session_state.blocked_periods)
        st.info(f"ℹ️ Du hast {len(st.session_state.blocked_periods)} blockierte Zeiträume ({blocked_days} Tage) erfasst. Diese werden bei der Planung berücksichtigt!")
    else:
        st.warning("⚠️ Keine blockierten Zeiträume erfasst. Gehe zu '🚫 Blockierte Zeiten' um Ferien/Events hinzuzufügen.")
    
    col1, col2 = st.columns(2)
    
    with col1:
        hours_per_day = st.slider(
            "Lernstunden pro Tag",
            min_value=1,
            max_value=12,
            value=3,
            help="Wieviele Stunden kannst du durchschnittlich pro Tag lernen?"
        )
        
        preferred_times = st.multiselect(
            "Bevorzugte Lernzeiten",
            ["Morgens (6-12)", "Mittags (12-18)", "Abends (18-24)"],
            default=["Abends (18-24)"]
        )
    
    with col2:
        include_weekends = st.checkbox("Wochenenden einbeziehen", value=True)
        
        break_days = st.multiselect(
            "Freie Tage (keine Lernzeit)",
            ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
            default=[]
        )
    
    # Zusätzliche Optionen
    with st.expander("🔧 Erweiterte Optionen"):
        use_spaced_repetition = st.checkbox("Spaced Repetition nutzen", value=True)
        prioritize_difficult = st.checkbox("Schwierige Fächer früher planen", value=True)
        include_breaks = st.checkbox("Regelmäßige Pausen einplanen", value=True)
    
    # Plan generieren
    if st.button("🚀 Lernplan jetzt generieren", use_container_width=True):
        with st.spinner("🤖 KI erstellt deinen optimalen Lernplan..."):
            try:
                # LLM Generator initialisieren
                generator = StudyPlanGenerator(
                    model=st.session_state.get('selected_model', 'gpt-4o-mini')
                )
                
                # Präferenzen zusammenstellen
                preferences = {
                    'hours_per_day': hours_per_day,
                    'preferred_times': preferred_times,
                    'include_weekends': include_weekends,
                    'break_days': break_days,
                    'use_spaced_repetition': use_spaced_repetition,
                    'prioritize_difficult': prioritize_difficult,
                    'include_breaks': include_breaks,
                    'blocked_periods': st.session_state.blocked_periods,
                    'weekly_schedule': st.session_state.weekly_schedule  # NEU!
                }
                
                # Plan generieren
                study_plan = generator.generate_study_plan(
                    st.session_state.exams,
                    preferences
                )
                
                st.session_state.study_plan = study_plan
                st.success("✅ Lernplan erfolgreich erstellt!")
                
            except Exception as e:
                st.error(f"❌ Fehler bei der Planerstellung: {str(e)}")
                return
    
    # Plan anzeigen
    if st.session_state.study_plan:
        st.markdown("---")
        st.markdown("### 📊 Dein Lernplan")
        
        plan_data = st.session_state.study_plan
        
        # Zusammenfassung
        st.markdown(f"**📝 {plan_data.get('summary', '')}**")
        
        # Tagesplan
        st.markdown("#### 📅 Detaillierter Wochenplan")
        
        for day in plan_data.get('daily_schedule', []):
            with st.expander(f"**{day['date']}** - {day.get('day_of_week', '')}"):
                for session in day.get('sessions', []):
                    st.markdown(f"""
                    **{session['time']}** - {session['subject']}  
                    📚 Thema: {session['topic']}  
                    ⏱️ Dauer: {session['duration']}  
                    """)
                    if 'notes' in session:
                        st.caption(f"💡 {session['notes']}")
        
        # PDF Export
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📄 Als PDF exportieren", use_container_width=True):
                with st.spinner("PDF wird erstellt..."):
                    try:
                        pdf_bytes = create_study_plan_pdf(
                            st.session_state.study_plan,
                            st.session_state.exams
                        )
                        
                        st.download_button(
                            label="⬇️ PDF herunterladen",
                            data=pdf_bytes,
                            file_name=f"lernplan_{datetime.now().strftime('%Y%m%d')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                    except Exception as e:
                        st.error(f"Fehler beim PDF-Export: {str(e)}")
        
        with col2:
            if st.button("🔄 Neuen Plan generieren", use_container_width=True):
                st.session_state.study_plan = None
                st.rerun()


def show_edit_plan_page():
    """Seite zum manuellen Bearbeiten des Lernplans"""
    
    st.markdown("### ✏️ Lernplan bearbeiten")
    
    if not st.session_state.study_plan:
        st.warning("⚠️ Du hast noch keinen Lernplan erstellt. Gehe zu '📝 Lernplan erstellen'.")
        return
    
    st.markdown("*Hier kannst du deinen generierten Lernplan manuell anpassen, Einträge verschieben oder löschen.*")
    
    plan_data = st.session_state.study_plan
    
    # Zusammenfassung bearbeiten
    with st.expander("📝 Plan-Zusammenfassung bearbeiten"):
        new_summary = st.text_area(
            "Zusammenfassung",
            value=plan_data.get('summary', ''),
            height=100
        )
        if st.button("Zusammenfassung speichern"):
            st.session_state.study_plan['summary'] = new_summary
            st.success("✅ Zusammenfassung aktualisiert!")
    
    st.markdown("---")
    st.markdown("#### 📅 Tagesplan bearbeiten")
    
    # Tagesplan bearbeiten
    if 'daily_schedule' not in plan_data or not plan_data['daily_schedule']:
        st.info("ℹ️ Kein Tagesplan vorhanden.")
        return
    
    for day_idx, day in enumerate(plan_data['daily_schedule']):
        with st.expander(f"**{day['date']}** - {day.get('day_of_week', '')}"):
            
            # Lernsessions für diesen Tag
            if 'sessions' not in day:
                day['sessions'] = []
            
            for session_idx, session in enumerate(day['sessions']):
                col1, col2, col3, col4 = st.columns([2, 3, 2, 1])
                
                with col1:
                    new_time = st.text_input(
                        "Zeit",
                        value=session.get('time', ''),
                        key=f"time_{day_idx}_{session_idx}"
                    )
                
                with col2:
                    new_subject = st.text_input(
                        "Fach",
                        value=session.get('subject', ''),
                        key=f"subject_{day_idx}_{session_idx}"
                    )
                
                with col3:
                    new_duration = st.text_input(
                        "Dauer",
                        value=session.get('duration', ''),
                        key=f"duration_{day_idx}_{session_idx}"
                    )
                
                with col4:
                    if st.button("🗑️", key=f"delete_session_{day_idx}_{session_idx}"):
                        day['sessions'].pop(session_idx)
                        st.rerun()
                
                new_topic = st.text_input(
                    "Thema",
                    value=session.get('topic', ''),
                    key=f"topic_{day_idx}_{session_idx}"
                )
                
                new_notes = st.text_area(
                    "Notizen",
                    value=session.get('notes', ''),
                    height=60,
                    key=f"notes_{day_idx}_{session_idx}"
                )
                
                # Änderungen speichern
                if st.button(f"💾 Session speichern", key=f"save_{day_idx}_{session_idx}"):
                    st.session_state.study_plan['daily_schedule'][day_idx]['sessions'][session_idx] = {
                        'time': new_time,
                        'subject': new_subject,
                        'topic': new_topic,
                        'duration': new_duration,
                        'notes': new_notes
                    }
                    st.success("✅ Session gespeichert!")
                
                st.markdown("---")
            
            # Neue Session hinzufügen
            with st.form(f"add_session_{day_idx}"):
                st.markdown("##### ➕ Neue Lernsession hinzufügen")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    add_time = st.text_input("Zeit", placeholder="z.B. 14:00-16:00")
                    add_subject = st.text_input("Fach", placeholder="z.B. Mathematik")
                
                with col2:
                    add_topic = st.text_input("Thema", placeholder="z.B. Integralrechnung")
                    add_duration = st.text_input("Dauer", placeholder="z.B. 2 Stunden")
                
                with col3:
                    add_notes = st.text_area("Notizen", placeholder="Optional...", height=100)
                
                submitted = st.form_submit_button("Session hinzufügen")
                
                if submitted:
                    if add_time and add_subject and add_topic:
                        st.session_state.study_plan['daily_schedule'][day_idx]['sessions'].append({
                            'time': add_time,
                            'subject': add_subject,
                            'topic': add_topic,
                            'duration': add_duration,
                            'notes': add_notes
                        })
                        st.success("✅ Session hinzugefügt!")
                        st.rerun()
                    else:
                        st.error("❌ Bitte fülle mindestens Zeit, Fach und Thema aus!")
    
    # Export-Optionen
    st.markdown("---")
    st.markdown("### 📥 Plan exportieren")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Als PDF exportieren", use_container_width=True):
            with st.spinner("PDF wird erstellt..."):
                try:
                    pdf_bytes = create_study_plan_pdf(
                        st.session_state.study_plan,
                        st.session_state.exams
                    )
                    
                    st.download_button(
                        label="⬇️ PDF herunterladen",
                        data=pdf_bytes,
                        file_name=f"lernplan_{datetime.now().strftime('%Y%m%d')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"Fehler beim PDF-Export: {str(e)}")
    
    with col2:
        if st.button("📝 Als Word exportieren", use_container_width=True):
            with st.spinner("Word-Dokument wird erstellt..."):
                try:
                    from utils.word_exporter import create_study_plan_docx
                    docx_bytes = create_study_plan_docx(
                        st.session_state.study_plan,
                        st.session_state.exams
                    )
                    
                    st.download_button(
                        label="⬇️ Word herunterladen",
                        data=docx_bytes,
                        file_name=f"lernplan_{datetime.now().strftime('%Y%m%d')}.docx",
                        mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"Fehler beim Word-Export: {str(e)}")
    
    with col3:
        if st.button("💾 Als JSON speichern", use_container_width=True):
            json_str = json.dumps(st.session_state.study_plan, ensure_ascii=False, indent=2)
            st.download_button(
                label="⬇️ JSON herunterladen",
                data=json_str,
                file_name=f"lernplan_{datetime.now().strftime('%Y%m%d')}.json",
                mime="application/json",
                use_container_width=True
            )


def show_visual_timeline():
    """Zeigt eine visuelle Timeline mit Prüfungen und blockierten Zeiten"""
    
    from datetime import datetime, timedelta
    
    # Sammle alle Events
    events = []
    
    # Prüfungen
    for exam in st.session_state.exams:
        # Fix: exam['date'] ist bereits ein date-Objekt, nicht String
        exam_date = exam['date'] if isinstance(exam['date'], datetime) else exam['date']
        if not isinstance(exam_date, datetime):
            exam_date = datetime.combine(exam_date, datetime.min.time())
        
        events.append({
            'date': exam_date,
            'type': 'exam',
            'title': exam['subject'],
            'exam_type': exam.get('exam_type', 'Klausur')
        })
    
    # Blockierte Zeiten
    for period in st.session_state.blocked_periods:
        # Fix: Daten sind bereits date-Objekte
        start = period['start_date']
        end = period['end_date']
        
        if not isinstance(start, datetime):
            start = datetime.combine(start, datetime.min.time())
        if not isinstance(end, datetime):
            end = datetime.combine(end, datetime.min.time())
        
        # Erstelle Event für jeden Tag im Zeitraum
        current = start
        while current <= end:
            events.append({
                'date': current,
                'type': 'blocked',
                'title': period['name'],
                'block_type': period.get('type', 'Ferien')
            })
            current += timedelta(days=1)
    
    if not events:
        st.info("Keine Prüfungen oder blockierte Zeiten vorhanden.")
        return
    
    # Sortiere Events nach Datum
    events.sort(key=lambda x: x['date'])
    
    # Erstelle Kalender-Grid
    start_date = min(e['date'] for e in events)
    end_date = max(e['date'] for e in events)
    
    # Beginne am Montag der Start-Woche
    calendar_start = start_date - timedelta(days=start_date.weekday())
    
    # Kalender-Header
    st.markdown("""
    <style>
    .calendar-grid {
        display: grid;
        grid-template-columns: repeat(7, 1fr);
        gap: 5px;
        margin: 20px 0;
    }
    .calendar-day {
        padding: 10px;
        border: 1px solid #ddd;
        border-radius: 5px;
        text-align: center;
        min-height: 70px;
        font-size: 12px;
    }
    .calendar-header {
        font-weight: bold;
        background: #f0f2f6;
        padding: 10px;
        text-align: center;
    }
    .day-exam {
        background: #ffebee;
        border-color: #e74c3c;
        font-weight: bold;
    }
    .day-blocked {
        background: #f5f5f5;
        border-color: #999;
        color: #666;
    }
    .day-free {
        background: white;
    }
    .day-weekend {
        background: #e3f2fd;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Wochentage Header
    weekdays = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']
    header_html = '<div class="calendar-grid">'
    for day in weekdays:
        header_html += f'<div class="calendar-header">{day}</div>'
    
    # Generiere Kalender (max 12 Wochen)
    current_date = calendar_start
    max_weeks = 12
    week_count = 0
    
    while current_date <= end_date and week_count < max_weeks:
        # Prüfe ob Tag ein Event hat
        day_events = [e for e in events if e['date'].date() == current_date.date()]
        
        day_class = "day-free"
        day_content = current_date.strftime('%d.%m.')
        
        if day_events:
            if any(e['type'] == 'exam' for e in day_events):
                exam_events = [e for e in day_events if e['type'] == 'exam']
                day_class = "day-exam"
                day_content += '<br>📝 ' + '<br>'.join([e['title'][:15] for e in exam_events])
            elif any(e['type'] == 'blocked' for e in day_events):
                day_class = "day-blocked"
                day_content += '<br>🚫'
        
        # Wochenende markieren
        if current_date.weekday() >= 5:
            day_class += " day-weekend"
        
        header_html += f'<div class="calendar-day {day_class}">{day_content}</div>'
        
        # Neue Woche?
        if current_date.weekday() == 6:
            week_count += 1
        
        current_date += timedelta(days=1)
    
    header_html += '</div>'
    st.markdown(header_html, unsafe_allow_html=True)
    
    # Legende
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("📝 **Prüfung** (rot)")
    with col2:
        st.markdown("🚫 **Blockiert** (grau)")
    with col3:
        st.markdown("⬜ **Frei** (weiß)")


def show_overview_page():
    """Übersichtsseite mit Statistiken"""
    
    st.markdown("### 📊 Übersicht & Statistiken")
    
    if not st.session_state.exams:
        st.info("Noch keine Daten verfügbar. Füge Prüfungen hinzu, um Statistiken zu sehen.")
        return
    
    # Key Metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("📚 Prüfungen gesamt", len(st.session_state.exams))
    
    with col2:
        total_hours = sum(e['study_hours_needed'] for e in st.session_state.exams)
        st.metric("⏱️ Lernstunden gesamt", f"{total_hours}h")
    
    with col3:
        next_exam = min(st.session_state.exams, key=lambda x: x['date'])
        days_until = (next_exam['date'] - datetime.now().date()).days
        st.metric("📅 Nächste Prüfung", f"{days_until} Tage")
    
    with col4:
        blocked_days = sum(p['days_count'] for p in st.session_state.blocked_periods) if st.session_state.blocked_periods else 0
        st.metric("🚫 Blockierte Tage", blocked_days)
    
    # Timeline
    st.markdown("---")
    st.markdown("#### 📅 Prüfungs-Timeline")
    
    sorted_exams = sorted(st.session_state.exams, key=lambda x: x['date'])
    
    for exam in sorted_exams:
        days_until = (exam['date'] - datetime.now().date()).days
        
        if days_until < 0:
            status = "🟢 Vorbei"
        elif days_until <= 7:
            status = "🔴 Dringend"
        elif days_until <= 14:
            status = "🟡 Bald"
        else:
            status = "🔵 Geplant"
        
        st.markdown(f"""
        <div class="exam-card">
            <strong>{status} {exam['subject']}</strong><br>
            📅 {exam['date'].strftime('%d.%m.%Y')} ({days_until} Tage)<br>
            ⭐ Schwierigkeit: {'⭐' * exam['difficulty']}<br>
            ⏱️ Lernzeit: {exam['study_hours_needed']}h
        </div>
        """, unsafe_allow_html=True)
    
    # Visuelle Timeline
    if st.session_state.exams or st.session_state.blocked_periods:
        st.markdown("---")
        st.markdown("#### 📅 Visueller Zeitplan")
        show_visual_timeline()


if __name__ == "__main__":
    main()
