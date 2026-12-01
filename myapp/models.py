
# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class System(models.Model):
    system_name = models.CharField(max_length=200)
    system_ip = models.CharField(max_length=200)
    date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=200)

class Employee(models.Model):
    USER = models.OneToOneField(User, on_delete=models.CASCADE)
    SYSTEM = models.ForeignKey(System, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=200)
    last_name = models.CharField(max_length=200)
    department = models.CharField(max_length=200)
    designation = models.CharField(max_length=200)
    phone = models.CharField(max_length=200)
    email = models.CharField(max_length=200)
    address = models.CharField(max_length=300)
    dob = models.DateField()
    gender = models.CharField(max_length=50)
    image = models.FileField(upload_to='uploads', blank=True, null=True)

class DailyPattern(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    login_start_time = models.DateTimeField()
    login_end_time = models.DateTimeField()
    logout_start_time = models.DateTimeField(null=True, blank=True)
    logout_end_time = models.DateTimeField(null=True, blank=True)
    avg_hr = models.CharField(max_length=50, default='0')
    anomaly_flag = models.CharField(max_length=50, default='Normal')



class TimeAnomalyAlert(models.Model):
    DAILYPATTERN = models.ForeignKey(DailyPattern, on_delete=models.CASCADE)
    alert_type = models.CharField(max_length=200)
    actual_time = models.DateTimeField()
    message = models.CharField(max_length=300)
    date = models.DateTimeField(auto_now_add=True)

class UserBehaviour(models.Model):
    EMPLOYEE = models.ForeignKey(Employee, on_delete=models.CASCADE)
    keystroke_speed = models.CharField(max_length=100)
    mouse_speed = models.CharField(max_length=100)
    active_window = models.CharField(max_length=300)
    timestamp = models.DateTimeField(auto_now_add=True)

class Alert(models.Model):
    USERBEHAVIOUR = models.ForeignKey(UserBehaviour, on_delete=models.CASCADE)
    message = models.CharField(max_length=300)
    score = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)


class Complaint(models.Model):
    EMPLOYEE = models.ForeignKey(Employee, on_delete=models.CASCADE)
    complaint = models.CharField(max_length=300)
    reply = models.CharField(max_length=300, blank=True, null=True)
    date = models.DateTimeField(auto_now_add=True)






