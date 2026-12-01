from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("", views.home, name="home"),
    # path("collect/", views.collect_behavior, name="collect"),
    # path("dashboard/", views.dashboard, name="dashboard"),
    path("login/", views.login, name="login"),
    path('logout/', views.logout_view, name='logout'),
    path('logout_view_admin/', views.logout_view_admin, name='logout_view_admin'),

    path('face_verify_logout/', views.face_verify_logout, name='face_verify_logout'),
    path("face_verify/", views.face_verify, name="face_verify"),

    # ______________________________________________________________________________admin____________________________________________________________________________________
    path("admin_home/", views.admin_home, name="admin_home"),
    path("admin_manage_system/", views.admin_manage_system, name="admin_manage_system"),
    path('admin_delete_system/<int:system_id>/', views.admin_delete_system, name='admin_delete_system'),
    path("admin_manage_employee/", views.admin_manage_employee, name="admin_manage_employee"),
    path("admin_edit_employee/<int:emp_id>/", views.admin_edit_employee, name="admin_edit_employee"),
    path("admin_delete_employee/<int:emp_id>/", views.admin_delete_employee, name="admin_delete_employee"),
    path("admin_view_timeanomaly_alert/", views.admin_view_timeanomaly_alert, name="admin_view_timeanomaly_alert"),
    path("admin_view_userbehaviour_alert/", views.admin_view_userbehaviour_alert, name="admin_view_userbehaviour_alert"),

    # ___________________________________________________________________________________employee____________________________________________________________________________________________
    path("employee_home/", views.employee_home, name="employee_home"),
    path('collect/', views.collect_behavior, name='collect_behavior')

]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
