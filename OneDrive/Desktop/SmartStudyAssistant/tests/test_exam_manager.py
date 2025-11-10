"""Unit tests für ExamManager"""

import unittest
from datetime import datetime, timedelta
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.exam_manager import ExamManager


class TestExamManager(unittest.TestCase):
    """Test cases für ExamManager"""
    
    def setUp(self):
        """Setup vor jedem Test"""
        self.manager = ExamManager()
        
    def test_add_exam(self):
        """Test: Prüfung hinzufügen"""
        exam_data = {
            'subject': 'Mathematik',
            'date': '15.12.2025',
            'exam_type': 'Klausur',
            'difficulty': 8,
            'ects': 6,
            'topics': 'Lineare Algebra, Analysis'
        }
        
        result = self.manager.add_exam(exam_data)
        self.assertTrue(result)
        self.assertEqual(len(self.manager.exams), 1)
        
    def test_add_invalid_exam(self):
        """Test: Ungültige Prüfung ablehnen"""
        exam_data = {
            'subject': '',
            'date': 'invalid-date',
            'exam_type': 'Klausur'
        }
        
        result = self.manager.add_exam(exam_data)
        self.assertFalse(result)
        self.assertEqual(len(self.manager.exams), 0)
        
    def test_get_upcoming_exams(self):
        """Test: Kommende Prüfungen abrufen"""
        # Füge Prüfung in der Zukunft hinzu
        future_date = (datetime.now() + timedelta(days=30)).strftime('%d.%m.%Y')
        exam_data = {
            'subject': 'Physik',
            'date': future_date,
            'exam_type': 'Klausur',
            'difficulty': 7,
            'ects': 5
        }
        
        self.manager.add_exam(exam_data)
        upcoming = self.manager.get_upcoming_exams()
        
        self.assertEqual(len(upcoming), 1)
        self.assertEqual(upcoming[0]['subject'], 'Physik')
        
    def test_calculate_total_study_hours(self):
        """Test: Gesamte Lernstunden berechnen"""
        exam_data = {
            'subject': 'Informatik',
            'date': '20.12.2025',
            'exam_type': 'Klausur',
            'difficulty': 9,
            'ects': 8,
            'topics': 'Algorithmen'
        }
        
        self.manager.add_exam(exam_data)
        total_hours = self.manager.calculate_total_study_hours()
        
        # Schwierigkeit 9 * ECTS 8 = mindestens 72 Stunden
        self.assertGreaterEqual(total_hours, 72)
        
    def test_remove_exam(self):
        """Test: Prüfung entfernen"""
        exam_data = {
            'subject': 'Chemie',
            'date': '10.01.2026',
            'exam_type': 'Klausur',
            'difficulty': 6,
            'ects': 4
        }
        
        self.manager.add_exam(exam_data)
        self.assertEqual(len(self.manager.exams), 1)
        
        self.manager.remove_exam(0)
        self.assertEqual(len(self.manager.exams), 0)


if __name__ == '__main__':
    unittest.main()
