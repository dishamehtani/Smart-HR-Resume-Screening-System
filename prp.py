import os
import tempfile
from werkzeug.utils import secure_filename
import re
import pandas as pd
from flask import Flask, render_template, request, flash, redirect, url_for, session
from PyPDF2 import PdfReader
import spacy
import numpy as np


app = Flask(__name__)
app.secret_key = "your_secret_key"
nlp = spacy.load("en_core_web_sm")

# Dummy credentials for login
USER_CREDENTIALS = {"admin": "disha123"}


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        if username in USER_CREDENTIALS and USER_CREDENTIALS[username] == password:
            session["user"] = username  # ✅ Correctly storing user session
            return redirect(url_for("index"))
        else:
            flash("Invalid username or password. Try again.")
    return render_template("login.html")  # Ensures login page is rendered

@app.before_request
def require_login():
    allowed_routes = ["login", "static"]
    if "user" not in session and request.endpoint not in allowed_routes:
        return redirect(url_for("login"))  # ✅ Redirects to login only if user is not logged in



@app.route("/help")
def help():
    return render_template("help.html")


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")

def load_uploaded_resumes_df(allow_xlsx=False):
    csv_path = session.get("resume_csv_path") or os.path.join(os.getcwd(), "resume_data.csv")
    if os.path.exists(csv_path):
        try:
            return pd.read_csv(csv_path).fillna("")
        except pd.errors.EmptyDataError:
            return None
    if allow_xlsx:
        xlsx_path = os.path.join(os.getcwd(), "resume_data.xlsx")
        if os.path.exists(xlsx_path):
            return pd.read_excel(xlsx_path).fillna("")
    return None


@app.route('/highlight', methods=['GET', 'POST'])
def highlight_keywords():
    uploaded_folder = session.get("uploaded_folder")
    df = load_uploaded_resumes_df()

    if df is None:
        return render_template("highlight.html",
                               resumes=[],
                               all_skills=[],
                               selected_keywords=[],
                               uploaded_folder=uploaded_folder,
                               no_data=True)

    resumes = df.to_dict(orient='records')

    # Extract all unique skills for the dropdown
    all_skills = set()
    if 'Skills' in df.columns:
        for s in df['Skills']:
            skills = [skill.strip() for skill in str(s).split(',') if skill.strip()]
            all_skills.update(skills)
    all_skills = sorted(list(all_skills))

    # Get selected keywords from form
    selected_keywords = request.form.getlist('keywords') if request.method == 'POST' else []
    selected_set = set(selected_keywords)

    # Highlighting logic
    highlighted_resumes = []
    for resume in resumes:
        content = str(resume.get("Skills", ""))
        if content and selected_set:
            skills_list = [skill.strip() for skill in content.split(',') if skill.strip()]
            content = ", ".join(
                f"<mark>{skill}</mark>" if skill in selected_set else skill
                for skill in skills_list
            )
        resume["Skills"] = content
        highlighted_resumes.append(resume)

    return render_template("highlight.html",
                           resumes=highlighted_resumes,
                           all_skills=all_skills,
                           selected_keywords=selected_keywords,
                           uploaded_folder=uploaded_folder,
                           no_data=False)

# Extract years of experience from resume text
def extract_experience(text):
    matches = re.findall(r'(\d+(?:\.\d+)?)\s+years?', text, re.IGNORECASE)
    if matches:
        # Convert to float and return the max found value
        years = [float(m) for m in matches]
        return max(years)
    return 0  # No experience found


@app.route("/filter_experience", methods=["GET", "POST"])
def filter_experience():
    df = pd.read_csv("resume_data.csv")
    df['Experience'] = pd.to_numeric(df['Experience'], errors='coerce').fillna(0)  # 🛠️ Treat missing as 0

    filtered = df
    selected_years = request.form.get("experience")  # Example from a dropdown

    if selected_years:
        selected_years = float(selected_years)
        filtered = df[df['Experience'] >= selected_years]

    return render_template("filtered.html", resumes=filtered.to_dict(orient="records"))


