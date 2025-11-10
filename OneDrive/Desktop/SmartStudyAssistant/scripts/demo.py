"""
Demo & Testing-Skript für Smart Study Assistant
"""

from datetime import datetime, timedelta

# Beispiel-Prüfungsdaten
DEMO_EXAMS = [
    {
        'subject': 'Mathematik Analysis',
        'date': (datetime.now() + timedelta(days=20)).date(),
        'difficulty': 5,
        'study_hours_needed': 30,
        'topics': [
            'Differentialrechnung',
            'Integralrechnung',
            'Funktionen',
            'Grenzwerte'
        ],
        'notes': 'Sehr anspruchsvoll - viele Übungsaufgaben nötig'
    },
    {
        'subject': 'Deutsch Literatur',
        'date': (datetime.now() + timedelta(days=28)).date(),
        'difficulty': 2,
        'study_hours_needed': 10,
        'topics': [
            'Goethe - Faust I',
            'Interpretationstechniken',
            'Epochen der Literatur'
        ],
        'notes': 'Buchzusammenfassung vorhanden, eher leicht'
    },
    {
        'subject': 'Geschichte 20. Jahrhundert',
        'date': (datetime.now() + timedelta(days=35)).date(),
        'difficulty': 3,
        'study_hours_needed': 15,
        'topics': [
            'Erster Weltkrieg',
            'Weimarer Republik',
            'Zweiter Weltkrieg',
            'Kalter Krieg'
        ],
        'notes': 'Zeitleisten erstellen, viele Daten'
    },
    {
        'subject': 'Physik Mechanik',
        'date': (datetime.now() + timedelta(days=42)).date(),
        'difficulty': 4,
        'study_hours_needed': 25,
        'topics': [
            'Newtonsche Gesetze',
            'Energie und Arbeit',
            'Impuls',
            'Kreisbewegung'
        ],
        'notes': 'Formeln üben, Verständnis wichtig'
    }
]

# Beispiel-Lernpräferenzen
DEMO_PREFERENCES = {
    'hours_per_day': 3,
    'preferred_times': ['Abends (18-24)'],
    'include_weekends': True,
    'break_days': ['Sonntag'],
    'use_spaced_repetition': True,
    'prioritize_difficult': True,
    'include_breaks': True
}


def print_demo_info():
    """Gibt Demo-Informationen aus"""
    
    print("=" * 70)
    print("📚 SMART STUDY ASSISTANT - DEMO DATEN")
    print("=" * 70)
    print()
    print(f"Anzahl Beispiel-Prüfungen: {len(DEMO_EXAMS)}")
    print()
    
    for i, exam in enumerate(DEMO_EXAMS, 1):
        days_until = (exam['date'] - datetime.now().date()).days
        print(f"{i}. {exam['subject']}")
        print(f"   📅 Datum: {exam['date'].strftime('%d.%m.%Y')} (in {days_until} Tagen)")
        print(f"   ⭐ Schwierigkeit: {'⭐' * exam['difficulty']}")
        print(f"   ⏱️  Lernstunden: {exam['study_hours_needed']}h")
        print(f"   📖 Themen: {len(exam['topics'])} Hauptthemen")
        print()
    
    print("-" * 70)
    print("LERNPRÄFERENZEN:")
    print("-" * 70)
    print(f"⏰ Stunden/Tag: {DEMO_PREFERENCES['hours_per_day']}h")
    print(f"🕐 Bevorzugte Zeiten: {', '.join(DEMO_PREFERENCES['preferred_times'])}")
    print(f"📅 Wochenenden nutzen: {'Ja' if DEMO_PREFERENCES['include_weekends'] else 'Nein'}")
    print(f"🚫 Freie Tage: {', '.join(DEMO_PREFERENCES['break_days']) if DEMO_PREFERENCES['break_days'] else 'Keine'}")
    print()
    print("=" * 70)
    print("💡 TIPP: Starte die App mit 'streamlit run app.py'")
    print("=" * 70)


if __name__ == "__main__":
    print_demo_info()
