from flask import Flask, render_template, request
import sqlite3
import qrcode
import io
import base64

app = Flask(__name__)

DB_FILE = "hospital.db"

# --- DATABASE SETUP SYSTEM ---
def init_db():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_name TEXT NOT NULL,
            doctor_name TEXT NOT NULL,
            token_number INTEGER NOT NULL,
            status TEXT DEFAULT 'Waiting'
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS doctor_status (
            doctor_name TEXT PRIMARY KEY,
            current_token INTEGER DEFAULT 0
        )
    ''')
    
    doctors = ["Dr. Naveena", "Dr. Pushmitha", "Dr. Kiruthi"]
    for doc in doctors:
        cursor.execute("INSERT OR IGNORE INTO doctor_status (doctor_name, current_token) VALUES (?, 0)", (doc,))
        
    conn.commit()
    conn.close()

def get_live_data():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    cursor.execute("SELECT doctor_name, current_token FROM doctor_status")
    rows = cursor.fetchall()
    
    live_data = {}
    for row in rows:
        doc_name = row[0]
        curr_tok = row[1]
        
        cursor.execute("SELECT MAX(token_number) FROM bookings WHERE doctor_name = ?", (doc_name,))
        max_tok = cursor.fetchone()[0]
        next_tok = (max_tok + 1) if max_tok else 1
        
        live_data[doc_name] = {"current_token": curr_tok, "next_token": next_tok}
        
    conn.close()
    return live_data

@app.route('/', methods=['GET', 'POST'])
def home():
    token = None
    patient_name = None
    doctor_name = None
    qr_img_base64 = None

    if request.method == 'POST':
        action = request.form.get('action')
        doctor_name = request.form.get('doctor')

        if action == 'book':
            patient_name = request.form.get('patient')
            
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            
            cursor.execute("SELECT MAX(token_number) FROM bookings WHERE doctor_name = ?", (doctor_name,))
            max_tok = cursor.fetchone()[0]
            token = (max_tok + 1) if max_tok else 1
            
            cursor.execute("INSERT INTO bookings (patient_name, doctor_name, token_number) VALUES (?, ?, ?)",
                           (patient_name, doctor_name, token))
            
            cursor.execute("SELECT current_token FROM doctor_status WHERE doctor_name = ?", (doctor_name,))
            if cursor.fetchone()[0] == 0:
                cursor.execute("UPDATE doctor_status SET current_token = 1 WHERE doctor_name = ?", (doctor_name,))
                
            conn.commit()
            conn.close()

            qr_text = f"Hospital System\nPatient: {patient_name}\nDoctor: {doctor_name}\nToken: #{token}"
            qr = qrcode.QRCode(version=1, box_size=5, border=2)
            qr.add_data(qr_text)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            
            buffered = io.BytesIO()
            img.save(buffered, format="PNG")
            qr_img_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')

        elif action == 'next_patient':
            conn = sqlite3.connect(DB_FILE)
            cursor = conn.cursor()
            
            cursor.execute("SELECT current_token FROM doctor_status WHERE doctor_name = ?", (doctor_name,))
            curr_tok = cursor.fetchone()[0]
            
            cursor.execute("SELECT MAX(token_number) FROM bookings WHERE doctor_name = ?", (doctor_name,))
            max_tok = cursor.fetchone()[0] or 0
            
            if curr_tok < max_tok:
                cursor.execute("UPDATE doctor_status SET current_token = ? WHERE doctor_name = ?", (curr_tok + 1, doctor_name))
                
            conn.commit()
            conn.close()

    live_hospital_records = get_live_data()
    return render_template('index.html', token=token, name=patient_name, doctor=doctor_name, live_data=live_hospital_records, qr_code=qr_img_base64)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
