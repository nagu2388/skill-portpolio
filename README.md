# SkillTrust - Connecting Rural Workers with Local Jobs

SkillTrust is a web application that helps rural workers (plumbers, masons, electricians, solar technicians, etc.) create digital profiles and connect with local businesses for job opportunities.

## Features

- **Worker Profiles**: Create comprehensive profiles with skills, location, and experience
- **Business Accounts**: Post jobs and find skilled workers
- **Skill-Based Search**: Find workers by specific skills and location
- **Rating System**: Build reputation through business ratings and reviews
- **Job Management**: Post, apply, and track job opportunities
- **Dashboard**: Personalized dashboards for both workers and businesses

## Technology Stack

- **Backend**: Flask (Python)
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Custom CSS with responsive design

## Installation and Setup

### Prerequisites

- Python 3.7 or higher
- pip (Python package manager)

### Installation Steps

1. **Clone or download the project** to your local directory

2. **Navigate to the project directory**:
   ```bash
   cd skill_port
   ```

3. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # On Windows:
   venv\Scripts\activate
   
   # On macOS/Linux:
   source venv/bin/activate
   ```

4. **Install the required packages**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the application**:
   ```bash
   python app.py
   ```

6. **Open your web browser** and go to:
   ```
   http://localhost:5000
   ```

## Usage Guide

### For Workers

1. **Register**: Click "Register as Worker" and fill in your details
2. **Create Profile**: Add your skills, experience, and location
3. **Browse Jobs**: Look for available job opportunities
4. **Apply**: Submit applications for jobs that match your skills
5. **Get Rated**: Build your reputation through successful jobs

### For Businesses

1. **Register**: Click "Register as Business" and create your account
2. **Post Jobs**: Create job postings with specific skill requirements
3. **Search Workers**: Find skilled workers by location and expertise
4. **Review Applications**: Evaluate worker profiles and applications
5. **Hire and Rate**: Complete jobs and provide ratings to help workers build reputation

## Database Schema

The application uses SQLite with the following main tables:

- **workers**: Worker profiles and information
- **businesses**: Business accounts
- **skills**: Available skill categories
- **worker_skills**: Junction table for worker-skill relationships
- **jobs**: Job postings by businesses
- **job_applications**: Worker applications for jobs
- **ratings**: Business ratings for workers

## Default Skills

The system comes pre-loaded with these skill categories:
- Plumbing
- Masonry
- Electrical Work
- Solar Installation
- Carpentry
- Painting
- Welding
- General Labor

## File Structure

```
skill_port/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── skilltrust.db         # SQLite database (created automatically)
├── static/
│   └── css/
│       └── style.css     # Application styles
└── templates/
    ├── base.html         # Base template
    ├── index.html        # Home page
    ├── login.html        # Login page
    ├── register_worker.html    # Worker registration
    ├── register_business.html  # Business registration
    ├── worker_dashboard.html   # Worker dashboard
    ├── business_dashboard.html # Business dashboard
    ├── search_workers.html     # Worker search
    ├── search_results.html     # Search results
    ├── post_job.html          # Job posting
    └── rate_worker.html       # Worker rating
```

## Development Notes

- The application uses SQLite for simplicity and portability
- Passwords are stored in plain text for demo purposes (use hashing in production)
- The database is automatically initialized on first run
- The app runs on `http://localhost:5000` by default

## Security Considerations

For production deployment, consider:

1. **Password Hashing**: Use bcrypt or similar for password storage
2. **Session Security**: Implement secure session management
3. **Input Validation**: Add server-side validation for all inputs
4. **CSRF Protection**: Implement CSRF tokens
5. **HTTPS**: Use SSL/TLS for secure connections
6. **Database Security**: Use proper database permissions

## Contributing

Feel free to contribute improvements, bug fixes, or new features to the SkillTrust platform.

## License

This project is provided as-is for educational and demonstration purposes.
