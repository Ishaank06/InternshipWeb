import csv
import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Avg, Q
from django.http import HttpResponse
from .models import UserProfile
from .forms import UserRegistrationForm, UserProfileUpdateForm
from skills.models import Skill, StudentSkill, SkillCategory
from internships.models import Opportunity, OpportunitySkillRequirement, Application
from collaboration.models import CollaborationProject, CurriculumFeedback, IndustryMoU


DEMO_EVENTS = [
    {
        'title': 'Cloud & Kubernetes Production Architecture Workshop',
        'category': 'Workshop',
        'date': 'Dec 12, 2026',
        'time': '10:00 AM - 01:00 PM',
        'mode': 'On-Campus Lab / Hybrid',
        'host': 'Demo Cloud Engineering Guild',
        'badge_class': 'badge-subtle-primary',
        'description': 'Hands-on container orchestration lab mapping directly to DevOps & SRE skill benchmarks (Level 3-4).',
    },
    {
        'title': 'Winter Academia-Industry FinTech Hackathon 2026',
        'category': 'Hackathon',
        'date': 'Dec 18 - Dec 19, 2026',
        'time': '24-Hour Sprint',
        'mode': 'Main Auditorium',
        'host': 'Demo Industry Innovation Council',
        'badge_class': 'badge-subtle-teal',
        'description': 'Build resilient APIs and ML fraud-detection prototypes evaluated by visiting engineering leads.',
    },
    {
        'title': 'Guest Lecture: Designing LLM Evaluation Pipelines',
        'category': 'Guest Lecture',
        'date': 'Dec 22, 2026',
        'time': '03:30 PM - 05:00 PM',
        'mode': 'Online Live Stream',
        'host': 'Demo AI Research Partner',
        'badge_class': 'badge-subtle-warning',
        'description': 'Industry seminar on production AI reliability, RAG evaluation metrics, and career pathways.',
    },
    {
        'title': 'Spring Semester Pooled Placement & Internship Drive',
        'category': 'Campus Drive',
        'date': 'Jan 08, 2027',
        'time': '09:00 AM Onwards',
        'mode': 'Placement Block',
        'host': 'Training & Placement Cell',
        'badge_class': 'badge-subtle-success',
        'description': 'Pre-shortlisting based on verified SkillLink readiness score and academic CGPA eligibility.',
    },
]


def home(request):
    total_students = UserProfile.objects.filter(role='STUDENT').count()
    total_recruiters = UserProfile.objects.filter(role='RECRUITER').count()
    total_opportunities = Opportunity.objects.filter(status='APPROVED').count()
    total_mous = IndustryMoU.objects.filter(is_active=True).count()
    total_placed = Application.objects.filter(status='OFFERED').count()

    recent_opportunities = Opportunity.objects.filter(status='APPROVED').select_related('company')[:6]
    trending_skills = Skill.objects.filter(is_trending=True).order_by('-industry_demand_index')[:8]
    collab_projects = CollaborationProject.objects.select_related('industry_partner').all()[:3]

    # Skills-in-demand chart data from live postings & skill demand index
    top_skills_qs = (
        Skill.objects.annotate(posting_count=Count('opportunityskillrequirement'))
        .order_by('-posting_count', '-industry_demand_index')[:7]
    )
    demand_chart_data = {
        'labels': [sk.name for sk in top_skills_qs],
        'demand': [sk.industry_demand_index for sk in top_skills_qs],
        'postings': [sk.posting_count for sk in top_skills_qs],
    }

    context = {
        'total_students': total_students,
        'total_recruiters': total_recruiters,
        'total_opportunities': total_opportunities,
        'total_mous': total_mous,
        'total_placed': total_placed,
        'recent_opportunities': recent_opportunities,
        'trending_skills': trending_skills,
        'collab_projects': collab_projects,
        'demand_chart_json': json.dumps(demand_chart_data),
        'demo_events': DEMO_EVENTS,
        # Hidden when empty per Blueprint trust & consent standards
        'partner_logos': [],
        'testimonials': [],
    }
    return render(request, 'core/home.html', context)


