# SkillLink — Academia–Industry Collaboration Portal for Skill Mapping, Internships & Placement

**SkillLink** is a full-stack **Django 6.1** web platform designed to bridge **universities, students, faculty/placement cells, and corporate hiring partners** through transparent competency mapping.

Rather than functioning as a basic job board, SkillLink makes **1–5 skill proficiency mapping** the centerpiece of the ecosystem—powering real-time **Skill-Gap Radar diagnostics**, **automated candidate match scoring**, **internship and campus placement pipelines**, **resume skill extraction**, and **industry–academia collaboration** (MoUs, joint Capstone challenges, and curriculum co-design).

---

## Table of Contents

1. [System Architecture & Tech Stack](#system-architecture--tech-stack)
2. [Key Features by Stakeholder Role](#key-features-by-stakeholder-role)
3. [Skill-Matching Engine & Resume Extractor](#skill-matching-engine--resume-extractor)
4. [Database Schema Overview](#database-schema-overview)
5. [Complete Route & Page Reference](#complete-route--page-reference)
6. [UI/UX & Frontend Design System](#uiux--frontend-design-system)
7. [Project Structure](#project-structure)
8. [Quick Start & Local Setup](#quick-start--local-setup)
9. [Pre-Seeded Demo Accounts](#pre-seeded-demo-accounts)
10. [Verification & Testing](#verification--testing)

---

## System Architecture & Tech Stack

| Layer | Technology | Details |
|---|---|---|
| **Backend Framework** | Django 6.1.3 (Python 3) | Modular 4-app architecture (`core`, `skills`, `internships`, `collaboration`) |
| **Database** | SQLite3 (`db.sqlite3`) | Normalized relational schema with foreign keys, unique constraints & query optimization |
| **Frontend UI** | Bootstrap 5.3.3 + Custom CSS | 12-column responsive grid, mobile offcanvas sidebar drawers, light & dark modes |
| **Typography** | Google Fonts | `Plus Jakarta Sans` (headings & metric numerals) + `Inter` (body copy) |
| **Visualizations** | Chart.js | Interactive Competency Radar overlay, Skills-in-Demand bar chart, Placement analytics |
| **Client Interactivity** | Vanilla JavaScript (`theme.js`) | Zero-flicker dark mode, role workflow tabs, password visibility toggles, submitter-aware form spinners |

---

## Key Features by Stakeholder Role

### 1. Student Portal
- **Profile & Completion Tracker**: Academic details (`roll_number`, `department`, `graduation_year`, `cgpa`), resume/GitHub/LinkedIn links, and a live profile completion bar.
- **1–5 Skill Matrix & Verification Badges** (`/skills/my-skills/`): Rate skills from Level `1` (Beginner) to `5` (Expert), attach credential names and verification URLs, and display Faculty Verified badges.
- **Automated Resume & Bio Skill Extractor** (`/skills/resume-extractor/`): Paste resume bullets or project summaries to automatically detect taxonomy skills and bulk-import them into your profile.
- **Interactive Skill-Gap Radar Analyzer** (`/skills/gap-analysis/`): Compare your proficiency curve against any active internship or placement posting on a Chart.js Radar overlay with matched strengths and exact skill-gap deltas.
- **Opportunity Discovery & One-Click Apply** (`/internships/`): Search and filter internships, full-time placements, and research roles by keyword, type, and work mode (`Hybrid`, `Remote`, `On-Site`), see live compatibility percentages, and submit applications with duplicate-submission protection.
- **Application Tracker & Interview Links** (`/internships/my-applications/`): Monitor statuses (`Applied`, `Under Review`, `Shortlisted`, `Interview Scheduled`, `Offered`, `Not Selected`), view recruiter remarks, and join scheduled video interviews.

### 2. Company / Industry Recruiter Portal
- **Opportunity Publishing with Skill Benchmarks** (`/internships/post/`): Create internship, campus placement, or R&D drives with CGPA cutoffs, eligible degree streams, stipend/CTC, deadlines, and per-skill minimum proficiency requirements (`1–5`) + mandatory flags.
- **Ranked Candidate Pipeline** (`/internships/manage-applications/`): Filter applications by drive and status; candidates are automatically sorted by `-match_score` and `-applied_at`.
- **Evaluation & Interview Scheduling Modal**: Inspect candidate cover notes and resume/portfolio links, update hiring status, set interview date/time (`datetime-local`, stored timezone-aware), attach Google Meet/Zoom links, and record feedback notes.
- **Curriculum Co-Design & Joint Projects** (`/collaboration/`): Submit syllabus modernization recommendations to academic departments and propose sponsored Capstone projects, hackathons, or R&D challenges.

### 3. Faculty & Training & Placement Officer (TPO) Portal
- **TPO Governance Dashboard** (`/dashboard/`): Cohort placement rate KPIs, **Department Skill Readiness Heatmap** (`CSE`, `IT`, `ECE` average proficiencies across top demanded skills), pending drive moderation (Approve/Reject), and **Skill Verification Queue**.
- **Faculty Skill Verification** (`/skills/verify-skill/<pk>/`): Verify student skill claims and credentials directly from the dashboard queue.
- **Board of Studies (BoS) Review** (`/collaboration/`): Evaluate corporate curriculum advisories (`Accepted`, `Under Evaluation`, `Declined`) and record official BoS minutes.
- **Accreditation Analytics & Reporting** (`/analytics/`): Department-wise placement bar charts, Market Demand vs. Student Proficiency comparison charts, Active Corporate MoUs tracker (NAAC/NBA compliant), printable PDF view, and one-click CSV export (`/analytics/export-csv/`).

### 4. Institution Administrator
- Full administrative governance and data moderation via Django Admin (`/admin/`).
- Public sign-up (`/register/`) is restricted strictly to `Student` and `Industry Recruiter / Partner` accounts; `Faculty / TPO` and `Admin` roles cannot be created through public registration.

---

## Skill-Matching Engine & Resume Extractor

### Transparent Competency Match Formula
Implemented in `Opportunity.calculate_student_match(student_profile)` (`internships/models.py`):

1. Fetches all `OpportunitySkillRequirement` entries for the target opportunity.
2. If an opportunity defines zero skill requirements, it safely returns `100%` without dividing by zero.
3. For each required skill, the student's credit is capped at the role's required proficiency (`min(student_level, required_level)`) so excelling in one skill does not mask a deficit in another:

$$\text{Match Score (\%)} = \min\left(\left\lfloor \frac{\sum \min(\text{Student Level},\, \text{Required Level})}{\sum \text{Required Level}} \times 100 \right\rfloor,\, 100\right)$$

4. Returns the overall percentage along with categorized `matching_skills` and `missing_skills` (including exact level differences) used in recommendations, opportunity detail tables, and Radar charts.

### Regex Resume Skill Extractor
Implemented in `extract_skills_from_resume` (`skills/views.py`):
- Scans pasted text using case-insensitive word-boundary regex (`\b<skill>\b`) across all catalog skills, plus shorthand alias detection (e.g., `k8s` → Kubernetes, `ml` → Machine Learning).
- Highlights skills already present on the student's profile vs. newly detected competencies for one-click bulk mapping.

---

## Database Schema Overview

```
User (Django Auth)
 └── 1:1 ──▶ UserProfile (role: STUDENT | RECRUITER | FACULTY_TPO | ADMIN)
                │
                ├──▶ StudentSkill (proficiency 1–5, certificate, is_verified, verified_by)
                │       └── FK ──▶ Skill ──▶ SkillCategory
                │
                ├──▶ Opportunity (type, work_mode, min_cgpa, stipend_salary, status)
                │       ├──▶ OpportunitySkillRequirement (min_proficiency 1–5, is_mandatory)
                │       └──▶ Application (unique(opportunity, student), match_score, status, interview_date/link)
                │
                ├──▶ CollaborationProject (CAPSTONE | INDUSTRY_RND | HACKATHON | CONSULTANCY)
                └──▶ CurriculumFeedback (course_name, observed_industry_gap, proposed_technologies, status)

IndustryMoU (company_name, contact_person, signing_date, valid_upto, focus_areas, is_active)
```

---

## Complete Route & Page Reference

### Public Pages
| Route | Description |
|---|---|
| `/` | Internship & trending jobs hero with live search bar, quick filters, Trending Openings card, live DB stats, featured drives & projects, role-tabbed How It Works, Skills in Demand Chart.js graph, Events schedule, FAQ & CTA |
| `/internships/` | Searchable & filterable Opportunities Directory (type, work mode, keyword, live student match badges) |
| `/internships/<pk>/` | Opportunity Details, eligibility specs, competency comparison table, and application submission |
| `/skills/` | Standardized Technical & Soft Skill Taxonomy with domain grouping and demand indices |
| `/collaboration/` | Academia–Industry Collaboration Hub (Corporate MoUs, Joint Challenges, BoS Syllabus Advisory) |
| `/about/` | Portal mission, role overview, and skill-matching formula explanation |
| `/events/` | Filterable Workshops, Hackathons, Guest Lectures & Campus Drives |
| `/resources/` | Student/Recruiter/TPO guides and 1–5 Competency Proficiency Rubric |
| `/contact/` | Inquiry submission form & Placement Office contact information |
| `/privacy/` & `/terms/` | Student data consent, sharing controls & portal governance terms |
| `404` | Custom branded error handler (`templates/404.html`) |

### Authenticated & Role-Protected Routes
| Route | Role Access | Purpose |
|---|---|---|
| `/login/`, `/register/`, `/logout/` | Public / Auth | Login (with 1-click demo accounts), Student/Recruiter signup, Logout |
| `/dashboard/` | All Logged-In | Auto-routes to Student, Recruiter, or TPO/Faculty dashboard with sidebar drawer, pending actions & notifications |
| `/profile/` | All Logged-In | Role-specific academic, corporate, or institutional profile editor |
| `/skills/my-skills/`, `/skills/add-skill/`, `/skills/delete-skill/<pk>/` | Student | Manage self-rated skills and certifications |
| `/skills/gap-analysis/`, `/skills/gap-analysis/<opp_id>/` | Logged-In | Interactive Chart.js Radar skill-gap diagnostic |
| `/skills/resume-extractor/` | Student | Extract and bulk-add skills from resume/bio text |
| `/internships/<pk>/apply/`, `/internships/my-applications/` | Student | Apply to approved drives and track interviews/offers |
| `/internships/post/` | Recruiter / TPO | Publish new opportunities with skill benchmarks |
| `/internships/manage-applications/`, `/internships/application/<pk>/update/` | Recruiter / TPO | Review ranked applicants, schedule interviews, extend offers |
| `/internships/<pk>/tpo-action/` | Faculty / TPO | Approve or close corporate postings |
| `/skills/verify-skill/<pk>/` | Faculty / TPO | Verify student skill entries |
| `/collaboration/propose-project/` | Recruiter / Faculty / TPO | Propose joint Capstone or R&D challenges |
| `/collaboration/curriculum-feedback/`, `/collaboration/curriculum-feedback/<pk>/update/` | Recruiter (Submit) / TPO (Review) | Submit and review Board of Studies syllabus feedback |
| `/analytics/`, `/analytics/export-csv/` | Logged-In / TPO (CSV) | NAAC/NBA placement analytics charts & CSV report export |

---

## UI/UX & Frontend Design System

- **Palette**: Navy (`#0F2A4A`), Blue (`#2563EB`), Teal (`#0F766E`), Light Canvas (`#F8FAFC`), Slate Ink (`#0F172A`).
- **Light & Dark Theme Support**:
  - Toggleable via the navbar theme button (`#themeToggleBtn` / `#themeToggleBtnMobile`) and persisted in `localStorage`.
  - Pre-paint `<head>` script eliminates flash of unstyled/wrong theme on load.
  - Syncs custom CSS variables (`data-theme="dark"`) with Bootstrap 5.3 native dark tokens (`data-bs-theme="dark"`) and dynamically updates Chart.js axes/legends via `skilllink-theme-changed`.
- **Responsive Mobile-First Layout**:
  - Role dashboards use a reusable sidebar (`templates/partials/dashboard_sidebar.html`) that converts into a slide-out Bootstrap Offcanvas drawer on mobile/tablet screens.
  - Accessible focus-visible indicators, `prefers-reduced-motion` support, and form validation alerts.
- **Smart Form UX**:
  - Automatic password visibility toggles, role-adaptive registration fields, and `e.submitter`-aware `POST` loading indicators that preserve named submit buttons and restore cleanly on back navigation.

---

## Project Structure

```text
InternshipWeb/
├── manage.py
├── run.sh                              # Migrates & starts server on port 8080
├── requirements.txt                    # Python dependencies
├── db.sqlite3                          # Pre-seeded SQLite database
├── SKILLLINK_FULL_DOCUMENTATION.txt    # Detailed plain-text reference guide
├── portal_project/
│   ├── settings.py                     # Project configuration & context processors
│   ├── urls.py                         # Root router + custom handler404
│   ├── asgi.py / wsgi.py
├── core/                               # Auth, UserProfile, public pages, dashboards, analytics
├── skills/                             # Taxonomy, StudentSkill, Radar gap analyzer, Resume extractor
├── internships/                        # Opportunity, match calculator, Application pipeline
├── collaboration/                      # Joint projects, Curriculum feedback, MoUs
├── static/
│   ├── css/theme.css                   # Design tokens, dark mode, components & responsive rules
│   └── js/theme.js                     # Theme switcher, tabs, counters, password & form UX
└── templates/
    ├── base.html                       # Master layout with sticky navbar & footer
    ├── 404.html                        # Custom 404 page
    ├── partials/dashboard_sidebar.html # Responsive role sidebar & notifications drawer
    ├── core/                           # Home, About, Events, Resources, Contact, Legal, Auth, Dashboards
    ├── skills/                         # Catalog, My Skills, Gap Analysis, Resume Extractor
    ├── internships/                    # Opportunity List, Detail, Post, My Applications, Manage
    └── collaboration/                  # Collaboration Hub, Propose Project, Curriculum Feedback
```

---

## Quick Start & Local Setup

### 1. Clone the Repository
```bash
git clone https://github.com/Ishaank06/InternshipWeb.git
cd InternshipWeb
```

### 2. Create a Virtual Environment & Install Dependencies
```bash
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run Migrations & Start the Server
Using the helper script (runs migrations and starts on port `8080`):
```bash
chmod +x run.sh
./run.sh
```
Or via standard Django CLI:
```bash
python3 manage.py migrate
python3 manage.py runserver 0.0.0.0:8080
```
Open **http://localhost:8080/** in your browser.

---

## Pre-Seeded Demo Accounts

You can sign in instantly with the **1-Click Demo Access** buttons on `/` and `/login/`, or enter credentials manually:

| Role | Username | Password | Capabilities |
|---|---|---|---|
| **Student (Full-Stack)** | `student_rohan` | `student123` | Skill mapping, gap radar, resume extractor, applications |
| **Student (Cloud/DevOps)** | `student_priya` | `student123` | Cloud/Kubernetes skill profile & match diagnostics |
| **Corporate Recruiter** | `google_recruiter` | `pass123` | Post drives, rank candidates, schedule interviews |
| **Corporate Recruiter** | `microsoft_recruiter` | `pass123` | Manage corporate postings & syllabus advisory |
| **TPO Head / Faculty** | `prof_sharma` | `tpo123` | Approve drives, verify skills, heatmap & CSV analytics |
| **Portal Administrator** | `admin` | `admin123` | Full Django Admin access (`/admin/`) |

---

## Verification & Testing

Run Django system checks and automated unit tests:
```bash
python3 manage.py check
python3 manage.py test
```

Included automated tests (`core/tests.py`) cover:
- Home page rendering and HTTP `200` verification (`test_home_page`).
- Weighted/capped skill match percentage, matching skills, and gap skill calculation (`test_skill_match_calculation`).
- Authenticated student application submission and match score persistence (`test_application_flow`).