@app.route('/insights')
def insights():
    uploaded_folder = session.get("uploaded_folder")
    df = load_uploaded_resumes_df(allow_xlsx=True)

    if df is None or df.empty:
        return render_template("insights.html",
                               skill_labels=[],
                               skill_counts=[],
                               cgpa_labels=[],
                               cgpa_counts=[],
                               uploaded_folder=uploaded_folder,
                               no_data=True)

    # Handle CGPA column
    cgpa_series = pd.to_numeric(df['CGPA'], errors='coerce').dropna() if 'CGPA' in df.columns else pd.Series(dtype=float)

    # ✅ Create CGPA bins
    cgpa_bins = {
        "< 6": int((cgpa_series < 6).sum()),
        "6 - 7": int(((cgpa_series >= 6) & (cgpa_series < 7)).sum()),
        "7 - 8": int(((cgpa_series >= 7) & (cgpa_series < 8)).sum()),
        "8 - 9": int(((cgpa_series >= 8) & (cgpa_series < 9)).sum()),
        "9+": int((cgpa_series >= 9).sum())
    }

    # ✅ Collect skill frequencies across all uploaded resumes
    from collections import Counter

    all_skills = []
    if 'Skills' in df.columns:
        for s in df['Skills']:
            skills = [skill.strip().capitalize() for skill in str(s).split(',') if skill.strip()]
            all_skills.extend(skills)

    skill_freq = Counter(all_skills)
    skill_freq = dict(sorted(skill_freq.items(), key=lambda x: x[1], reverse=True))

    # Prepare data for template
    skill_labels = list(skill_freq.keys())
    skill_counts = list(skill_freq.values())
    cgpa_labels = list(cgpa_bins.keys())
    cgpa_counts = list(cgpa_bins.values())

    return render_template("insights.html",
                           skill_labels=skill_labels,
                           skill_counts=skill_counts,
                           cgpa_labels=cgpa_labels,
                           cgpa_counts=cgpa_counts,
                           uploaded_folder=uploaded_folder,
                           no_data=False)


#@app.route("/forgot_password", methods=["GET", "POST"])
#def forgot_password():
    #if request.method == "POST":
       # username = request.form.get("username")
       # if username in USER_CREDENTIALS:
      #      flash("Password reset instructions have been sent to your email.", "success")
     #   else:
    #        flash("Username not found!", "error")
   # return render_template("forgot_password.html")
#
@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        username = request.form.get('username')
        # Process password reset logic here
        return "Password reset link sent!"  # Replace with actual logic

    return render_template('forgot_password.html')

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


# Extract text from a PDF file
def extract_text_from_pdf(file_path):
    try:
        reader = PdfReader(file_path)
        text = " ".join([page.extract_text() or "" for page in reader.pages])
        return text
    except Exception as e:
        return f"Error reading PDF: {e}"


# Extract email from text
def extract_email(text):
    match = re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', text)
    return match.group(0) if match else None


# Extract phone number from text
def extract_phone(text):
    match = re.search(r'\b\d{10}\b|\+\d{1,2}\s?\d{10}\b', text)
    return match.group(0) if match else None



# Improved Name Extraction
def extract_name(text):
    lines = text.split("\n")  # Split text into lines
    words = text.split()
    name_candidates = []

    # 1. Look at the first 5 lines (names are usually at the top)
    for line in lines[:5]:
        name_words = line.split()
        if len(name_words) >= 2 and all(word.isupper() for word in name_words[:3]):
            return " ".join(word.capitalize() for word in name_words[:3])
        if len(name_words) >= 2 and all(word.istitle() for word in name_words[:3]):
            return " ".join(name_words[:3])

    for i in range(len(words) - 2):
        if words[i].isupper() and words[i + 1].isupper() and words[i + 2].isupper():
            return f"{words[i].capitalize()} {words[i + 1].capitalize()} {words[i + 2].capitalize()}"
        if words[i].istitle() and words[i + 1].istitle() and words[i + 2].istitle():
            return f"{words[i]} {words[i + 1]} {words[i + 2]}"

    return None



