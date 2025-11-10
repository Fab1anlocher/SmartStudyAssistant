# 📚 Smart Study Assistant

<div align="center">

**KI-gestützte Lernplan-App für Uni-Studenten** 🎓

[![Python](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![Streamlit](https://img.shields.io/badge/streamlit-1.30+-FF4B4B.svg)](https://streamlit.io/)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4-412991.svg)](https://openai.com/)
[![Status](https://img.shields.io/badge/status-student%20project-orange.svg)](https://github.com/Fab1anlocher/ai-survey-streamlit)

Intelligente Studienpläne mit GPT-4o • Blockierte Zeiten • PDF-Export • ECTS-Gewichtung

</div>

---

## 🎯 Features

- 📝 **6 Prüfungstypen** - Klausuren, Hausarbeiten, Präsentationen, Projekte, Seminararbeiten, Mündliche Prüfungen
- 🧠 **GPT-4o Integration** - Intelligente Lernpläne mit optimierten Prompts (67% Token-Ersparnis)
- 📅 **Wochenplan** - Individueller Alltag (Vorlesungen, Job, Sport) wird berücksichtigt
- ⏰ **Blockierte Zeiten** - Ferien, Events & Praktika mit verfügbaren Stunden/Tag
- ✏️ **Bearbeitbar** - Manuelles Anpassen & Verfeinern des generierten Plans
- 📄 **Multi-Export** - PDF & Word (editierbar) für weitere Anpassungen
- 📊 **ECTS-Gewichtung** - Automatische Priorisierung nach Credit Points
-  **Visuelle Timeline** - Kalenderansicht mit farbcodierten Events
- 💾 **Aufwand-Level** - Intuitiv statt präziser Stundenangaben
- 🇨🇭 **Schweizer Format** - DD.MM.YYYY Datumsformat

## 🎓 Für Studenten optimiert

- ✅ **Individueller Wochenplan**: Montag Vorlesung, Mittwoch Job, Freitag Training - alles wird berücksichtigt
- ✅ **Hausarbeiten**: Früher Start, kontinuierliche Arbeit über Wochen
- ✅ **ECTS-Gewichtung**: 8 ECTS = mehr Zeit als 4 ECTS  
- ✅ **Blockierte Zeiten**: Ferien & Praktika mit konkreten Stunden/Tag (z.B. "2h/Tag verfügbar")
- ✅ **Realistische Planung**: Berücksichtigt Vorlesungen, Jobs & Freizeit
- ✅ **Token-Optimierung**: ~67% günstiger als Standard-Prompts (~0.1 Cent/Plan)
- ✅ **Editierbar**: Plan kann nachträglich manuell angepasst werden
- ✅ **Word-Export**: Weiterbearbeitung in Word möglich

## 🚀 Installation

```bash
# 1. Clone & Setup
git clone https://github.com/Fab1anlocher/ai-survey-streamlit.git
cd SmartStudyAssistant
pip install -r requirements.txt

# 2. API Key konfigurieren
cp config/.env.example .env
# Trage deinen OpenAI Key in .env ein

# 3. Start
python -m streamlit run app.py
```

**Windows Auto-Setup:**
```powershell
.\scripts\setup.ps1
```

App läuft auf: **http://localhost:8501** 🚀

## 🔐 Sicherheit

**API Keys sind geschützt:**
- `.env` in `.gitignore` → nicht committed
- `.streamlit/secrets.toml` in `.gitignore`  
- Template: `config/.env.example`

**Setup:**
```bash
cp config/.env.example .env
# Trage OpenAI Key ein
```

## 📖 Verwendung

1. **Wochenplan** → Trage deinen typischen Wochenablauf ein (Vorlesungen, Job, Sport, etc.)
2. **Prüfungen hinzufügen** → Typ, Datum, ECTS, Aufwand-Level
3. **Blockierte Zeiten** (optional) → Ferien, Events mit verfügbaren Stunden/Tag
4. **Lernplan generieren** → GPT-4o erstellt optimalen Plan basierend auf deinem Alltag
5. **Bearbeiten** → Manuell anpassen wenn nötig
6. **Exportieren** → Als PDF oder Word (editierbar!)

Die App führt dich durch den Prozess! 🎯

## 🏗️ Projektstruktur

```
SmartStudyAssistant/
├── app.py                      # Streamlit App (7 Seiten)
├── requirements.txt            # Dependencies (inkl. python-docx)
├── utils/                      # Core Modules
│   ├── llm_handler.py          # OpenAI (token-optimiert, Wochenplan-Integration)
│   ├── pdf_generator.py        # PDF Export
│   ├── word_exporter.py        # Word Export (editierbar)
│   └── exam_manager.py         # Prüfungsverwaltung
├── tests/                      # Unit Tests
├── config/                     # .env.example
├── scripts/                    # setup.ps1, demo.py
└── docs/                       # CHANGELOG.md
```

## 🔧 Tech Stack

- **Streamlit** - Web UI
- **OpenAI GPT-4o-mini** - LLM (token-optimiert)
- **ReportLab** - PDF Generation
- **Python 3.9+**

## 🐛 Troubleshooting

**API-Key Fehler:**
```
Error: OPENAI_API_KEY nicht gefunden!
```
→ Stelle sicher, dass `.env` existiert und den Key enthält, oder gib ihn in der Sidebar ein

**Import-Fehler:**
```
ModuleNotFoundError: No module named 'streamlit'
```
→ `pip install -r requirements.txt`

**PDF-Fehler:**
→ Stelle sicher, dass `reportlab` installiert ist

---

## � Dokumentation

- **[Installation für Lehrer/Admins](docs/INSTALLATION_LEHRER.md)** - Detaillierte Setup-Anleitung
- **[Schnellstart-Guide](docs/SCHNELLSTART.md)** - Quick Start für Nutzer  
- **[Changelog](docs/CHANGELOG.md)** - Versionshistorie & Updates

---

## 📚 Dokumentation

- **[Changelog](docs/CHANGELOG.md)** - Versionshistorie

---

**Viel Erfolg beim Lernen! 📚🎓**
