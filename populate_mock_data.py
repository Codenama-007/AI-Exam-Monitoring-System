import db_manager
import random
from datetime import datetime, timedelta

def populate():
    print("Initializing database...")
    db_manager.init_db()
    
    # Clear existing events first to start fresh
    db_manager.clear_db()
    
    print("Inserting mock suspicious events...")
    
    # Let's generate events for 3 different student IDs
    # Student 1: High risk (phone detection and multiple head deviations)
    # Student 2: Medium risk (several head deviations)
    # Student 3: Low risk (single head deviation)
    
    now = datetime.now()
    
    # Student 1 events
    db_manager.log_event("1", 0.65, "Head Deviation")
    db_manager.log_event("1", 0.82, "Phone Detected")
    db_manager.log_event("1", 0.88, "Phone & Head Deviation")
    db_manager.log_event("1", 0.75, "Phone Detected")
    
    # Student 2 events
    db_manager.log_event("2", 0.61, "Head Deviation")
    db_manager.log_event("2", 0.68, "Head Deviation")
    
    # Student 3 events
    db_manager.log_event("3", 0.62, "Head Deviation")
    
    print("\nMock data populated successfully!")
    print("Database has been seeded with suspicious activities for Student 1, 2, and 3.")
    print("You can now run 'streamlit run dashboard.py' or 'python report.py' to view them!")

if __name__ == "__main__":
    populate()
