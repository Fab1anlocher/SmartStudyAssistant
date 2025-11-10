"""Unit tests für PDF Generator"""

import unittest
import sys
import os
from datetime import datetime

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from utils.pdf_generator import create_study_plan_pdf


class TestPDFGenerator(unittest.TestCase):
    """Test cases für PDF Generator"""
    
    def test_create_simple_pdf(self):
        """Test: Einfaches PDF erstellen"""
        study_plan = {
            'total_study_time': '120 Stunden',
            'start_date': '11.11.2025',
            'end_date': '15.12.2025',
            'weeks_available': 5,
            'daily_schedule': [
                {
                    'date': '11.11.2025',
                    'day_of_week': 'Montag',
                    'sessions': [
                        {
                            'time': '09:00-11:00',
                            'subject': 'Mathematik',
                            'topic': 'Lineare Algebra',
                            'duration': '2 Stunden'
                        }
                    ]
                }
            ]
        }
        
        exams = [
            {
                'subject': 'Mathematik',
                'date': '15.12.2025',
                'exam_type': 'Klausur',
                'ects': 6,
                'difficulty': 8
            }
        ]
        
        pdf_bytes = create_study_plan_pdf(study_plan, exams)
        
        # Prüfe ob PDF-Bytes generiert wurden
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertGreater(len(pdf_bytes), 1000)  # PDF sollte mindestens 1KB sein
        
        # Prüfe PDF Header
        self.assertTrue(pdf_bytes.startswith(b'%PDF'))
        
    def test_pdf_with_multiple_exams(self):
        """Test: PDF mit mehreren Prüfungen"""
        study_plan = {
            'total_study_time': '200 Stunden',
            'start_date': '11.11.2025',
            'end_date': '20.01.2026',
            'weeks_available': 10,
            'daily_schedule': []
        }
        
        exams = [
            {
                'subject': 'Mathematik',
                'date': '15.12.2025',
                'exam_type': 'Klausur',
                'ects': 6,
                'difficulty': 8
            },
            {
                'subject': 'Physik',
                'date': '10.01.2026',
                'exam_type': 'Hausarbeit',
                'ects': 8,
                'difficulty': 9
            }
        ]
        
        pdf_bytes = create_study_plan_pdf(study_plan, exams)
        
        self.assertIsInstance(pdf_bytes, bytes)
        self.assertGreater(len(pdf_bytes), 1000)


if __name__ == '__main__':
    unittest.main()