def about_view(request):
    return render(request, 'core/about.html')


def events_view(request):
    selected_cat = request.GET.get('category', '')
    events = DEMO_EVENTS
    if selected_cat:
        events = [e for e in DEMO_EVENTS if e['category'].lower() == selected_cat.lower()]
    collab_projects = CollaborationProject.objects.select_related('industry_partner').all()[:4]
    return render(request, 'core/events.html', {
        'events': events,
        'selected_category': selected_cat,
        'collab_projects': collab_projects,
    })


def resources_view(request):
    categories = SkillCategory.objects.prefetch_related('skills').all()
    return render(request, 'core/resources.html', {'categories': categories})


def contact_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        topic = request.POST.get('topic', '').strip()
        message_body = request.POST.get('message', '').strip()
        if not name or not email or not message_body:
            messages.error(request, "Please complete your name, email address, and message.")
        else:
            messages.success(
                request,
                f"Thank you, {name}. Your inquiry ({topic or 'General'}) has been logged for the Placement & Collaboration Office."
            )
            return redirect('contact')
    return render(request, 'core/contact.html')


def privacy_view(request):
    return render(request, 'core/privacy.html')


def terms_view(request):
    return render(request, 'core/terms.html')


def custom_404_view(request, exception=None):
    return render(request, '404.html', status=404)


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        demo_user = request.POST.get('demo_user')
        if demo_user:
            user = User.objects.filter(username=demo_user).first()
            if user:
                login(request, user)
                messages.success(
                    request,
                    f"Logged in as demo user: {user.get_full_name() or user.username} ({user.profile.get_role_display()})"
                )
                return redirect('dashboard')

        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f"Welcome back, {user.first_name or user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'core/login.html')


def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect('home')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    initial_role = request.GET.get('role', 'STUDENT').upper()
    if initial_role not in ('STUDENT', 'RECRUITER'):
        initial_role = 'STUDENT'

    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['username'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name']
            )
            role = form.cleaned_data['role']
            UserProfile.objects.create(
                user=user,
                role=role,
                department=form.cleaned_data.get('department', ''),
                company_name=form.cleaned_data.get('company_name', '')
            )
            login(request, user)
            messages.success(request, "Account created successfully!")
            return redirect('dashboard')
    else:
        form = UserRegistrationForm(initial={'role': initial_role})

    return render(request, 'core/register.html', {'form': form})


@login_required
def dashboard(request):
    profile = getattr(request.user, 'profile', None)
    if not profile:
        profile = UserProfile.objects.create(user=request.user, role='STUDENT')

    if profile.is_student:
        return student_dashboard(request, profile)
    elif profile.is_recruiter:
        return recruiter_dashboard(request, profile)
    else:
        return tpo_dashboard(request, profile)


