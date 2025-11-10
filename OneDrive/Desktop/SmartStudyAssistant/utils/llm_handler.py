"""
LLM Handler - Intelligente Lernplan-Generierung mit OpenAI
"""

import os
from datetime import datetime, timedelta
from typing import List, Dict, Any
import json
from openai import OpenAI


class StudyPlanGenerator:
    """Generiert intelligente Lernpläne mit LLM"""
    
    def __init__(self, model: str = "gpt-4o-mini"):
        """
        Initialisiert den Generator
        
        Args:
            model: OpenAI Modell (gpt-4o-mini, gpt-4o, gpt-3.5-turbo)
        """
        self.model = model
        api_key = os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            raise ValueError("OPENAI_API_KEY nicht gefunden! Bitte in .env oder Sidebar eingeben.")
        
        self.client = OpenAI(api_key=api_key)
        
        # System-Prompt - OPTIMIERT FÜR MINIMALE TOKENS + VALIDES JSON
        self.system_prompt = """Du bist ein Study Coach für Studenten. Erstelle realistische Studienpläne.

PRINZIPIEN:
- Hausarbeiten: früh starten, kontinuierlich arbeiten
- Klausuren: Spaced Repetition, letzte Woche intensiv
- Präsentationen: mehrfach üben
- Schwere Leistungen (hohe ECTS) priorisieren
- Realistische Zeiten (Studenten haben Vorlesungen/Jobs)
- Pausen einplanen

OUTPUT: Valides JSON (WICHTIG: Keine Zeilenumbrüche in Strings!) mit daily_schedule (date, day_of_week, sessions[time, subject, topic, duration, activity, notes]), summary, total_study_hours, exam_timeline, tips.
WICHTIG: Verwende escaped Quotes (\") in Strings, keine newlines."""
    
    def generate_study_plan(
        self, 
        exams: List[Dict[str, Any]], 
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generiert einen Lernplan mit LLM
        
        Args:
            exams: Liste der Prüfungen
            preferences: Lernpräferenzen des Users
            
        Returns:
            Strukturierter Lernplan als Dictionary
        """
        
        # Prepare exams data - KOMPAKT
        exams_info = []
        for exam in exams:
            # Nur essenzielle Felder
            exam_info = {
                'typ': exam.get('type', 'Klausur'),
                'fach': exam['subject'],
                'datum': exam['date'].strftime('%d.%m.%Y'),
                'schwierigkeit': exam['difficulty'],
                'stunden': exam['study_hours_needed'],
                'ects': exam.get('ects_credits', 0)
            }
            # Topics nur wenn vorhanden
            if exam.get('topics'):
                exam_info['themen'] = exam['topics'][:100]  # Kürzen
            exams_info.append(exam_info)
        
        # User-Prompt - MINIMAL
        user_prompt = f"""Plan für Leistungen:
{json.dumps(exams_info, ensure_ascii=False)}

Präferenzen: {preferences['hours_per_day']}h/Tag, Zeiten: {','.join(preferences['preferred_times'])}, Wochenende: {'ja' if preferences['include_weekends'] else 'nein'}"""
        
        # Wochenplan hinzufügen (NEU!)
        weekly = preferences.get('weekly_schedule', {})
        if weekly:
            weekly_summary = []
            for day, activities in weekly.items():
                if activities:
                    total_hours = sum(
                        (datetime.strptime(a['end_time'], '%H:%M') - datetime.strptime(a['start_time'], '%H:%M')).seconds / 3600
                        for a in activities
                    )
                    available = max(0, 12 - total_hours)
                    weekly_summary.append(f"{day[:2]}: {available:.0f}h frei")
            if weekly_summary:
                user_prompt += f"\nWochenplan: {', '.join(weekly_summary)}"
        
        # Blockierte Zeiten nur wenn vorhanden
        blocked = preferences.get('blocked_periods', [])
        if blocked:
            blocked_compact = []
            for p in blocked:
                start = p['start_date'].strftime('%d.%m') if hasattr(p['start_date'], 'strftime') else str(p['start_date'])
                end = p['end_date'].strftime('%d.%m') if hasattr(p['end_date'], 'strftime') else str(p['end_date'])
                hours_per_day = p.get('available_hours_per_day', 0)
                if hours_per_day == 0:
                    blocked_compact.append(f"{p['type']} {start}-{end} (blockiert)")
                else:
                    blocked_compact.append(f"{p['type']} {start}-{end} ({hours_per_day}h/Tag)")
            user_prompt += f"\nZeiträume: {', '.join(blocked_compact)}"
        
        user_prompt += f"\nStart: {datetime.now().strftime('%d.%m.%Y')}. Format: DD.MM.YYYY. JSON output."
        
        try:
            # API-Call - OPTIMIERT FÜR KOSTEN
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                max_tokens=3000,  # Erhöht für vollständiges JSON
                response_format={"type": "json_object"}
            )
            
            # Parse Response mit Error Handling
            plan_json = response.choices[0].message.content
            
            try:
                study_plan = json.loads(plan_json)
            except json.JSONDecodeError as e:
                # Fallback: Versuche JSON zu reparieren
                import re
                # Entferne problematische Zeichen
                cleaned_json = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', plan_json)
                try:
                    study_plan = json.loads(cleaned_json)
                except:
                    # Letzter Fallback: Erstelle Minimal-Plan
                    study_plan = {
                        "summary": "Fehler beim Parsen - Bitte neu generieren",
                        "daily_schedule": [],
                        "tips": ["Versuche die Generierung erneut"]
                    }
            
            # Validierung und Nachbearbeitung
            study_plan = self._validate_and_enhance_plan(study_plan, exams, preferences)
            
            return study_plan
            
        except json.JSONDecodeError as e:
            raise Exception(f"JSON-Parsing-Fehler: {str(e)}\nBitte versuche es erneut oder wähle ein anderes Modell.")
        except Exception as e:
            raise Exception(f"Fehler bei der LLM-Generierung: {str(e)}")
    
    def _validate_and_enhance_plan(
        self, 
        plan: Dict[str, Any], 
        exams: List[Dict[str, Any]],
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validiert und verbessert den generierten Plan
        
        Args:
            plan: Generierter Plan vom LLM
            exams: Original Prüfungsdaten
            preferences: Lernpräferenzen
            
        Returns:
            Validierter und verbesserter Plan
        """
        
        # Sicherstellen, dass alle notwendigen Felder vorhanden sind
        if 'summary' not in plan:
            plan['summary'] = "Dein personalisierter Lernplan"
        
        if 'daily_schedule' not in plan:
            plan['daily_schedule'] = []
        
        if 'tips' not in plan:
            plan['tips'] = [
                "Halte dich an die geplanten Zeiten",
                "Mache regelmäßig Pausen",
                "Belohne dich nach erfolgreichen Lernsessions"
            ]
        
        # Berechne total_study_hours wenn nicht vorhanden
        if 'total_study_hours' not in plan:
            total_hours = 0
            for day in plan.get('daily_schedule', []):
                for session in day.get('sessions', []):
                    # Parse duration (z.B. "2h", "1.5h")
                    duration_str = session.get('duration', '0h')
                    try:
                        hours = float(duration_str.replace('h', '').replace('H', '').strip())
                        total_hours += hours
                    except:
                        pass
            plan['total_study_hours'] = total_hours
        
        # Exam Timeline erstellen wenn nicht vorhanden
        if 'exam_timeline' not in plan:
            plan['exam_timeline'] = []
            for exam in sorted(exams, key=lambda x: x['date']):
                days_until = (exam['date'] - datetime.now().date()).days
                plan['exam_timeline'].append({
                    'subject': exam['subject'],
                    'date': exam['date'].strftime('%d.%m.%Y'),
                    'days_until': days_until,
                    'difficulty': exam['difficulty']
                })
        
        return plan
    
    def regenerate_from_feedback(
        self,
        original_plan: Dict[str, Any],
        feedback: str,
        exams: List[Dict[str, Any]],
        preferences: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Regeneriert Plan basierend auf User-Feedback
        
        Args:
            original_plan: Ursprünglicher Plan
            feedback: User-Feedback (z.B. "Zu viele Stunden am Montag")
            exams: Prüfungsdaten
            preferences: Lernpräferenzen
            
        Returns:
            Angepasster Plan
        """
        
        user_prompt = f"""Du hast folgenden Lernplan erstellt:

{json.dumps(original_plan, indent=2, ensure_ascii=False)}

Der User hat folgendes Feedback:
"{feedback}"

Bitte passe den Plan entsprechend an und erstelle eine verbesserte Version im selben JSON-Format."""
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.7,
                response_format={"type": "json_object"}
            )
            
            plan_json = response.choices[0].message.content
            updated_plan = json.loads(plan_json)
            
            return self._validate_and_enhance_plan(updated_plan, exams, preferences)
            
        except Exception as e:
            raise Exception(f"Fehler bei der Plan-Anpassung: {str(e)}")


def get_study_tips(subject: str, difficulty: int) -> List[str]:
    """
    Generiert fachspezifische Lerntipps
    
    Args:
        subject: Fach/Thema
        difficulty: Schwierigkeit (1-5)
        
    Returns:
        Liste von Lerntipps
    """
    
    base_tips = [
        "📝 Erstelle Zusammenfassungen in eigenen Worten",
        "🎯 Setze dir klare Tagesziele",
        "⏰ Nutze die Pomodoro-Technik (25min Fokus, 5min Pause)",
        "🔄 Wiederhole Gelerntes regelmäßig (Spaced Repetition)",
        "👥 Erkläre Konzepte anderen (Feynman-Technik)",
        "💪 Belohne dich nach erfolgreichen Sessions"
    ]
    
    # Schwierigkeitsbasierte Tipps
    if difficulty >= 4:
        base_tips.extend([
            "⚠️ Starte früh mit diesem Fach - es ist anspruchsvoll",
            "📚 Teile komplexe Themen in kleine Häppchen",
            "👨‍🏫 Suche dir bei Bedarf Hilfe (Tutor, Lerngruppe)"
        ])
    
    # Fachspezifische Tipps
    subject_lower = subject.lower()
    
    if any(word in subject_lower for word in ['math', 'mathe', 'statistik', 'physik']):
        base_tips.extend([
            "✏️ Übung macht den Meister - rechne viele Aufgaben",
            "📐 Verstehe die Konzepte, nicht nur auswendig lernen",
            "🧮 Nutze Online-Tools zum Überprüfen deiner Lösungen"
        ])
    
    elif any(word in subject_lower for word in ['geschichte', 'geschichte', 'politik']):
        base_tips.extend([
            "🗺️ Erstelle Zeitleisten und Mind-Maps",
            "📖 Verknüpfe Ereignisse mit Geschichten",
            "🎭 Visualisiere historische Szenarien"
        ])
    
    elif any(word in subject_lower for word in ['sprache', 'deutsch', 'englisch', 'französisch']):
        base_tips.extend([
            "📚 Lies viel in der Zielsprache",
            "🗣️ Übe aktiv sprechen und schreiben",
            "📱 Nutze Apps wie Anki für Vokabeln"
        ])
    
    return base_tips[:8]  # Max 8 Tipps
