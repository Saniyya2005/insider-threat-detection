import os

from PIL import Image
from django.contrib.auth import authenticate,login as auth_login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
# from django.http import JsonResponse
# from django.views.decorators.csrf import csrf_exempt
# from .models import UserBehavior, Alert
# from .ml_model import predict_anomaly
# import json
# from django.utils import timezone
#
#
#
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from websockets.asyncio import messages


def home(request):
    return render(request, "home.html")


from django.shortcuts import redirect
from django.contrib.auth import logout as auth_logout
@never_cache
def logout_view_admin(request):
    auth_logout(request)
    request.session.flush()

    response = redirect('login')
    response['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    response['Pragma'] = 'no-cache'
    response['Expires'] = '0'
    return response




#
# @csrf_exempt
# @never_cache
# def login(request):
#     if request.method == "POST":
#         uname = request.POST.get('uname', '').strip()
#         password = request.POST.get('password', '').strip()
#
#         user = authenticate(request, username=uname, password=password)
#
#         if user is not None:
#             if user.groups.filter(name='admin').exists():
#                 auth_login(request, user)
#                 request.session['user_id'] = user.id
#                 return redirect('admin_home')
#
#
#             elif user.groups.filter(name='employee').exists():
#
#                 employee = Employee.objects.get(USER=user)
#
#                 request.session['pending_employee_id'] = employee.id  # Store employee.id
#
#                 return redirect('face_verify')  # Correct: triggers face_verify view
#                 # <-- Correct redirect
#
#         messages.error(request, 'Username or password incorrect')
#         return redirect('login')
#
#     return render(request, 'login.html')
#
#
#
#
#
# import os
# import numpy as np
# from PIL import Image
# from django.shortcuts import render, redirect
# from django.contrib import messages
# from django.contrib.auth import logout as auth_logout, login as auth_login
# from django.contrib.auth.decorators import login_required
# from django.views.decorators.csrf import csrf_exempt
# from django.views.decorators.cache import never_cache
# from .models import Employee
#
# @login_required
# @never_cache
# def logout_view(request):
#     """
#     Step 1: Instead of directly logging out, redirect to face verification
#     """
#     employee = Employee.objects.get(USER=request.user)
#     request.session['pending_employee_id'] = employee.id
#     return redirect('face_verify_logout')
#
# from django.shortcuts import render, redirect
# from django.contrib import messages
# from django.contrib.auth import login as auth_login, logout as auth_logout
# from django.views.decorators.csrf import csrf_exempt
# from django.views.decorators.cache import never_cache
# from django.utils import timezone
# from datetime import time
# from PIL import Image
# import os
# import numpy as np
# import base64
# from io import BytesIO
#
# from .models import Employee, DailyPattern, TimeAnomalyAlert
#
# WORK_START = time(9, 0, 0)
# WORK_END = time(17, 0, 0)
#
# # ----------------------------
# # LOGIN + FACE VERIFY
# # ----------------------------
# @csrf_exempt
# @never_cache
# def face_verify(request):
#     employee_id = request.session.get("pending_employee_id")
#     if not employee_id:
#         return redirect('login')
#
#     employee = Employee.objects.get(id=employee_id)
#     user = employee.USER
#
#     if request.method == "POST":
#         img_file = request.FILES.get('capture_image')
#         if not img_file:
#             messages.error(request, "No image uploaded!")
#             return redirect('face_verify')
#
#         img = Image.open(img_file).convert("RGB")
#         captured_emb = get_embedding(img)
#         if captured_emb is None:
#             messages.error(request, "Face not detected!")
#             return redirect('face_verify')
#
#         saved_path = f"face_embeddings/{employee.id}.npy"
#         if not os.path.exists(saved_path):
#             messages.error(request, "No face data found for this employee.")
#             return redirect('login')
#
#         saved_emb = np.load(saved_path)
#         distance = np.linalg.norm(saved_emb - captured_emb)
#
#         if distance < 0.90:
#             auth_login(request, user)
#             request.session['user_id'] = user.id
#             request.session['employee'] = employee.id
#             request.session.pop('pending_employee_id', None)
#
#             now = timezone.now()
#             today = now.date()
#
#             # Get today's latest pattern
#             dp = DailyPattern.objects.filter(employee=employee, login_start_time__date=today).order_by('-login_start_time').first()
#
#             if not dp:
#                 # First login today
#                 dp = DailyPattern.objects.create(
#                     employee=employee,
#                     login_start_time=now,
#                     login_end_time=now,
#                     logout_start_time=None,
#                     logout_end_time=None,
#                     avg_hr='0',
#                     anomaly_flag='Normal'
#                 )
#             else:
#                 # Update login_end_time if logging in again
#                 dp.login_end_time = now
#                 dp.save()
#
#             # Check login anomaly
#             login_time = dp.login_start_time.time()
#             if login_time < WORK_START or login_time > WORK_END:
#                 dp.anomaly_flag = 'Login Time Anomaly'
#                 dp.save()
#                 TimeAnomalyAlert.objects.create(
#                     DAILYPATTERN=dp,
#                     alert_type='Login Time Anomaly',
#                     actual_time=dp.login_start_time,
#                     message=f'Employee {employee.first_name} logged in at {login_time}',
#                 )
#
#             return redirect("employee_home")
#
#         else:
#             messages.error(request, "Face does not match!")
#             return redirect("face_verify")
#
#     return render(request, "face_verify.html", {"employee": employee})
#
#
# # ----------------------------
# # LOGOUT + FACE VERIFY
# # ----------------------------
# @csrf_exempt
# @never_cache
# def face_verify_logout(request):
#     employee_id = request.session.get("pending_employee_id")
#     if not employee_id:
#         return redirect('login')
#
#     employee = Employee.objects.get(id=employee_id)
#     user = employee.USER
#
#     if request.method == "POST":
#         data_url = request.POST.get('capture_image')
#         if not data_url:
#             messages.error(request, "No image captured! Try again.")
#             return redirect('face_verify_logout')
#
#         header, encoded = data_url.split(",", 1)
#         img_data = base64.b64decode(encoded)
#         img = Image.open(BytesIO(img_data)).convert("RGB")
#
#         captured_emb = get_embedding(img)
#         saved_path = f"face_embeddings/{employee.id}.npy"
#         if not os.path.exists(saved_path):
#             messages.error(request, "No face data found for this employee.")
#             return redirect('login')
#
#         saved_emb = np.load(saved_path)
#         distance = np.linalg.norm(saved_emb - captured_emb)
#
#         if distance < 0.90:
#             now = timezone.now()
#             today = now.date()
#
#             # Get today's latest pattern
#             dp = DailyPattern.objects.filter(employee=employee, login_start_time__date=today).order_by('-login_start_time').first()
#
#             if not dp:
#                 # If no pattern exists, create one
#                 dp = DailyPattern.objects.create(
#                     employee=employee,
#                     login_start_time=now,
#                     login_end_time=now,
#                     logout_start_time=now,
#                     logout_end_time=now,
#                     avg_hr='0',
#                     anomaly_flag='Normal'
#                 )
#             else:
#                 if dp.logout_start_time is None:
#                     dp.logout_start_time = now
#                 dp.logout_end_time = now
#                 dp.save()
#
#             # Check logout anomaly
#             logout_time = dp.logout_end_time.time()
#             if logout_time < WORK_START or logout_time > WORK_END:
#                 dp.anomaly_flag = 'Logout Time Anomaly'
#                 dp.save()
#                 TimeAnomalyAlert.objects.create(
#                     DAILYPATTERN=dp,
#                     alert_type='Logout Time Anomaly',
#                     actual_time=dp.logout_end_time,
#                     message=f'Employee {employee.first_name} logged out at {logout_time}',
#                 )
#
#             auth_logout(request)
#             request.session.flush()
#             messages.success(request, "Logged out successfully!")
#             return redirect('login')
#
#         else:
#             messages.error(request, "Face does not match! Try again.")
#             return redirect('face_verify_logout')
#
#     return render(request, "face_verify_logout.html", {"employee": employee})


from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout, authenticate
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.cache import never_cache
from django.utils import timezone

from PIL import Image
import numpy as np
import os
from datetime import time

from .models import Employee, DailyPattern, TimeAnomalyAlert


WORK_START = time(9, 0, 0)   # 9 AM
WORK_END = time(17, 0, 0)    # 5 PM


# -------------------------------------------------------------
# LOGIN (USERNAME + PASSWORD)
# -------------------------------------------------------------
@csrf_exempt
@never_cache
def login(request):
    if request.method == "POST":
        uname = request.POST.get("uname", "").strip()
        password = request.POST.get("password", "").strip()

        user = authenticate(request, username=uname, password=password)

        if user is not None:

            if user.groups.filter(name='admin').exists():
                auth_login(request, user)
                return redirect("admin_home")

            elif user.groups.filter(name="employee").exists():
                emp = Employee.objects.get(USER=user)
                request.session["pending_employee_id"] = emp.id
                return redirect("face_verify")

        messages.error(request, "Invalid username or password")
        return redirect("login")

    return render(request, "login.html")


# -------------------------------------------------------------
# FACE VERIFY (LOGIN 2-STEP AUTHENTICATION)
# -------------------------------------------------------------
@csrf_exempt
@never_cache
def face_verify(request):

    employee_id = request.session.get("pending_employee_id")
    if not employee_id:
        return redirect("login")

    employee = Employee.objects.get(id=employee_id)
    user = employee.USER

    if request.method == "POST":

        img_file = request.FILES.get("capture_image")
        if not img_file:
            messages.error(request, "Image not captured")
            return redirect("face_verify")

        img = Image.open(img_file).convert("RGB")

        captured_emb = get_embedding(img)
        if captured_emb is None:
            messages.error(request, "Face not detected")
            return redirect("face_verify")

        emb_path = f"face_embeddings/{employee.id}.npy"
        if not os.path.exists(emb_path):
            messages.error(request, "Face data not found")
            return redirect("login")

        saved_emb = np.load(emb_path)
        distance = np.linalg.norm(saved_emb - captured_emb)

        if distance >= 0.90:
            messages.error(request, "Face does not match")
            return redirect("face_verify")

        # ----------------------------
        # SUCCESSFUL LOGIN → CREATE NEW ROW
        # ----------------------------
        auth_login(request, user)
        request.session.pop("pending_employee_id", None)

        now = timezone.now()

        dp = DailyPattern.objects.create(
            employee=employee,
            login_start_time=now,
            login_end_time=now,
            avg_hr="0",
            anomaly_flag="Normal"
        )

        # ----------------------------
        # LOGIN ANOMALY
        # ----------------------------
        login_time = now.time()

        # Anomaly Condition (outside working hours)
        if login_time < WORK_START or login_time > WORK_END:
            dp.anomaly_flag = "Login Time Anomaly"
            dp.save()

            TimeAnomalyAlert.objects.create(
                DAILYPATTERN=dp,
                alert_type="Login Time Anomaly",
                actual_time=now,
                message=f"{employee.first_name} {employee.last_name} logged in at {login_time}"
            )

        # Late login alert but not anomaly
        elif login_time > WORK_START:
            TimeAnomalyAlert.objects.create(
                DAILYPATTERN=dp,
                alert_type="Late Login",
                actual_time=now,
                message=f"{employee.first_name} logged in late at {login_time}"
            )

        return redirect("employee_home")

    return render(request, "face_verify.html", {"employee": employee})


# -------------------------------------------------------------
# LOGOUT BUTTON → Redirect to face verification
# -------------------------------------------------------------
@login_required
@never_cache
def logout_view(request):
    emp = Employee.objects.get(USER=request.user)
    request.session["pending_employee_id"] = emp.id
    return redirect("face_verify_logout")


# -------------------------------------------------------------
# FACE VERIFY FOR LOGOUT
# -------------------------------------------------------------
@csrf_exempt
@never_cache
def face_verify_logout(request):

    employee_id = request.session.get("pending_employee_id")
    if not employee_id:
        return redirect("login")

    employee = Employee.objects.get(id=employee_id)

    if request.method == "POST":

        base64_img = request.POST.get("capture_image")

        if not base64_img:
            messages.error(request, "No image captured")
            return redirect("face_verify_logout")

        import base64
        from io import BytesIO
        img_data = base64.b64decode(base64_img.split(',')[1])
        img = Image.open(BytesIO(img_data)).convert("RGB")

        captured_emb = get_embedding(img)
        if captured_emb is None:
            messages.error(request, "Face not detected")
            return redirect("face_verify_logout")

        emb_path = f"face_embeddings/{employee.id}.npy"
        saved_emb = np.load(emb_path)
        distance = np.linalg.norm(saved_emb - captured_emb)

        if distance >= 0.90:
            messages.error(request, "Face mismatch")
            return redirect("face_verify_logout")

        # ----------------------------
        # SUCCESSFUL LOGOUT
        # ----------------------------
        now = timezone.now()

        # Get latest record for today (THIS login)
        dp = DailyPattern.objects.filter(employee=employee).last()

        if dp:
            dp.logout_start_time = now
            dp.logout_end_time = now

            # -----------------------------------
            # CALCULATE AVERAGE HOURS WORKED
            # -----------------------------------
            duration = now - dp.login_start_time
            hours = duration.total_seconds() / 3600  # convert seconds → hours
            dp.avg_hr = round(hours, 2)  # store with 2 decimals

            dp.save()

            logout_time = now.time()

            # Anomaly Condition (outside work hours)
            if logout_time < WORK_START or logout_time > WORK_END:
                dp.anomaly_flag = "Logout Time Anomaly"
                dp.save()

                TimeAnomalyAlert.objects.create(
                    DAILYPATTERN=dp,
                    alert_type="Logout Time Anomaly",
                    actual_time=now,
                    message=f"{employee.first_name} logged out at {logout_time}"
                )

            # Early logout alert (not anomaly)
            elif logout_time < WORK_END:
                TimeAnomalyAlert.objects.create(
                    DAILYPATTERN=dp,
                    alert_type="Early Logout",
                    actual_time=now,
                    message=f"{employee.first_name} logged out early at {logout_time}"
                )

        auth_logout(request)
        request.session.flush()
        messages.success(request, "Logged out successfully!")
        return redirect("login")

    return render(request, "face_verify_logout.html", {"employee": employee})

# _______________________________________________________________________________ADMIN__________________________________________________________________________________________________________
#


@login_required
@never_cache
@csrf_exempt

def admin_home(request):
    return render(request,'admin_home.html')

from django.shortcuts import render, redirect
from .models import System
from django.contrib import messages

@login_required
@never_cache
@csrf_exempt

def admin_manage_system(request):
    if request.method == "POST":
        system_name = request.POST.get('system_name')
        system_ip = request.POST.get('system_ip')

        if system_name and system_ip:
            System.objects.create(
                system_name=system_name,
                system_ip=system_ip,
                status='pending'
            )
            messages.success(request, "System added successfully!")
            return redirect('admin_manage_system')  # make sure your URL name matches
        else:
            messages.error(request, "All fields are required!")

    systems = System.objects.all()  # Show existing systems
    return render(request, 'admin_manage_system.html', {'systems': systems})


@login_required
def admin_delete_system(request, system_id):
    """View to delete a system"""
    if request.method == 'POST':
        try:
            system = get_object_or_404(System, id=system_id)
            system_name = system.system_name
            system.delete()
            messages.success(request, f'System "{system_name}" deleted successfully!')
        except Exception as e:
            messages.error(request, f'Error deleting system: {str(e)}')

    return redirect('admin_manage_system')





# views.py (top of file)
import os
import torch
import numpy as np
from PIL import Image
from facenet_pytorch import MTCNN, InceptionResnetV1
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth.models import User, Group
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from .models import Employee, System

# ----------------------------
# FACE RECOGNITION SETUP
# ----------------------------
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
mtcnn = MTCNN(image_size=160, margin=0, keep_all=False, device=device)
resnet = InceptionResnetV1(pretrained='vggface2').eval().to(device)

# ----------------------------
# EMBEDDING FUNCTION
# ----------------------------
def get_embedding(img: Image.Image):
    face_tensor = mtcnn(img)
    if face_tensor is None:
        return None
    if face_tensor.dim() == 3:
        face_tensor = face_tensor.unsqueeze(0)
    with torch.no_grad():
        emb = resnet(face_tensor.to(device)).cpu().numpy()[0]
    return emb



from PIL import Image

def augment_image(img: Image.Image):
    """Return a list of augmented images"""
    aug_images = [img]  # original
    aug_images.append(img.transpose(Image.FLIP_LEFT_RIGHT))  # flip
    aug_images.append(img.rotate(15))  # rotate 15 degrees
    aug_images.append(img.rotate(-15)) # rotate -15 degrees
    return aug_images

@login_required
@csrf_exempt
def admin_manage_employee(request):
    systems = System.objects.filter(status="pending")

    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        department = request.POST['department']
        designation = request.POST['designation']
        phone = request.POST['phone']
        email = request.POST['email']
        address = request.POST['address']
        dob = request.POST.get('dob', '').strip()
        gender = request.POST['gender']
        system_id = request.POST['system']
        images = request.FILES.getlist('images')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('admin_manage_employee')

        # Create User
        user = User.objects.create_user(
            username=username,
            password=password,
            first_name=first_name,
            last_name=last_name,
            email=email
        )
        group, _ = Group.objects.get_or_create(name="employee")
        user.groups.add(group)

        # Create Employee
        system = System.objects.get(id=system_id)
        profile_image = images[0] if images else None

        employee = Employee.objects.create(
            USER=user,
            SYSTEM=system,
            first_name=first_name,
            last_name=last_name,
            department=department,
            designation=designation,
            phone=phone,
            email=email,
            address=address,
            dob=dob if dob else None,
            gender=gender,
            image=profile_image
        )
        system.status = "allocated"
        system.save()

        # --------------------------
        # TRAIN EMPLOYEE FACE
        # --------------------------
        # Determine new folder number
        existing_folders = [int(f) for f in os.listdir("face_train") if f.isdigit()] if os.path.exists("face_train") else []
        new_folder_number = max(existing_folders)+1 if existing_folders else 0
        person_folder = os.path.join("face_train", str(new_folder_number))
        os.makedirs(person_folder, exist_ok=True)

        emb_list = []

        for idx, img_file in enumerate(images):
            # Save image as numbered file: 0.jpg, 1.jpg, ...
            img_path = os.path.join(person_folder, f"{idx}.jpg")
            with open(img_path, 'wb') as f:
                for chunk in img_file.chunks():
                    f.write(chunk)

            img = Image.open(img_path).convert("RGB")
            # AUGMENT AND EXTRACT EMBEDDINGS
            for aug in augment_image(img):
                emb = get_embedding(aug)
                if emb is not None:
                    emb_list.append(emb)

        # Save average embedding
        if len(emb_list) > 0:
            final_embedding = np.mean(emb_list, axis=0)
            os.makedirs("face_embeddings", exist_ok=True)
            np.save(f"face_embeddings/{employee.id}.npy", final_embedding)  # Use employee ID

        messages.success(request, "Employee added + face trained successfully.")
        return redirect('admin_manage_employee')

    employees = Employee.objects.all()
    return render(request, 'admin_manage_employee.html', {
        'systems': systems,
        'employees': employees
    })







# ---------------- EDIT EMPLOYEE ----------------

@login_required
@never_cache
@csrf_exempt

def admin_edit_employee(request, emp_id):
    employee = get_object_or_404(Employee, id=emp_id)
    systems = System.objects.all()

    if request.method == "POST":
        username = request.POST['username']
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        department = request.POST['department']
        designation = request.POST['designation']
        phone = request.POST['phone']
        email = request.POST['email']
        address = request.POST['address']
        dob = request.POST.get('dob', '').strip()
        gender = request.POST['gender']
        system_id = request.POST['system']
        image = request.FILES.get('image')

        # Update User
        user = employee.USER
        if user.username != username and User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return redirect('admin_edit_employee', emp_id=emp_id)
        user.username = username
        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.save()

        # Update Employee
        employee.first_name = first_name
        employee.last_name = last_name
        employee.department = department
        employee.designation = designation
        employee.phone = phone
        employee.email = email
        employee.address = address
        employee.dob = dob if dob != "" else None
        employee.gender = gender
        employee.SYSTEM = System.objects.get(id=system_id)
        if image:
            employee.image = image
        employee.save()

        messages.success(request, "Employee updated successfully!")
        return redirect('admin_manage_employee')

    return render(request, 'admin_edit_employee.html', {'employee': employee, 'systems': systems})

# ---------------- DELETE EMPLOYEE ----------------

@login_required
@never_cache
@csrf_exempt

def admin_delete_employee(request, emp_id):
    employee = get_object_or_404(Employee, id=emp_id)
    user = employee.USER
    employee.delete()
    user.delete()
    messages.success(request, "Employee deleted successfully!")
    return redirect('admin_manage_employee')

# views.py
from django.shortcuts import redirect, get_object_or_404
from django.contrib import messages
from .models import Employee

@login_required
@never_cache
@csrf_exempt


def admin_delete_employee(request, emp_id):
    employee = get_object_or_404(Employee, id=emp_id)
    user = employee.USER

    # Delete Employee record first
    employee.delete()
    # Delete the associated User account
    user.delete()

    messages.success(request, "Employee deleted successfully!")
    return redirect('admin_manage_employee')



from django.shortcuts import render
from .models import TimeAnomalyAlert
@login_required
@never_cache
@csrf_exempt


def admin_view_timeanomaly_alert(request):
    alerts = TimeAnomalyAlert.objects.select_related(
        'DAILYPATTERN',
        'DAILYPATTERN__employee',
        'DAILYPATTERN__employee__USER'
    ).order_by('-date')  # latest first

    return render(request, 'admin_view_timeanomaly_alert.html', {
        'alerts': alerts
    })




from django.shortcuts import render
from .models import Alert
@login_required
@never_cache
@csrf_exempt
def admin_view_userbehaviour_alert(request):
    alerts = Alert.objects.select_related(
        'USERBEHAVIOUR',
        'USERBEHAVIOUR__EMPLOYEE',
        'USERBEHAVIOUR__EMPLOYEE__USER'
    ).order_by('-created_at')  # show latest first

    return render(request, 'admin_view_userbehaviour_alert.html', {
        'alerts': alerts
    })




# ____________________________________________________________________________________EMPLOYEE___________________________________________________________________________________________________________

from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.cache import never_cache
import json

from myapp.models import Employee, UserBehaviour
from myapp.utils.anomaly_engine import run_full_anomaly_analysis, MAX_KEYSTROKE_SPEED, MAX_MOUSE_SPEED


@login_required
@never_cache
def employee_home(request):
    employee = Employee.objects.get(USER=request.user)
    return render(request, "employee_home.html", {"employee": employee})


import json
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.cache import never_cache

from myapp.models import Employee, UserBehaviour
from myapp.utils.anomaly_engine import run_full_anomaly_analysis

@login_required
@csrf_exempt
@never_cache
def collect_behavior(request):
    """Collect keyboard & mouse behavior from frontend"""
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode('utf-8'))
            keystroke_speed = float(data.get("keystroke_speed", 0))
            mouse_speed = float(data.get("mouse_speed", 0))
            active_window = data.get("active_window", "unknown")

            # Get employee
            employee = Employee.objects.get(USER=request.user)

            # 1️⃣ Save the current behavior record
            ub = UserBehaviour.objects.create(
                EMPLOYEE=employee,
                keystroke_speed=keystroke_speed,
                mouse_speed=mouse_speed,
                active_window=active_window
            )

            # 2️⃣ Absolute threshold check (alert)
            if keystroke_speed > MAX_KEYSTROKE_SPEED:
                Alert.objects.create(
                    USERBEHAVIOUR=ub,  # current record
                    message="Fast typing - possible bot anomaly detected",
                    score=str(keystroke_speed)
                )
                return JsonResponse({"status": "alert_sent"})

            if mouse_speed > MAX_MOUSE_SPEED:
                Alert.objects.create(
                    USERBEHAVIOUR=ub,
                    message="Fast mouse movement - possible bot anomaly detected",
                    score=str(mouse_speed)
                )
                return JsonResponse({"status": "alert_sent"})

            # 3️⃣ Run the full anomaly detection (ML + Z-score + spikes)
            run_full_anomaly_analysis(employee, keystroke_speed, mouse_speed, active_window)

            return JsonResponse({"status": "ok"})

        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})

    return JsonResponse({"status": "invalid"})


