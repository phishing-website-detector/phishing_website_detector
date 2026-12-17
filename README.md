# Phishing Website Detector

## About the Project
Phishing Website Detector is a web-based application developed using Python and Streamlit. It helps users identify potentially unsafe or phishing websites by analyzing different characteristics of a given URL.

The main purpose of this project is to make users more aware of suspicious links and help them avoid fraudulent websites.

## Features
- **URL Detection:** Enter a website URL to check whether it is potentially safe or suspicious.
- **Bulk URL Checking:** Upload a CSV file to analyze multiple URLs.
- **URL Feature Extraction:** Extracts different URL-related features for analysis.
- **Detection History:** Keeps a record of previously checked URLs during app usage.
- **Simple Interface:** Easy-to-use interface built with Streamlit.

## Technologies Used
- Python
- Streamlit
- Pandas
- Scikit-learn
- Joblib
- TLDExtract

## Project Structure
```text
phishing_website_detector/
│
├── app.py
├── features.py
├── requirements.txt
├── .gitignore
├── README.md
└── .streamlit/
    └── config.toml
```

## Installation and Setup

1. Clone the repository:

```bash
git clone https://github.com/phishing-website-detector/phishing_website_detector.git
```

2. Open the project folder:

```bash
cd phishing_
