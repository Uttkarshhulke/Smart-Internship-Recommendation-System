# Smart Internship Recommendation System

## Overview

Finding the right internship can be difficult when there are hundreds of opportunities with different skill requirements. I built this project to simplify that process by recommending internships based on a user's technical skills.

The application allows users to create a profile, add their skills, receive personalized internship recommendations, and apply for internships through a simple web interface.

This project also helped me strengthen my understanding of Data Science, SQL, database design, and full-stack application development.

---

## Key Features

- User registration and profile management
- Skill-based internship recommendations
- Internship application system
- Match score calculation
- Skill gap analysis
- Admin dashboard
- Activity logging
- User profile management using MongoDB

---

## Technologies Used

### Programming
- Python

### Database
- MySQL
- MongoDB

### Libraries
- Streamlit
- Pandas
- Scikit-learn
- mysql-connector-python
- pymongo

---

## Database Concepts Implemented

- Database Normalization
- Primary & Foreign Keys
- One-to-Many & Many-to-Many Relationships
- SQL Joins
- Views
- Stored Procedures
- Functions
- Triggers
- Transactions
- Indexing

---

## Recommendation System

The recommendation system compares a user's skills with the skills required for available internships.

Using **CountVectorizer** and **Cosine Similarity**, it calculates a similarity score and recommends internships that best match the user's profile. It also highlights missing skills so users know what they should learn to improve future recommendations.

---

## Project Structure

```text
Smart-Internship-Recommendation-System
│
├── app.py
├── internship_db.sql
├── requirements.txt
├── README.md
├── .gitignore
└── screenshots
```

---

## Getting Started

### Clone the Repository

```bash
git clone https://github.com/yourusername/Smart-Internship-Recommendation-System.git
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Database Setup

- Import `internship_db.sql` into MySQL.
- Start the MongoDB server.
- Update your database credentials in `app.py`.

### Run the Project

```bash
streamlit run app.py
```

---

## What I Learned

Working on this project helped me gain practical experience in:

- SQL database design
- Database optimization
- MySQL and MongoDB integration
- Python development
- Building web applications with Streamlit
- Data processing using Pandas
- Recommendation systems using Scikit-learn
- Problem solving through real-world application development

---

## Future Improvements

Some features I plan to add in the future include:

- Resume upload and parsing
- Authentication system
- Email notifications
- Improved recommendation algorithm
- Cloud deployment
- Analytics dashboard
- Company portal

---

## Screenshots

*(Screenshots will be added soon.)*

---

## About Me

I'm a third-year B.E. student in **Artificial Intelligence & Data Science** with a strong interest in **Data Science, Data Analytics, and AI applications**. I'm currently learning Data Analytics and enjoy building projects that combine programming, databases, and machine learning to solve practical problems.

---

### Connect with Me

**Uttkarsh Hulke**

GitHub: https://github.com/Uttkarshhulke

LinkedIn: www.linkedin.com/in/uttkarsh-hulke-578274324