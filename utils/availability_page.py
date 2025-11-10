"""
Vereinfachte Verfügbarkeits-Seite
Kombiniert Wochenplan + Blockierte Zeiten in einer einfachen UX
"""

import streamlit as st
from datetime import datetime, timedelta


def show_availability_page():
    """VEREINFACHTE Verfügbarkeits-Seite - ersetzt Wochenplan + Blockierte Zeiten"""
    
    st.markdown("### 📅 Deine Verfügbarkeit")
    st.markdown("*Wann kannst du lernen? Gib an, wie viele Stunden pro Tag du realistisch fürs Lernen Zeit hast.*")
    
    # Einfache Tabs
    tab1, tab2 = st.tabs(["📆 Typische Woche", "🚫 Ausnahmen"])
    
    with tab1:
        st.markdown("#### 📆 Wie sieht deine normale Woche aus?")
        st.caption("Trage ein, wie viele Stunden pro Tag du REALISTISCH lernen kannst")
        
        days = ["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"]
        
        # Vereinfacht: Nur Stunden pro Tag, keine komplexen Aktivitäten
        if 'daily_availability' not in st.session_state:
            st.session_state.daily_availability = {day: 3 for day in days}  # Default: 3h
        
        col1, col2, col3, col4 = st.columns(4)
        cols = [col1, col2, col3, col4]
        
        for idx, day in enumerate(days):
            with cols[idx % 4]:
                hours = st.number_input(
                    day[:2],  # "Mo", "Di", etc.
                    min_value=0,
                    max_value=12,
                    value=st.session_state.daily_availability.get(day, 3),
                    step=1,
                    key=f"avail_{day}",
                    help=f"Stunden für {day}"
                )
                st.session_state.daily_availability[day] = hours
        
        # Zusammenfassung
        st.markdown("---")
        total_weekly = sum(st.session_state.daily_availability.values())
        avg_daily = total_weekly / 7
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total/Woche", f"{total_weekly}h")
        with col2:
            st.metric("Durchschnitt/Tag", f"{avg_daily:.1f}h")
        with col3:
            workdays = sum(st.session_state.daily_availability[d] for d in days[:5])
            st.metric("Mo-Fr Total", f"{workdays}h")
    
    with tab2:
        st.markdown("#### 🚫 Zeiträume mit KEINER oder REDUZIERTER Lernzeit")
        st.caption("z.B. Ferien, Prüfungswoche (andere Fächer), Urlaub, Events")
        
        # Vereinfachtes Blockierte-Zeiten-Formular
        with st.form("add_exception"):
            col1, col2 = st.columns(2)
            
            with col1:
                exception_name = st.text_input(
                    "Bezeichnung",
                    placeholder="z.B. Weihnachtsferien, Urlaub, Geburtstagsparty"
                )
                
                start_date = st.date_input(
                    "Von",
                    min_value=datetime.now().date(),
                    value=datetime.now().date(),
                    format="DD.MM.YYYY"
                )
            
            with col2:
                end_date = st.date_input(
                    "Bis",
                    min_value=datetime.now().date(),
                    value=datetime.now().date() + timedelta(days=7),
                    format="DD.MM.YYYY"
                )
                
                daily_hours = st.number_input(
                    "Stunden/Tag in diesem Zeitraum",
                    min_value=0,
                    max_value=12,
                    value=0,
                    help="0 = komplett blockiert, 2-3 = reduzierte Zeit verfügbar"
                )
            
            submitted = st.form_submit_button("➕ Zeitraum hinzufügen")
            
            if submitted:
                if not exception_name:
                    st.error("Bitte gib eine Bezeichnung ein!")
                elif start_date > end_date:
                    st.error("Start-Datum muss vor End-Datum liegen!")
                else:
                    days_count = (end_date - start_date).days + 1
                    
                    if 'blocked_periods' not in st.session_state:
                        st.session_state.blocked_periods = []
                    
                    st.session_state.blocked_periods.append({
                        'name': exception_name,
                        'start_date': start_date,
                        'end_date': end_date,
                        'available_hours_per_day': daily_hours,
                        'days_count': days_count,
                        'total_available_hours': daily_hours * days_count,
                        'type': 'Sonstige'  # Vereinfacht
                    })
                    
                    st.success(f"✅ Zeitraum '{exception_name}' hinzugefügt!")
                    st.rerun()
        
        # Liste der Ausnahmen
        if st.session_state.get('blocked_periods'):
            st.markdown("---")
            st.markdown("**Erfasste Zeiträume:**")
            
            for idx, period in enumerate(st.session_state.blocked_periods):
                col1, col2, col3 = st.columns([3, 2, 1])
                
                with col1:
                    st.write(f"**{period['name']}**")
                    st.caption(f"{period['start_date'].strftime('%d.%m.%Y')} - {period['end_date'].strftime('%d.%m.%Y')}")
                
                with col2:
                    if period['available_hours_per_day'] == 0:
                        st.write("🚫 Komplett blockiert")
                    else:
                        st.write(f"⏰ {period['available_hours_per_day']}h/Tag")
                
                with col3:
                    if st.button("🗑️", key=f"del_period_{idx}"):
                        st.session_state.blocked_periods.pop(idx)
                        st.rerun()
                
                st.markdown("---")
