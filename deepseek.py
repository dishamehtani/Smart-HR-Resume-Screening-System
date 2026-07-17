import os
import re
import pandas as pd
from flask import Flask, render_template, request, flash, redirect, url_for, session
from PyPDF2 import PdfReader
import spacy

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
    stop_keywords = ["Projects", "Internships", "Awards", "Scholarships", "Extra Curricular Activities", "ASSESSMENTS"]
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
            folder = request.form.get("folder_path")

            # Check if the folder exists
            if not folder or not os.path.isdir(folder):
                return render_template("index.html", folder_error=True)
            else:
                resumes_data = process_resumes(folder)
                show_filters = True  # ✅ Enables the filter section
                return render_template("index.html", resumes=resumes_data, show_filters=show_filters, folder=folder)

        elif "apply_filters" in request.form:
            folder = request.form.get("folder")
            if folder and os.path.isdir(folder):
                resumes_data = process_resumes(folder)
                filtered_data = resumes_data  # Start with all resumes

                min_cgpa = request.form.get("min_cgpa")
                min_10th = request.form.get("min_10th")
                min_12th = request.form.get("min_12th")
                skill_filter = request.form.get("skill_filter", "").strip().lower()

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