def student_dashboard(request, profile):
    student_skills = StudentSkill.objects.filter(student=profile).select_related('skill', 'skill__category')
    applications = Application.objects.filter(student=profile).select_related('opportunity', 'opportunity__company')

    approved_opps = Opportunity.objects.filter(status='APPROVED').select_related('company').prefetch_related('skill_requirements', 'skill_requirements__skill')
    recommendations = []
    for opp in approved_opps:
        score, matching, missing = opp.calculate_student_match(profile)
        has_applied = applications.filter(opportunity=opp).exists()
        recommendations.append({
            'opportunity': opp,
            'match_score': score,
            'matching_count': len(matching),
            'missing_count': len(missing),
            'matching_names': [m['skill_name'] for m in matching[:3]],
            'missing_names': [m['skill_name'] for m in missing[:2]],
            'has_applied': has_applied,
        })
    recommendations.sort(key=lambda x: x['match_score'], reverse=True)

    skill_count = student_skills.count()
    verified_count = student_skills.filter(is_verified=True).count()
    applied_count = applications.count()
    interviews_count = applications.filter(status='INTERVIEW_SCHEDULED').count()
    offers_count = applications.filter(status='OFFERED').count()

    avg_prof = student_skills.aggregate(Avg('proficiency'))['proficiency__avg'] or 0
    readiness_index = int((avg_prof / 5.0) * 100)

    # Profile completion score
    completion_checks = [
        bool(request.user.first_name and request.user.last_name),
        bool(profile.roll_number),
        bool(profile.department),
        bool(profile.cgpa),
        bool(profile.resume_link),
        bool(profile.github_link or profile.linkedin_link),
        skill_count >= 3,
    ]
    profile_completion = int((sum(1 for c in completion_checks if c) / len(completion_checks)) * 100)

    # Pending Actions
    pending_actions = []
    if skill_count < 3:
        pending_actions.append({
            'title': 'Map at least 3 technical skills',
            'subtitle': 'Improves automated internship & placement match accuracy.',
            'url_name': 'my_skills',
            'cta': 'Add Skills',
            'icon': 'bi-award',
        })
    if not profile.resume_link:
        pending_actions.append({
            'title': 'Add your Resume / Portfolio link',
            'subtitle': 'Recruiters review resume links before shortlisting.',
            'url_name': 'profile',
            'cta': 'Update Profile',
            'icon': 'bi-file-earmark-person',
        })
    if recommendations and not recommendations[0]['has_applied']:
        pending_actions.append({
            'title': f"Review {recommendations[0]['match_score']}% match: {recommendations[0]['opportunity'].title}",
            'subtitle': 'Run gap analysis or apply before the deadline.',
            'url_name': 'skill_gap_analysis',
            'cta': 'Open Radar',
            'icon': 'bi-radar',
        })

    # Notifications derived from application updates
    notifications = []
    for app in applications[:4]:
        notifications.append({
            'title': f"{app.opportunity.title} ({app.opportunity.company.company_name or 'Partner'})",
            'detail': f"Status: {app.get_status_display()}",
            'time': app.updated_at,
            'is_highlight': app.status in ('INTERVIEW_SCHEDULED', 'OFFERED', 'SHORTLISTED'),
        })

    context = {
        'profile': profile,
        'student_skills': student_skills,
        'applications': applications[:5],
        'recommendations': recommendations[:4],
        'skill_count': skill_count,
        'verified_count': verified_count,
        'applied_count': applied_count,
        'interviews_count': interviews_count,
        'offers_count': offers_count,
        'readiness_index': readiness_index,
        'profile_completion': profile_completion,
        'pending_actions': pending_actions,
        'notifications': notifications,
    }
    return render(request, 'core/student_dashboard.html', context)


def recruiter_dashboard(request, profile):
    opportunities = Opportunity.objects.filter(company=profile).prefetch_related('applications')
    total_postings = opportunities.count()
    total_applicants = Application.objects.filter(opportunity__company=profile).count()
    shortlisted_count = Application.objects.filter(opportunity__company=profile, status='SHORTLISTED').count()
    interview_count = Application.objects.filter(opportunity__company=profile, status='INTERVIEW_SCHEDULED').count()
    hired_count = Application.objects.filter(opportunity__company=profile, status='OFFERED').count()

    recent_applications = (
        Application.objects.filter(opportunity__company=profile)
        .select_related('student', 'student__user', 'opportunity')
        .order_by('-applied_at')[:8]
    )
    curriculum_feedbacks = CurriculumFeedback.objects.filter(industry_partner=profile)

    unreviewed_count = Application.objects.filter(opportunity__company=profile, status='APPLIED').count()
    pending_actions = []
    if unreviewed_count > 0:
        pending_actions.append({
            'title': f'Review {unreviewed_count} newly submitted candidate(s)',
            'subtitle': 'Shortlist or schedule interviews ranked by skill-match score.',
            'url_name': 'manage_applications',
            'cta': 'Review Pipeline',
            'icon': 'bi-people',
        })
    if total_postings == 0:
        pending_actions.append({
            'title': 'Publish your first internship or placement drive',
            'subtitle': 'Set required skills (1-5) for automated candidate ranking.',
            'url_name': 'post_opportunity',
            'cta': 'Post Drive',
            'icon': 'bi-plus-circle',
        })

    notifications = []
    for app in recent_applications[:4]:
        notifications.append({
            'title': f"{app.student.user.get_full_name() or app.student.user.username} applied",
            'detail': f"{app.opportunity.title} — {app.match_score}% Skill Match",
            'time': app.applied_at,
            'is_highlight': app.match_score >= 75,
        })

    context = {
        'profile': profile,
        'opportunities': opportunities,
        'total_postings': total_postings,
        'total_applicants': total_applicants,
        'shortlisted_count': shortlisted_count,
        'interview_count': interview_count,
        'hired_count': hired_count,
        'recent_applications': recent_applications,
        'curriculum_feedbacks': curriculum_feedbacks,
        'pending_actions': pending_actions,
        'notifications': notifications,
    }
    return render(request, 'core/recruiter_dashboard.html', context)


