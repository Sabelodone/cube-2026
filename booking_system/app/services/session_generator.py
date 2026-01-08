# app/services/session_generator.py
from datetime import datetime, timedelta
from typing import List
import logging
from sqlalchemy.orm import Session
from app.db.models import Session as SessionModel

logger = logging.getLogger(__name__)

class SessionGenerator:
    def __init__(self):
        # Your fixed subjects and tutor
        self.subjects = ["Mathematics", "Physical Sciences"]
        self.grades = ["10", "11", "12"]
        self.tutor = "Amanda Motaung"
        
        # Group session settings (Sundays only)
        self.group_settings = {
            "type": "group",
            "max_students": 15,
            "price": 500.00,
            "duration": 60,  # 60 minutes
            "times": ["10:00", "14:00"]  # Sunday group times
        }
        
        # Private session settings (Weekdays)
        self.private_settings = {
            "type": "private", 
            "max_students": 1,
            "price": 200.00,
            "duration": 60,  # 60 minutes
            "times": ["16:00", "17:00", "18:00"]  # Weekday private times
        }
    
    def generate_monthly_sessions(self, db: Session, months_ahead: int = 3):
        """Generate sessions for the next X months"""
        logger.info(f"Generating sessions for next {months_ahead} months")
        
        today = datetime.now()
        generated_count = 0
        
        # Generate for each month
        for month_offset in range(months_ahead):
            month_start = today.replace(day=1) + timedelta(days=month_offset * 30)
            
            # Generate group sessions (Sundays only)
            group_generated = self._generate_group_sessions(db, month_start)
            
            # Generate private sessions (Weekdays)
            private_generated = self._generate_private_sessions(db, month_start)
            
            generated_count += group_generated + private_generated
        
        logger.info(f"Generated {generated_count} total sessions")
        return generated_count
    
    def _generate_group_sessions(self, db: Session, month_start: datetime) -> int:
        """Generate group sessions for all Sundays in a month"""
        generated = 0
        
        # Get all Sundays in the month
        sundays = self._get_weekdays_in_month(month_start, weekday=6)  # Sunday = 6
        
        for sunday in sundays:
            for subject in self.subjects:
                for grade in self.grades:
                    for time_str in self.group_settings["times"]:
                        # Create session time
                        start_time = datetime.combine(
                            sunday.date(),
                            datetime.strptime(time_str, "%H:%M").time()
                        )
                        
                        # Skip if in the past
                        if start_time < datetime.now():
                            continue
                        
                        # Check if session already exists
                        existing = self._session_exists(db, subject, grade, "group", start_time)
                        if existing:
                            continue
                        
                        # Create session
                        session = SessionModel(
                            subject=subject,
                            grade=grade,
                            session_type="group",
                            tutor_name=self.tutor,
                            start_time=start_time,
                            duration_minutes=self.group_settings["duration"],
                            end_time=start_time + timedelta(minutes=self.group_settings["duration"]),
                            price=self.group_settings["price"],
                            max_students=self.group_settings["max_students"],
                            current_students=0,
                            is_active=True,
                            is_bookable=True
                        )
                        
                        db.add(session)
                        generated += 1
        
        db.commit()
        logger.info(f"Generated {generated} group sessions for {month_start.strftime('%B %Y')}")
        return generated
    
    def _generate_private_sessions(self, db: Session, month_start: datetime) -> int:
        """Generate private sessions for weekdays in a month"""
        generated = 0
        
        # Get all weekdays (Monday-Friday) in the month
        weekdays = []
        for weekday in range(0, 5):  # Monday=0 to Friday=4
            weekdays.extend(self._get_weekdays_in_month(month_start, weekday))
        
        for day in weekdays:
            for subject in self.subjects:
                for grade in self.grades:
                    for time_str in self.private_settings["times"]:
                        # Create session time
                        start_time = datetime.combine(
                            day.date(),
                            datetime.strptime(time_str, "%H:%M").time()
                        )
                        
                        # Skip if in the past
                        if start_time < datetime.now():
                            continue
                        
                        # Check if session already exists
                        existing = self._session_exists(db, subject, grade, "private", start_time)
                        if existing:
                            continue
                        
                        # Create session
                        session = SessionModel(
                            subject=subject,
                            grade=grade,
                            session_type="private",
                            tutor_name=self.tutor,
                            start_time=start_time,
                            duration_minutes=self.private_settings["duration"],
                            end_time=start_time + timedelta(minutes=self.private_settings["duration"]),
                            price=self.private_settings["price"],
                            max_students=self.private_settings["max_students"],
                            current_students=0,
                            is_active=True,
                            is_bookable=True
                        )
                        
                        db.add(session)
                        generated += 1
        
        db.commit()
        logger.info(f"Generated {generated} private sessions for {month_start.strftime('%B %Y')}")
        return generated
    
    def _get_weekdays_in_month(self, month_start: datetime, weekday: int) -> List[datetime]:
        """Get all specific weekdays in a month"""
        days = []
        current = month_start
        
        # Move to first occurrence of the weekday
        while current.weekday() != weekday:
            current += timedelta(days=1)
        
        # Get all occurrences in the month
        while current.month == month_start.month:
            days.append(current)
            current += timedelta(days=7)
        
        return days
    
    def _session_exists(self, db: Session, subject: str, grade: str, 
                       session_type: str, start_time: datetime) -> bool:
        """Check if session already exists"""
        return db.query(SessionModel).filter(
            SessionModel.subject == subject,
            SessionModel.grade == grade,
            SessionModel.session_type == session_type,
            SessionModel.start_time == start_time
        ).first() is not None
    
    def cleanup_old_sessions(self, db: Session):
        """Deactivate sessions from yesterday and older"""
        yesterday = datetime.now() - timedelta(days=1)
        
        updated = db.query(SessionModel).filter(
            SessionModel.start_time <= yesterday,
            SessionModel.is_active == True
        ).update({"is_active": False})
        
        db.commit()
        logger.info(f"Deactivated {updated} old sessions")
        return updated