
# Smart-HR-Resume-Screening-System

## Overview

**Smart HR Resume Screening System** is a web-based application designed to assist recruiters in analyzing resumes, identifying relevant candidate information, and simplifying the initial recruitment screening process.

The application provides an organized platform where resumes can be processed and analyzed to extract useful candidate information, highlight important details, and generate insights that can support recruiter evaluation.

The main objective of this project is to reduce manual effort during initial resume screening and provide recruiters with a structured approach to reviewing candidate profiles.

## Features

### Resume Processing

* Upload and process candidate resumes.
* Extract relevant information from resume content.
* Organize candidate information for easier evaluation.
* Process resume data for further analysis.

### Resume Analysis

* Analyze resume content automatically.
* Identify relevant skills and qualifications.
* Highlight important information within resumes.
* Generate useful insights from candidate data.
* Assist recruiters during the initial screening process.

### Candidate Insights

* View analyzed candidate information.
* Highlight relevant resume content.
* Generate structured candidate insights.
* Support efficient candidate evaluation.

### User Authentication

* User login functionality.
* Forgot password functionality.
* OTP-based verification.
* Password reset functionality.
* Controlled access to application features.

### Help and Support

* Dedicated Help page for application guidance.
* Contact page for user queries.
* About page containing information about the platform.

## Tech Stack

* **Python** — Backend programming
* **Flask** — Web application framework
* **HTML** — Web page structure
* **CSS** — Application styling
* **JavaScript** — Frontend functionality
* **CSV** — Resume data storage and processing
* **Microsoft Excel** — Structured resume data storage and analysis

## Project Structure

```text
Smart-HR-Resume-Screening-System/
│
├── arp.py                         # Python application module
├── prp.py                         # Python application module
│
├── Templates/                     # HTML templates
│   ├── index.html                 # Main application page
│   ├── login.html                 # User login page
│   ├── uploaded.html              # Resume upload/result page
│   ├── highlight.html             # Highlighted resume information
│   ├── insights.html              # Candidate insights page
│   ├── forgot_password.html       # Password recovery page
│   ├── verify_otp.html             # OTP verification page
│   ├── reset_password.html        # Password reset page
│   ├── about.html                 # About the application
│   ├── help.html                  # Help and guidance page
│   └── contact.html               # Contact page
│
├── filtered_resume_data.xlsx      # Processed resume data
├── resume_data.csv                # Resume data in CSV format
├── resume_data.xlsx               # Resume data in Excel format
└── README.md                      # Project documentation
```

## Installation & Setup

1. **Clone the repository:**

```bash
git clone https://github.com/dishamehtani/Smart-HR-Resume-Screening-System.git
cd Smart-HR-Resume-Screening-System
```

2. **Create a virtual environment:**

```bash
python -m venv venv
```

3. **Activate the virtual environment:**

**Windows:**

```bash
venv\Scripts\activate
```

**macOS/Linux:**

```bash
source venv/bin/activate
```

4. **Install the required dependencies:**

```bash
pip install -r requirements.txt
```

5. **Run the application:**

```bash
python <main-file>.py
```

Replace `<main-file>` with the main application file (`arp.py` or `prp.py`).

6. **Open the application in your browser:**

```text
http://127.0.0.1:5000/
```

## Demo Login Credentials

Use the following credentials to log in and explore the application:

| Field | Credentials |
| ----- | ----------- |
| Username | `admin` |
| Password | `disha123` |

These credentials are provided for demonstration and testing purposes only.

## How It Works

1. The user logs into the application.
2. A candidate resume is uploaded for processing.
3. The application extracts and analyzes relevant resume information.
4. Important candidate details and skills are identified.
5. Relevant information can be viewed through the **Highlight Page**.
6. Candidate-related analysis is presented through the **Insights Page**.
7. The generated information assists the recruiter during initial candidate evaluation.

## Application Pages

| Page                   | Description                                |
| ---------------------- | ------------------------------------------ |
| `index.html`           | Main application interface                 |
| `login.html`           | Handles user login                         |
| `uploaded.html`        | Handles uploaded resume information        |
| `highlight.html`       | Displays highlighted resume information    |
| `insights.html`        | Displays candidate analysis and insights   |
| `forgot_password.html` | Handles password recovery requests         |
| `verify_otp.html`      | Handles OTP verification                   |
| `reset_password.html`  | Allows users to reset their password       |
| `about.html`           | Provides information about the application |
| `help.html`            | Provides application guidance and help     |
| `contact.html`         | Provides the contact interface             |

## Application Workflow

```text
Login
    ↓
Resume Upload
    ↓
Resume Processing
    ↓
Candidate Information Extraction
    ↓
Resume Analysis
    ↓
Highlight Relevant Information
    ↓
Generate Candidate Insights
    ↓
Recruiter Evaluation
```

## Use Cases

* Automating the initial resume screening process.
* Processing and organizing candidate resume information.
* Identifying relevant candidate skills and qualifications.
* Highlighting important information from resumes.
* Generating candidate insights for recruiter evaluation.
* Reducing repetitive manual effort during resume screening.
* Demonstrating the use of automated analysis in recruitment.

## Future Enhancements

* Advanced candidate ranking and scoring.
* Job description and resume matching.
* Improved skill identification and analysis.
* Multiple resume comparison.
* Recruiter dashboard for candidate management.
* Database integration for candidate records.
* Advanced AI-based candidate recommendations.
* Role-based user authentication.
* Improved analytics and visualization.
* Cloud deployment for broader accessibility.

## Contribution

Feel free to fork the repository, submit issues, or contribute through pull requests.

## Disclaimer

This project is developed for **educational purposes**. The generated candidate analysis is intended to assist with initial resume screening and should not be used as the sole basis for recruitment or hiring decisions.
