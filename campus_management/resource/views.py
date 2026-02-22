from django.shortcuts import render
from django.http import JsonResponse
from django.core.exceptions import ObjectDoesNotExist
from .models import Course, Faculty, Block, Classroom, Student
import logging

# Set up logging
logger = logging.getLogger(__name__)

def dashboard(request):
    """
    Campus Resource & Parameter Estimation Dashboard
    Displays capacity utilization and workload distribution analysis
    """
    try:
        courses = Course.objects.select_related('faculty', 'classroom', 'classroom__block').all()
        faculty = Faculty.objects.prefetch_related('course_set').all()
        blocks = Block.objects.all()
        classrooms = Classroom.objects.all()
        students = Student.objects.all()

        # Calculate summary statistics with error handling
        try:
            total_capacity = sum(c.classroom.capacity for c in courses if c.classroom)
            total_enrolled = sum(c.enrolled_count() for c in courses)
            avg_utilization = (total_enrolled / total_capacity * 100) if total_capacity > 0 else 0
        except Exception as e:
            logger.warning(f"Error calculating capacity statistics: {e}")
            total_capacity = 0
            total_enrolled = 0
            avg_utilization = 0
        
        # Workload analysis with error handling
        try:
            total_credits = sum(f.total_workload() for f in faculty)
            avg_workload = (total_credits / len(faculty)) if faculty else 0
        except Exception as e:
            logger.warning(f"Error calculating workload statistics: {e}")
            total_credits = 0
            avg_workload = 0

        context = {
            'courses': courses,
            'faculty': faculty,
            'blocks': blocks,
            'classrooms': classrooms,
            'students': students,
            'summary_stats': {
                'total_capacity': total_capacity,
                'total_enrolled': total_enrolled,
                'avg_utilization': round(avg_utilization, 1),
                'total_credits': total_credits,
                'avg_workload': round(avg_workload, 1),
            }
        }

        return render(request, 'dashboard.html', context)
    
    except Exception as e:
        logger.error(f"Error in dashboard view: {e}")
        # Return a simple error page or emergency context
        return render(request, 'dashboard.html', {
            'courses': Course.objects.none(),
            'faculty': Faculty.objects.none(),
            'blocks': Block.objects.none(),
            'classrooms': Classroom.objects.none(),
            'students': Student.objects.none(),
            'summary_stats': {
                'total_capacity': 0,
                'total_enrolled': 0,
                'avg_utilization': 0,
                'total_credits': 0,
                'avg_workload': 0,
            },
            'error_message': 'Unable to load dashboard data. Please try again later.'
        })





# #################################3
from django.shortcuts import redirect
from django.views.decorators.csrf import csrf_exempt

def manage_dashboard(request):
    """
    Admin Mode Dashboard
    Add and Delete Campus Resources
    """

    if request.method == "POST":
        action = request.POST.get("action")

        # ---------------- BLOCK ----------------
        if action == "add_block":
            name = request.POST.get("name")
            if name:
                Block.objects.create(name=name)

        elif action == "delete_block":
            Block.objects.filter(id=request.POST.get("id")).delete()

        # ---------------- CLASSROOM ----------------
        elif action == "add_classroom":
            block_id = request.POST.get("block")
            room_number = request.POST.get("room_number")
            capacity = request.POST.get("capacity")
            if block_id and room_number and capacity:
                Classroom.objects.create(
                    block_id=block_id,
                    room_number=room_number,
                    capacity=capacity
                )

        elif action == "delete_classroom":
            Classroom.objects.filter(id=request.POST.get("id")).delete()

        # ---------------- FACULTY ----------------
        elif action == "add_faculty":
            name = request.POST.get("name")
            dept = request.POST.get("department")
            if name and dept:
                Faculty.objects.create(name=name, department=dept)

        elif action == "delete_faculty":
            Faculty.objects.filter(id=request.POST.get("id")).delete()

        # ---------------- COURSE ----------------
        elif action == "add_course":
            name = request.POST.get("name")
            faculty_id = request.POST.get("faculty")
            classroom_id = request.POST.get("classroom")
            credits = request.POST.get("credits")

            Course.objects.create(
                name=name,
                faculty_id=faculty_id if faculty_id else None,
                classroom_id=classroom_id if classroom_id else None,
                credits=credits
            )

        elif action == "delete_course":
            Course.objects.filter(id=request.POST.get("id")).delete()

        # ---------------- STUDENT ----------------
        elif action == "add_student":
            name = request.POST.get("name")
            roll = request.POST.get("roll_number")
            courses = request.POST.getlist("courses")

            if name and roll:
                student = Student.objects.create(name=name, roll_number=roll)
                if courses:
                    student.courses.set(courses)

        elif action == "delete_student":
            Student.objects.filter(id=request.POST.get("id")).delete()

        return redirect("manage_dashboard")

    context = {
        "blocks": Block.objects.all(),
        "classrooms": Classroom.objects.all(),
        "faculty": Faculty.objects.all(),
        "courses": Course.objects.all(),
        "students": Student.objects.all(),
    }

    return render(request, "manage_dashboard.html", context)