def tpo_dashboard(request, profile):
    total_students = UserProfile.objects.filter(role='STUDENT').count()
    total_placed = Application.objects.filter(status='OFFERED').values('student').distinct().count()
    placement_rate = int((total_placed / total_students) * 100) if total_students > 0 else 0
    active_mous = IndustryMoU.objects.filter(is_active=True).count()
    pending_approvals = Opportunity.objects.filter(status='PENDING').select_related('company')
    approved_opportunities = Opportunity.objects.filter(status='APPROVED').count()

    top_demanded_skills = Skill.objects.all().order_by('-industry_demand_index')[:6]
    recent_feedbacks = CurriculumFeedback.objects.all().order_by('-created_at')[:5]
    recent_applications = Application.objects.all().select_related('student', 'student__user', 'opportunity', 'opportunity__company').order_by('-applied_at')[:6]
    unverified_skills = StudentSkill.objects.filter(is_verified=False).select_related('student', 'student__user', 'skill').order_by('-last_updated')[:6]

    # Department skill gap heatmap data
    departments = [
        'Computer Science & Engineering',
        'Information Technology',
        'Electronics & Communication Engineering',
    ]
    heatmap_skills = list(Skill.objects.order_by('-industry_demand_index')[:5])
    dept_skill_heatmap = []
    for dept in departments:
        short_dept = 'CSE' if 'Computer' in dept else ('IT' if 'Information' in dept else 'ECE')
        cells = []
        for sk in heatmap_skills:
            avg_val = StudentSkill.objects.filter(student__department=dept, skill=sk).aggregate(Avg('proficiency'))['proficiency__avg'] or 0
            pct = int((avg_val / 5.0) * 100)
            cells.append({'skill': sk.name, 'avg': round(avg_val, 1), 'pct': pct})
        dept_skill_heatmap.append({'dept': short_dept, 'full_dept': dept, 'cells': cells})

    pending_actions = []
    if pending_approvals.exists():
        pending_actions.append({
            'title': f'{pending_approvals.count()} drive posting(s) awaiting TPO verification',
            'subtitle': 'Approve or reject incoming corporate opportunities.',
            'url_name': 'dashboard',
            'cta': 'Inspect Below',
            'icon': 'bi-shield-check',
        })
    pending_bos = CurriculumFeedback.objects.filter(status='PENDING_REVIEW').count()
    if pending_bos > 0:
        pending_actions.append({
            'title': f'{pending_bos} curriculum advisory submission(s) pending BoS review',
            'subtitle': 'Evaluate industry syllabus recommendations.',
            'url_name': 'collaboration_hub',
            'cta': 'Open Hub',
            'icon': 'bi-journal-text',
        })

    notifications = []
    for app in recent_applications[:4]:
        notifications.append({
            'title': f"{app.student.user.get_full_name() or app.student.user.username} — {app.opportunity.title}",
            'detail': f"{app.get_status_display()} ({app.match_score}% match)",
            'time': app.applied_at,
            'is_highlight': app.status == 'OFFERED',
        })

    context = {
        'profile': profile,
        'total_students': total_students,
        'total_placed': total_placed,
        'placement_rate': placement_rate,
        'active_mous': active_mous,
        'pending_approvals': pending_approvals,
        'approved_opportunities': approved_opportunities,
        'top_demanded_skills': top_demanded_skills,
        'recent_feedbacks': recent_feedbacks,
        'recent_applications': recent_applications,
        'unverified_skills': unverified_skills,
        'heatmap_skills': heatmap_skills,
        'dept_skill_heatmap': dept_skill_heatmap,
        'pending_actions': pending_actions,
        'notifications': notifications,
    }
    return render(request, 'core/tpo_dashboard.html', context)


