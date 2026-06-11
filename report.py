import os
import db_manager
from datetime import datetime

def generate_terminal_report(summary_data):
    """Prints a beautifully formatted ASCII summary report to the terminal."""
    print("\n" + "=" * 30)
    print("       EXAM MONITORING SUMMARY      ")
    print("=" * 30)
    
    if not summary_data:
        print("No suspicious incidents logged during this session.")
        print("=" * 30 + "\n")
        return
        
    for student in summary_data:
        print(f"\nStudent {student['student_id']}")
        print(f"Incidents: {student['incident_count']}")
        print(f"Highest Score: {student['max_score']:.2f}")
        print(f"Risk Level: {student['risk_level']}")
        
    print("\n" + "=" * 30 + "\n")

def generate_markdown_report(summary_data, events_data):
    """Generates a detailed Markdown report file."""
    report_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exam_report.md")
    
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# 🛡️ Exam Monitoring Session Report\n\n")
        f.write(f"**Generated On:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Total Tracked Students with Incidents:** {len(summary_data)}\n")
        f.write(f"**Total Suspicious Events Logged:** {len(events_data)}\n\n")
        
        f.write("## 📊 Student Integrity Summary\n\n")
        if not summary_data:
            f.write("No suspicious incidents recorded during this exam session.\n")
        else:
            f.write("| Student ID | Incident Count | Highest Score | Risk Level |\n")
            f.write("| --- | --- | --- | --- |\n")
            for student in summary_data:
                # Color code status in MD using badges
                risk = student['risk_level']
                if risk == "HIGH":
                    risk_str = "🔴 HIGH"
                elif risk == "MEDIUM":
                    risk_str = "🟠 MEDIUM"
                else:
                    risk_str = "🟢 LOW"
                f.write(f"| Student {student['student_id']} | {student['incident_count']} | {student['max_score']:.2f} | {risk_str} |\n")
                
            f.write("\n\n## 📋 Detailed Events Log\n\n")
            f.write("| Event ID | Student ID | Timestamp | Score | Detection Type |\n")
            f.write("| --- | --- | --- | --- | --- |\n")
            for event in events_data:
                f.write(f"| {event['id']} | Student {event['student_id']} | {event['timestamp']} | {event['score']:.2f} | {event['event_type']} |\n")
                
    print(f"[REPORT] Markdown report successfully written to: {report_path}")
    return report_path

def generate_pdf_report(summary_data, events_data):
    """Attempts to generate a PDF report if FPDF is installed."""
    try:
        from fpdf import FPDF
    except ImportError:
        print("[REPORT] Note: Install 'fpdf' (pip install fpdf) to automatically generate PDF summaries.")
        return None
        
    class PDF(FPDF):
        def header(self):
            # Title
            self.set_font('Arial', 'B', 15)
            self.cell(0, 10, 'Exam Monitoring Integrity Report', 0, 1, 'C')
            self.set_font('Arial', 'I', 10)
            self.cell(0, 10, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 0, 1, 'C')
            self.ln(5)
            
        def footer(self):
            # Position at 1.5 cm from bottom
            self.set_y(-15)
            self.set_font('Arial', 'I', 8)
            self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

    pdf = PDF()
    pdf.alias_nb_pages()
    pdf.add_page()
    
    # Session summary block
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Session Metrics Summary', 0, 1, 'L')
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 7, f"Total Students with Incidents: {len(summary_data)}", 0, 1, 'L')
    pdf.cell(0, 7, f"Total Logged Events: {len(events_data)}", 0, 1, 'L')
    pdf.ln(5)
    
    # Table of Student Summary
    pdf.set_font('Arial', 'B', 11)
    pdf.cell(40, 8, 'Student ID', 1)
    pdf.cell(40, 8, 'Incident Count', 1)
    pdf.cell(45, 8, 'Highest Score', 1)
    pdf.cell(45, 8, 'Risk Level', 1)
    pdf.ln()
    
    pdf.set_font('Arial', '', 10)
    for student in summary_data:
        pdf.cell(40, 7, f"Student {student['student_id']}", 1)
        pdf.cell(40, 7, str(student['incident_count']), 1)
        pdf.cell(45, 7, f"{student['max_score']:.2f}", 1)
        pdf.cell(45, 7, student['risk_level'], 1)
        pdf.ln()
        
    pdf.ln(10)
    
    # Detailed Events Log
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(0, 10, 'Detailed Log of suspicious Events', 0, 1, 'L')
    
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(20, 8, 'ID', 1)
    pdf.cell(30, 8, 'Student ID', 1)
    pdf.cell(45, 8, 'Timestamp', 1)
    pdf.cell(25, 8, 'Score', 1)
    pdf.cell(60, 8, 'Type', 1)
    pdf.ln()
    
    pdf.set_font('Arial', '', 9)
    for event in events_data:
        pdf.cell(20, 7, str(event['id']), 1)
        pdf.cell(30, 7, f"Student {event['student_id']}", 1)
        pdf.cell(45, 7, event['timestamp'], 1)
        pdf.cell(25, 7, f"{event['score']:.2f}", 1)
        pdf.cell(60, 7, event['event_type'], 1)
        pdf.ln()
        
    pdf_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "exam_report.pdf")
    pdf.output(pdf_path, 'F')
    print(f"[REPORT] PDF report successfully compiled to: {pdf_path}")
    return pdf_path

def main():
    summary_data = db_manager.get_student_summary()
    events_data = db_manager.get_all_events()
    
    # 1. Output ASCII to terminal
    generate_terminal_report(summary_data)
    
    # 2. Export detailed Markdown
    generate_markdown_report(summary_data, events_data)
    
    # 3. Export PDF if possible
    generate_pdf_report(summary_data, events_data)

if __name__ == "__main__":
    main()
