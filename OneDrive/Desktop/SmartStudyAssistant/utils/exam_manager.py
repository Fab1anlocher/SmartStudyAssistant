"""
Exam Manager - Verwaltung und Validierung von Prüfungen
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import json


class ExamManager:
    """Verwaltet Prüfungen und deren Validierung"""
    
    def __init__(self):
        self.exams: List[Dict[str, Any]] = []
    
    def add_exam(
        self,
        subject: str,
        date: datetime,
        difficulty: int,
        study_hours_needed: int,
        topics: Optional[List[str]] = None,
        notes: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Fügt eine neue Prüfung hinzu
        
        Args:
            subject: Fach/Thema
            date: Prüfungsdatum
            difficulty: Schwierigkeit 1-5
            study_hours_needed: Geschätzte Lernstunden
            topics: Liste von Themen (optional)
            notes: Zusätzliche Notizen (optional)
            
        Returns:
            Erstellte Prüfung als Dict
        """
        
        # Validierung
        self._validate_exam_data(subject, date, difficulty, study_hours_needed)
        
        exam = {
            'id': len(self.exams) + 1,
            'subject': subject,
            'date': date,
            'difficulty': difficulty,
            'study_hours_needed': study_hours_needed,
            'topics': topics or [],
            'notes': notes or '',
            'created_at': datetime.now(),
            'status': self._determine_status(date)
        }
        
        self.exams.append(exam)
        return exam
    
    def remove_exam(self, exam_id: int) -> bool:
        """
        Entfernt eine Prüfung
        
        Args:
            exam_id: ID der zu entfernenden Prüfung
            
        Returns:
            True wenn erfolgreich, False wenn nicht gefunden
        """
        for i, exam in enumerate(self.exams):
            if exam['id'] == exam_id:
                self.exams.pop(i)
                return True
        return False
    
    def update_exam(self, exam_id: int, **kwargs) -> Optional[Dict[str, Any]]:
        """
        Aktualisiert eine Prüfung
        
        Args:
            exam_id: ID der Prüfung
            **kwargs: Zu aktualisierende Felder
            
        Returns:
            Aktualisierte Prüfung oder None
        """
        for exam in self.exams:
            if exam['id'] == exam_id:
                exam.update(kwargs)
                if 'date' in kwargs:
                    exam['status'] = self._determine_status(kwargs['date'])
                return exam
        return None
    
    def get_exam(self, exam_id: int) -> Optional[Dict[str, Any]]:
        """Holt eine Prüfung nach ID"""
        for exam in self.exams:
            if exam['id'] == exam_id:
                return exam
        return None
    
    def get_all_exams(self) -> List[Dict[str, Any]]:
        """Gibt alle Prüfungen zurück"""
        return self.exams
    
    def get_upcoming_exams(self, days: int = 30) -> List[Dict[str, Any]]:
        """
        Gibt kommende Prüfungen zurück
        
        Args:
            days: Anzahl Tage in die Zukunft
            
        Returns:
            Liste der kommenden Prüfungen
        """
        cutoff_date = datetime.now().date() + timedelta(days=days)
        upcoming = [
            exam for exam in self.exams
            if exam['date'] >= datetime.now().date() and exam['date'] <= cutoff_date
        ]
        return sorted(upcoming, key=lambda x: x['date'])
    
    def get_exams_by_difficulty(self, min_difficulty: int = 1) -> List[Dict[str, Any]]:
        """Filtert Prüfungen nach Schwierigkeit"""
        return [exam for exam in self.exams if exam['difficulty'] >= min_difficulty]
    
    def calculate_total_study_hours(self) -> int:
        """Berechnet Gesamtstunden aller Prüfungen"""
        return sum(exam['study_hours_needed'] for exam in self.exams)
    
    def get_study_hours_per_day(self, available_hours_per_day: int = 3) -> Dict[str, Any]:
        """
        Berechnet wie viele Stunden pro Tag gelernt werden muss
        
        Args:
            available_hours_per_day: Verfügbare Lernstunden pro Tag
            
        Returns:
            Statistiken über Lernaufwand
        """
        if not self.exams:
            return {
                'total_hours': 0,
                'days_until_first_exam': 0,
                'required_hours_per_day': 0,
                'is_feasible': True
            }
        
        total_hours = self.calculate_total_study_hours()
        next_exam = min(self.exams, key=lambda x: x['date'])
        days_until = (next_exam['date'] - datetime.now().date()).days
        
        if days_until <= 0:
            days_until = 1
        
        required_hours_per_day = total_hours / days_until
        is_feasible = required_hours_per_day <= available_hours_per_day
        
        return {
            'total_hours': total_hours,
            'days_until_first_exam': days_until,
            'required_hours_per_day': round(required_hours_per_day, 2),
            'available_hours_per_day': available_hours_per_day,
            'is_feasible': is_feasible,
            'recommendation': self._get_workload_recommendation(
                required_hours_per_day, 
                available_hours_per_day
            )
        }
    
    def export_to_json(self) -> str:
        """Exportiert Prüfungen als JSON"""
        return json.dumps(
            self.exams,
            default=str,
            indent=2,
            ensure_ascii=False
        )
    
    def import_from_json(self, json_data: str) -> bool:
        """
        Importiert Prüfungen aus JSON
        
        Args:
            json_data: JSON String mit Prüfungsdaten
            
        Returns:
            True wenn erfolgreich
        """
        try:
            imported_exams = json.loads(json_data)
            
            # Datum-Konvertierung
            for exam in imported_exams:
                if isinstance(exam['date'], str):
                    exam['date'] = datetime.fromisoformat(exam['date']).date()
                if 'created_at' in exam and isinstance(exam['created_at'], str):
                    exam['created_at'] = datetime.fromisoformat(exam['created_at'])
            
            self.exams = imported_exams
            return True
            
        except Exception as e:
            print(f"Import-Fehler: {str(e)}")
            return False
    
    def _validate_exam_data(
        self,
        subject: str,
        date: datetime,
        difficulty: int,
        study_hours_needed: int
    ):
        """Validiert Prüfungsdaten"""
        
        if not subject or len(subject.strip()) == 0:
            raise ValueError("Fach/Thema darf nicht leer sein")
        
        if date < datetime.now().date():
            raise ValueError("Prüfungsdatum liegt in der Vergangenheit")
        
        if difficulty < 1 or difficulty > 5:
            raise ValueError("Schwierigkeit muss zwischen 1 und 5 liegen")
        
        if study_hours_needed < 1:
            raise ValueError("Lernstunden müssen mindestens 1 sein")
    
    def _determine_status(self, exam_date: datetime) -> str:
        """Bestimmt Status der Prüfung basierend auf Datum"""
        
        days_until = (exam_date - datetime.now().date()).days
        
        if days_until < 0:
            return "vorbei"
        elif days_until <= 3:
            return "dringend"
        elif days_until <= 7:
            return "bald"
        elif days_until <= 14:
            return "kommend"
        else:
            return "geplant"
    
    def _get_workload_recommendation(
        self,
        required_hours: float,
        available_hours: float
    ) -> str:
        """Gibt Empfehlung basierend auf Workload"""
        
        if required_hours <= available_hours * 0.5:
            return "👍 Entspannt - Du hast genug Zeit!"
        elif required_hours <= available_hours * 0.8:
            return "✅ Gut machbar mit deiner verfügbaren Zeit"
        elif required_hours <= available_hours:
            return "⚠️ Wird knapp - halte dich an den Plan!"
        else:
            return "🚨 Sehr ambitioniert - überlege Prioritäten zu setzen!"


