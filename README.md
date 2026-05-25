Spanish Verb Trainer is an educational web application designed for the intensive study and practice of Spanish verb conjugations. This project is developed at the intersection of applied linguistics and software engineering.
The main difference between this application and mainstream EdTech platforms is the use of a generative testing method (the user manually types the correct form instead of multiple-choice guessing) and algorithmic generation of morphological paradigms on the server, eliminating the need to store thousands of static word forms in a database.

✨ Key Features
Spaced Repetition System (SRS): An integrated algorithm based on the Ebbinghaus forgetting curve. The system dynamically calculates the next review date for each verb depending on the user's recall success.
Algorithmic Morphology: The backend dynamically generates correct verb forms, applying the linguistic "boot rule" (regla de la bota) to process vocalic root mutations (e → ie, o → ue, etc.).
Modular Isolation: Users can choose to practice specific verb categories (regular, stem-changing, highly irregular) or mix all types in a single session.
Minimalist UI: An interface specifically designed to minimize cognitive load, featuring an integrated virtual keyboard for Spanish diacritics.
Gamification & Analytics: Instant didactic feedback, a dynamic progress dictionary, and visual performance statistics.

🛠 Tech Stack
Backend: Python 3, Flask (Microframework)
Database: SQLite (Relational DB)
Frontend: HTML5, CSS3, Jinja2 (Templating engine)
Lexical Base: Formed in accordance with the normative Plan Curricular del Instituto Cervantes (A1-A2 levels).

1) Clone the repository to your local machine: 
git clone https://github.com/katerynakysla/spanish-verbs-app.git

2) Navigate to the project directory: 
cd spanish-verbs-app

3) Create and activate a virtual environment: 
python -m venv venv
# For Windows:
venv\Scripts\activate
# For Mac/Linux:
source venv/bin/activate

4) Install the required dependencies:
pip install -r requirements.txt

5)Run the Flask application:
flask run

After starting the server, open your browser and go to http://127.0.0.1:5000.

📂 Database Structure
The project uses an optimized relational data model consisting of the following tables:
Users — stores student authentication data.
Verbs — the registry of infinitives with their conjugation type markers.
IrregularConjugations — handles morphological exceptions.
UserProgress — dynamically tracks individual learning trajectories and SRS intervals.