# Extract skills from text
def extract_skills(text):
    skills = ["Python", "Java", "C++", "SQL", "HTML", "CSS", "JavaScript", "Machine Learning", "Data Analysis", "AWS",
              "Team work", "Creative thinking", "Data Structure", "Web Development", "C","R", "DBMS",  "OS", "Cyber Security" ,
              "operating system"," Problem-Solving", "Self-Discipline","Communication","Leadership","Analytical Thinking","Multi - tasking",
               " Problem Solving", "Front end development","UX Design","UI Development"]
    return ", ".join([skill for skill in skills if re.search(fr'\b{skill}\b', text, re.IGNORECASE)])



# Extract CGPA from text
def extract_cgpa(text):
    match = re.search(r'CGPA[:\s]+(\d{1,2}\.\d{2})', text, re.IGNORECASE)
    return float(match.group(1)) if match else None


# Extract 12th Marks
def extract_12th_marks(text):
    match = re.search(r'12th\s*\|\s*[\w\s]*\|\s*Percentage:\s*([\d.]+)\s*/\s*\d+', text, re.IGNORECASE)
    return float(match.group(1)) if match else None


# Extract 10th Marks
def extract_10th_marks(text):
    match = re.search(r'10th\s*\|\s*[\w\s]*\|\s*Percentage:\s*([\d.]+)\s*/\s*\d+', text, re.IGNORECASE)
    return float(match.group(1)) if match else None



# Extract education details
def extract_education(text):
    education_keywords = ["Education", "Educational Details"]
    stop_keywords = ["Projects", "Internships", "Awards", "Scholarships", "Extra Curricular Activities", "ASSESSMENTS","Research","Laboratory Skills ","PUBLICATIONS AND PRESENTATIONS " ,"Research / Laboratory Experience ","RESEARCH AND TEACHING EXPERIENCE ","Skills","Technical Summary", "Laboratory Experience "]
    lines = text.split("\n")
    education_details = []
    capture = False

    for line in lines:
        if any(keyword.lower() in line.lower() for keyword in education_keywords):
            capture = True
            continue
        if capture:
            if any(keyword.lower() in line.lower() for keyword in stop_keywords):
                break
            if line.strip():
                education_details.append(line.strip())

    return " | ".join(education_details) if education_details else "Not Found"


def process_resumes(folder_path):
    resumes = [os.path.join(folder_path, file) for file in os.listdir(folder_path) if file.lower().endswith(".pdf")]
    parsed_data = [parse_resume(resume) for resume in resumes]

    # Convert to DataFrame and replace NaN with empty strings
    df = pd.DataFrame(parsed_data).fillna("")

    # Save to CSV
    df.to_csv("resume_data.csv", index=False)

    # Write to Excel
    writer = pd.ExcelWriter("resume_data.xlsx", engine='xlsxwriter')
    df.to_excel(writer, index=False, sheet_name="Resumes")

    # Get workbook and worksheet objects
    workbook = writer.book
    worksheet = writer.sheets["Resumes"]

    # Apply formatting
    header_format = workbook.add_format({'bold': True, 'align': 'center', 'valign': 'vcenter', 'border': 1, 'bg_color': '#DCE6F1'})
    cell_format = workbook.add_format({'align': 'left', 'valign': 'vcenter', 'border': 1})

    # Set column widths and apply header formatting
    for i, col in enumerate(df.columns):
        max_length = max(df[col].astype(str).map(len).max(), len(col)) + 2
        worksheet.set_column(i, i, max_length)
        worksheet.write(0, i, col, header_format)

    # Apply cell formatting row by row
    for row in range(1, len(df) + 1):
        for col in range(len(df.columns)):
            value = df.iloc[row - 1, col]
            if isinstance(value, (int, float)):  # Write numbers
                worksheet.write_number(row, col, value, cell_format)
            else:  # Write strings
                worksheet.write(row, col, str(value), cell_format)

    # Enable auto-filtering
    worksheet.autofilter(0, 0, len(df), len(df.columns) - 1)

    writer.close()
    return parsed_data



# Parse a single resume
def parse_resume(file_path):
    text = extract_text_from_pdf(file_path)
    return {
        "File Name": os.path.basename(file_path),
        "Name": extract_name(text),
        "Email": extract_email(text),
        "Phone": extract_phone(text),
        "Skills": extract_skills(text),
        "Experience": extract_experience(text),
        "CGPA": extract_cgpa(text),
        "10th Marks": extract_10th_marks(text),
        "12th Marks": extract_12th_marks(text),
        "Education": extract_education(text),
    }