def validate_study_plan_feasibility(
    exams: List[Dict[str, Any]],
    hours_per_day: int
) -> Dict[str, Any]:
    """
    Prüft ob ein Lernplan realistisch ist
    
    Args:
        exams: Liste der Prüfungen
        hours_per_day: Verfügbare Stunden pro Tag
        
    Returns:
        Analyse der Machbarkeit
    """
    
    if not exams:
        return {
            'is_feasible': True,
            'warning': None,
            'recommendations': []
        }
    
    total_hours = sum(e['study_hours_needed'] for e in exams)
    next_exam_date = min(e['date'] for e in exams)
    days_available = (next_exam_date - datetime.now().date()).days
    
    if days_available <= 0:
        return {
            'is_feasible': False,
            'warning': 'Die nächste Prüfung ist bereits überfällig!',
            'recommendations': [
                'Konzentriere dich auf das Wichtigste',
                'Nutze jede verfügbare Minute'
            ]
        }
    
    required_hours_per_day = total_hours / days_available
    
    recommendations = []
    
    if required_hours_per_day > hours_per_day * 1.5:
        recommendations.append('Reduziere die Anzahl der Prüfungen oder verschiebe einige')
    
    if required_hours_per_day > 6:
        recommendations.append('Mehr als 6 Stunden pro Tag ist nicht nachhaltig')
    
    difficult_exams = [e for e in exams if e['difficulty'] >= 4]
    if difficult_exams:
        recommendations.append(f'Du hast {len(difficult_exams)} schwere Prüfungen - plane extra Zeit ein')
    
    return {
        'is_feasible': required_hours_per_day <= hours_per_day,
        'required_hours_per_day': round(required_hours_per_day, 2),
        'available_hours_per_day': hours_per_day,
        'days_available': days_available,
        'total_hours_needed': total_hours,
        'warning': 'Plan ist sehr ambitioniert!' if required_hours_per_day > hours_per_day else None,
        'recommendations': recommendations
    }