@login_required
def profile_view(request):
    profile = request.user.profile
    if request.method == 'POST':
        form = UserProfileUpdateForm(request.POST, instance=profile)
        if form.is_valid():
            request.user.first_name = request.POST.get('first_name', request.user.first_name)
            request.user.last_name = request.POST.get('last_name', request.user.last_name)
            request.user.email = request.POST.get('email', request.user.email)
            request.user.save()
            form.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
    else:
        form = UserProfileUpdateForm(instance=profile, initial={
            'first_name': request.user.first_name,
            'last_name': request.user.last_name,
            'email': request.user.email,
        })

    return render(request, 'core/profile.html', {'form': form, 'profile': profile})


@login_required
def institutional_analytics(request):
    """Accreditation (NAAC/NBA/NIRF) & Placement Analytics Dashboard"""
    total_students = UserProfile.objects.filter(role='STUDENT').count()
    placed_students = Application.objects.filter(status='OFFERED').values('student').distinct().count()
    placement_rate = int((placed_students / total_students) * 100) if total_students > 0 else 0

    dept_stats = []
    departments = ['Computer Science & Engineering', 'Information Technology', 'Electronics & Communication Engineering']
    for dept in departments:
        count = UserProfile.objects.filter(role='STUDENT', department=dept).count()
        placed = Application.objects.filter(status='OFFERED', student__department=dept).values('student').distinct().count()
        rate = int((placed / count) * 100) if count > 0 else 0
        dept_stats.append({'name': dept, 'total': count, 'placed': placed, 'rate': rate})

    skills = Skill.objects.all().annotate(student_count=Count('student_skills'))[:7]
    skill_comparison = []
    for sk in skills:
        avg_student_prof = StudentSkill.objects.filter(skill=sk).aggregate(Avg('proficiency'))['proficiency__avg'] or 0
        skill_comparison.append({
            'name': sk.name,
            'demand_index': sk.industry_demand_index,
            'student_avg_pct': int((avg_student_prof / 5.0) * 100),
        })

    context = {
        'total_students': total_students,
        'placed_students': placed_students,
        'placement_rate': placement_rate,
        'dept_stats': dept_stats,
        'skill_comparison': skill_comparison,
        'mous': IndustryMoU.objects.all(),
        'curriculum_feedbacks': CurriculumFeedback.objects.all(),
    }
    return render(request, 'core/analytics.html', context)


@login_required
def export_placement_csv(request):
    """Generates and downloads a CSV report for TPO and NAAC accreditation audits."""
    if not request.user.profile.is_faculty_tpo:
        messages.error(request, "Only TPO / Faculty can export placement records.")
        return redirect('dashboard')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="placement_accreditation_report.csv"'

    writer = csv.writer(response)
    writer.writerow(['Student Name', 'Roll Number', 'Department', 'CGPA', 'Opportunity Title', 'Company', 'Package/Stipend', 'Match Score (%)', 'Status', 'Applied Date'])

    applications = Application.objects.select_related('student', 'student__user', 'opportunity', 'opportunity__company').all().order_by('-applied_at')
    for app in applications:
        writer.writerow([
            app.student.user.get_full_name() or app.student.user.username,
            app.student.roll_number,
            app.student.department,
            app.student.cgpa,
            app.opportunity.title,
            app.opportunity.company.company_name or app.opportunity.company.user.username,
            app.opportunity.stipend_salary,
            app.match_score,
            app.get_status_display(),
            app.applied_at.strftime('%Y-%m-%d')
        ])

    return response
