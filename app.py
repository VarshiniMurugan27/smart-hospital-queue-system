from flask import Flask, render_template, request
import qrcode
import io
import base64

app = Flask(__name__)

# Core Database
hospital_data = {
    "Dr. Naveena": {"next_token": 1, "current_token": 0},
    "Dr. Pushmitha": {"next_token": 1, "current_token": 0},
    "Dr. Kiruthi": {"next_token": 1, "current_token": 0}
}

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
            token = hospital_data[doctor_name]["next_token"]
            hospital_data[doctor_name]["next_token"] += 1
            
            if hospital_data[doctor_name]["current_token"] == 0:
                hospital_data[doctor_name]["current_token"] = 1

            # --- QR CODE GENERATION LOGIC ---
            # Real-time-la scan panna token detail varra maari text generate panrom
            qr_text = f"Hospital System\nPatient: {patient_name}\nDoctor: {doctor_name}\nToken: #{token}"
            
            qr = qrcode.QRCode(version=1, box_size=5, border=2)
            qr.add_data(qr_text)
            qr.make(fit=True)
            
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Image-ah database-la store பண்ணாம, memory-லேயே byte-ah mathi HTML-ku anuprom
            buffered = io.BytesIO()
            img.save(buffered, format="PNG")
            qr_img_base64 = base64.b64encode(buffered.getvalue()).decode('utf-8')

        elif action == 'next_patient':
            if hospital_data[doctor_name]["current_token"] < hospital_data[doctor_name]["next_token"] - 1:
                hospital_data[doctor_name]["current_token"] += 1

    return render_template('index.html', token=token, name=patient_name, doctor=doctor_name, live_data=hospital_data, qr_code=qr_img_base64)

if __name__ == '__main__':
    app.run(debug=True)