@app.route("/", methods=["GET", "POST"])
def index():
    print("Session data:", session)  # Debugging: Check if session contains "user"

    if "user" not in session:
        print("User not in session, redirecting to login")  # Debugging
        return redirect(url_for("login"))

    resumes_data = []
    filtered_data = []
    show_filters = False
    folder = None

    if request.method == "POST":
        if "process_resumes" in request.form:
            files = request.files.getlist("resume_files")
            uploaded_folder = None
            with tempfile.TemporaryDirectory() as folder:
                count = 0
                for file in files:
                    parts = file.filename.replace("\\", "/").split("/")
                    if not uploaded_folder and len(parts) > 1 and parts[0]:
                        uploaded_folder = parts[0]
                    filename = secure_filename(parts[-1])
                    if filename.lower().endswith(".pdf"):
                        count += 1
                        file.save(os.path.join(folder, f"{count}_{filename}"))
                if count == 0:
                    return render_template(
                        "index.html", folder_error=True
                    )
                resumes_data = process_resumes(folder)
                session["uploaded_folder"] = uploaded_folder
                session["resume_csv_path"] = os.path.join(os.getcwd(), "resume_data.csv")
            return render_template(
                "index.html",
                resumes=resumes_data,
                show_filters=True
            )

        elif "apply_filters" in request.form:
            if os.path.exists("resume_data.csv"):
                df = pd.read_csv("resume_data.csv").fillna("")
                resumes_data = df.to_dict(orient="records")
                filtered_data = resumes_data  # Start with all resumes

                min_cgpa = request.form.get("min_cgpa")
                min_10th = request.form.get("min_10th")
                min_12th = request.form.get("min_12th")
                skill_filter = request.form.get("skill_filter", "").strip().lower()

                experience_filter = request.form.get("experience_filter")
                if experience_filter:
                    try:
                        experience_filter = float(experience_filter)
                    except ValueError:
                        experience_filter = 0

                    filtered_data = [
                        resume for resume in filtered_data
                        if resume.get("Experience", 0) != "" and float(resume.get("Experience", 0)) >= experience_filter
                    ]

                print("Before filtering:", len(filtered_data))  # Debugging: Show initial count

                if min_cgpa:
                    min_cgpa = float(min_cgpa)
                    filtered_data = [resume for resume in filtered_data if resume["CGPA"] and float(resume["CGPA"]) >= min_cgpa]

                if min_10th:
                    min_10th = float(min_10th)
                    filtered_data = [resume for resume in filtered_data if resume["10th Marks"] and float(resume["10th Marks"]) >= min_10th]

                if min_12th:
                    min_12th = float(min_12th)
                    filtered_data = [resume for resume in filtered_data if resume["12th Marks"] and float(resume["12th Marks"]) >= min_12th]

                if skill_filter:
                    filtered_data = [resume for resume in filtered_data if skill_filter in resume["Skills"].lower()]

                print("After filtering:", len(filtered_data))  # Debugging: Show filtered count

                # Save filtered data to an Excel file
                df_filtered = pd.DataFrame(filtered_data)
                if not df_filtered.empty:
                    df_filtered.fillna("Not Found", inplace=True)
                    writer = pd.ExcelWriter("filtered_resume_data.xlsx", engine='xlsxwriter')
                    df_filtered.to_excel(writer, index=False)
                    worksheet = writer.sheets['Sheet1']
                    for i, col in enumerate(df_filtered.columns):
                        max_length = max(df_filtered[col].astype(str).map(len).max(), len(col)) + 2
                        worksheet.set_column(i, i, max_length)
                    writer.close()

                return render_template("index.html", resumes=resumes_data, filtered_resumes=filtered_data, show_filters=True, folder=folder)

    return render_template("index.html", resumes=resumes_data, filtered_resumes=[], show_filters=False, folder=None)



if __name__ == "__main__":
    app.run(debug=True)