# from django.shortcuts import render
# from django.contrib.auth.decorators import login_required
# from .models import Employee
#
# @never_cache
# @csrf_exempt
# @login_required
# def employee_view_profile(request):
#     # Get logged-in employee
#     try:
#         employee = Employee.objects.get(USER=request.user)
#     except Employee.DoesNotExist:
#         employee = None
#
#     return render(request, "employee_view_profile.html", {"employee": employee})



# from .utils import check_user_activity
#
# @csrf_exempt
# def collect_behavior(request):
#     if request.method == "POST":
#         data = json.loads(request.body.decode("utf-8"))
#         keystroke_speed = float(data.get("keystroke_speed", 0))
#         mouse_speed = float(data.get("mouse_speed", 0))
#         active_window = data.get("active_window", "unknown")
#
#         user = request.user if request.user.is_authenticated else None
#
#         # 1️⃣ Store the raw data
#         UserBehavior.objects.create(
#             user=user,
#             keystroke_speed=keystroke_speed,
#             mouse_speed=mouse_speed,
#             active_window=active_window
#         )
#
#         # 2️⃣ Check for abnormal activity
#         check_user_activity(user, keystroke_speed, mouse_speed)
#
#         return JsonResponse({"status": "ok"})
#
#
# def dashboard(request):
#     alerts = Alert.objects.all().order_by("-created_at")
#     return render(request, "dashboard.html", {"alerts": alerts})
#
