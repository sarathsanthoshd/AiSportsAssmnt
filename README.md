# 🏆 AI-Powered Sports Talent Assessment Platform

**Smart India Hackathon 2025 Project — Team Framers**

An **AI-driven web platform** to democratize sports talent assessment by analyzing athlete performance from simple video uploads. The system leverages **pose estimation, action recognition, and performance metric computation** to provide **objective, standardized, and automated reports** for athletes and coaches.

---

## 📌 Problem Statement
- No standardized assessment method available nationwide.  
- Aspiring athletes lack exposure & fair evaluation opportunities.  
- Manual assessment is **slow, biased, and inconsistent**.  
- Infrastructure barriers make **mass participation difficult**.

---

## 🚀 Proposed Solution
Athletes can record their **fitness/sports test videos** using mobile cameras. The platform:
1. **Detects and classifies** the performed sport/action.  
2. **Extracts pose skeletons** using MediaPipe.  
3. **Computes sport-specific metrics** (angles, reps, speed, accuracy).  
4. Generates an **automated evaluation report (0–10 rating)**.

### ✅ Key Features
- 🎥 **Video Upload & Analysis** (mp4/avi support)  
- 🏃 **Pose Estimation** (33 keypoints via MediaPipe)  
- 📊 **Performance Metrics**  
  - Javelin → Release angle, wrist speed  
  - Push-ups → Repetition count, depth  
  - Archery → Draw ratio  
  - Table Tennis → Rally count, wrist speed  
- 📈 **Final Report & Rating** (0–10)

---

## 🏗️ System Architecture

**Workflow:**
1. Upload video.  
2. Detect sport (Transformer model classification).  
3. Extract pose skeletons.  
4. Run sport-specific metric analysis.  
5. Generate metrics + rating.  
6. Report stored for history & comparison.  

**Technology Stack:**
- **Programming:** Python  
- **Frameworks:** Django (Frontend + Backend), PyTorch (ML), HuggingFace Transformers  
- **Libraries:** MediaPipe, OpenCV, NumPy, SciPy, AV  
- **Deployment:** Django Web App (Future: Cloud/Mobile)  

---

## 📊 Evaluation Metrics
- **Coverage Ratio** → % frames with pose detected  
- **Angles** → Release angle (Javelin), Takeoff angle (High Jump)  
- **Speeds** → Wrist speeds, hip rotation  
- **Counts** → Push-up reps, rallies in Table Tennis  
- **Report Score** → Weighted sum of all metrics → Final Rating  

---

## 🌍 Impact
- ⚡ **Fast & Automated**: Reduces manual assessment delays  
- 🎯 **Accurate & Consistent**: AI-driven evaluation  
- 🙌 **Athlete Empowerment**: Grassroots athletes can self-analyze  
- 🏅 **Coaching Support**: Coaches get **objective data**  
- 💸 **Low-cost solution** deployable via **web & mobile**  

---

## 🔮 Future Scope
- Expand to **more sports** (sprinting, swimming, weightlifting)  
- **Mobile app version** with offline support  
- Integration with **wearables & IoT devices**  
- Personalized **AI coaching assistant**  
- AR/VR-based **immersive training modules**  

---

## 📂 Project Structure
sports-assessment-system/
│── frontend/ # React / HTML-CSS-JS based UI
│── backend/ # Django server + ML models
│ ├── models/ # Trained ML/transformer models
│ ├── views.py # Django backend logic
│ ├── urls.py # API endpoints
│ └── settings.py # Django configuration
│── media/ # Sample videos & reports
│── requirements.txt # Dependencies
│── manage.py # Django entry point
└── README.md # Project Documentation

2️⃣ Backend Setup (Django + ML)
cd backend
python -m venv venv
source venv/bin/activate   # (Windows: venv\Scripts\activate)
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

3️⃣ Frontend Setup
cd frontend
npm install
npm start

📸 Sample Outputs

Video Analysis Report → Angles, reps, speed metrics

Final Rating (0–10) with detailed performance breakdown 

📚 References

MediaPipe

TimeSformer (Transformer for Video Classification)

Kinetics-400 Dataset

PyTorch Image Models