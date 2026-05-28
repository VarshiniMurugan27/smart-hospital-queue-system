# 🏥 Smart Hospital Queue Management System

A highly optimized and structured **Flask-based Web Application** designed to automate and streamline patient token generation and multi-queue management. 

This project solves real-world hospital waiting-room congestion by decoupling token booking from live queue tracking, powered by automated dynamic QR-code data streaming.

---

## 🚀 Key Features

* **📦 Multi-Doctor Queue Isolation:** Parallel multi-tracking architecture using unique dynamic data dictionaries. Tokens are segregated individually for specialized departments:
  * **Dr. Naveena** (General Medicine / OPD)
  * **Dr. Pushmitha** (Pediatrics)
  * **Dr. Kiruthi** (Gynaecology / Specialty Care)
* **🖼️ Dynamic In-Memory QR Code Generation:** On-the-fly execution that streams system metadata directly to the user interface via Base64 binary encoding (Zero hard-drive overhead!).
* **📺 Real-time Live Queue Dashboard:** Dedicated internal screen layout simulating the exact active state of the medical queue chamber for patient navigation.
* **📱 Responsive & Interactive UI:** Styled meticulously with semantic structure for deployment readiness on modern browser viewports.

---

## 📂 Project Structure

```text
queue-management/
│
├── app.py
├── README.md
├── requirements.txt
└── templates/
    └── index.html