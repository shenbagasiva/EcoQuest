# 🌱 EcoQuest – AI-Powered Waste Segregation Platform

EcoQuest is an AI-powered, gamified web application designed to encourage responsible waste segregation. It uses image classification to identify different categories of waste and provides an interactive platform for users to track their environmental activities.

## ✨ Features

- **AI Waste Classification:** Identifies waste using a trained machine learning model.
- **Four Waste Categories:** Wet-Biodegradable, Dry-Recyclable, Hazardous and E-Waste.
- **User Authentication:** User registration and email-based login.
- **Password Recovery:** OTP-based email verification and password reset.
- **Gamification:** XP, levels, streaks and achievements.
- **Progress Dashboard:** Displays waste identification activity and progress.

## 📸 Project Screenshots

### Dashboard
![EcoQuest Dashboard](screenshot/dashboard.png)

### AI Waste Scanner
![AI Waste Scanner](screenshot/scanner.png)

### Scan Result
![Scan Result](screenshot/scan-result.png)

### Waste Categories
![Waste Categories](screenshot/waste-categories.png)

### Achievements
![Achievements](screenshot/achievements.png)

### Progress Tracking
![Progress Tracking](screenshot/progress.png)

### Login
![Login](screenshot/login.png)

### Registration
![Registration](screenshot/register.png)

### Forgot Password
![Forgot Password](screenshot/forgot-password.png)

### OTP Verification
![OTP Verification](screenshot/verify-otp.png)

### Password Reset
![Password Reset](screenshot/reset-password.png)

### Email Verification
![Email Verification](screenshot/email-verification.png)

### User Profile
![User Profile](screenshot/user-profile.png)

### Additional Feature
![Additional Feature](screenshot/additional-feature.png)

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| HTML, CSS, JavaScript | Frontend |
| Python | Backend programming |
| Flask | Web framework and API |
| SQLite | Database |
| Teachable Machine | AI image classification |
| Git & GitHub | Version control |

## 📁 Project Structure

```text
EcoQuest/
├── Backend/
│   ├── app.py
│   ├── auth.py
│   ├── database.py
│   └── __init__.py
├── my_model/
│   ├── model.json
│   ├── metadata.json
│   └── weights.bin
├── screenshot/
├── index.html
├── dashboard.html
├── identify.html
├── achievements.html
├── progress.html
├── login.html
├── register.html
├── forgot-password.html
├── verify-otp.html
├── reset-password.html
├── script.js
├── style.css
├── requirements.txt
└── README.md
```

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/shenbagasiva/EcoQuest.git
cd EcoQuest
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure email settings

Set the following environment variables for email-based OTP functionality:

- `ECOQUEST_EMAIL`
- `ECOQUEST_APP_PASSWORD`
- `ECOQUEST_SECRET_KEY`

Never publish email passwords or private credentials.

### 4. Run the application

```bash
python Backend/app.py
```

Open the application at:

`http://127.0.0.1:5000`

## 🤖 AI Model

EcoQuest uses a trained image classification model exported from Google Teachable Machine. The model is stored in the `my_model` directory and is used by the frontend for waste identification.

## 🔐 Security

- Passwords are handled using secure password-hashing utilities.
- Sensitive email credentials are configured through environment variables.
- Database files and training datasets are excluded from version control.

## 👨‍💻 Developer

**Shenbaga Siva**

B.E. Computer Science and Engineering Student

GitHub: [@shenbagasiva](https://github.com/shenbagasiva)

---

*Building technology for a cleaner and more sustainable future.* 🌍