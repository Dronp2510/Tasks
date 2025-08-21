# core/urls.py
from django.urls import path
from .views import *

urlpatterns = [
    path("departments/", DepartmentCreateView.as_view()),  # POST
    path("employees/", EmployeeCreateView.as_view()),  # POST
    path("employees/<int:id>/salary/", SetSalaryView.as_view()),  # POST
    path("leaves/update/", UpdateLeaveView.as_view()),  # UPDATE
    path("salary/calculate/", CalculateSalaryView.as_view()),  # POST
    path("department/<int:dept_id>/high-earners/", HighEarnersInDepartmentView.as_view()),  # GET
    path("department/<int:dept_id>/high-earners/<int:month>/<int:year>/", HighEarnersInMonthView.as_view()),  # GET
]
