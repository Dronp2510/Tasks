from django.shortcuts import render

# core/views.py
from rest_framework import generics, status
from rest_framework.response import Response
from django.db.models import F
from .models import Department, Employee, LeaveApplication
from .serializers import DepartmentSerializer, EmployeeSerializer, LeaveApplicationSerializer

# 1. POST API - Create Department
class DepartmentCreateView(generics.CreateAPIView):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer


# 2. POST API - Create Employee
class EmployeeCreateView(generics.CreateAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer


# 3. POST API - Set Base Salary for Employee
class SetSalaryView(generics.UpdateAPIView):
    queryset = Employee.objects.all()
    serializer_class = EmployeeSerializer
    lookup_field = "id"


# 4. UPDATE API - Increase Leave Count
class UpdateLeaveView(generics.UpdateAPIView):
    queryset = LeaveApplication.objects.all()
    serializer_class = LeaveApplicationSerializer

    def update(self, request, *args, **kwargs):
        emp_id = request.data.get("employee")
        month = request.data.get("month")
        year = request.data.get("year")
        leave_count = int(request.data.get("leaves", 0))

        leave, created = LeaveApplication.objects.get_or_create(
            employee_id=emp_id, month=month, year=year
        )
        leave.leaves += leave_count
        leave.save()
        return Response({"message": "Leave updated", "total_leaves": leave.leaves})


# 5. POST API - Calculate Payable Salary
from rest_framework.views import APIView

class CalculateSalaryView(APIView):
    def post(self, request):
        emp_id = request.data.get("employee")
        month = request.data.get("month")
        year = request.data.get("year")

        try:
            employee = Employee.objects.get(id=emp_id)
            leave = LeaveApplication.objects.filter(employee=employee, month=month, year=year).first()

            leaves_taken = leave.leaves if leave else 0
            # Assume 30 days per month
            per_day = employee.base_salary / 25
            deduction = leaves_taken * per_day
            payable = employee.base_salary - deduction

            return Response({
                "employee": employee.name,
                "base_salary": employee.base_salary,
                "leaves": leaves_taken,
                "payable_salary": payable
            })

        except Employee.DoesNotExist:
            return Response({"error": "Employee not found"}, status=status.HTTP_404_NOT_FOUND)


# 6. GET API - High Earners in Department
from rest_framework.generics import ListAPIView
from django.db.models import Q

class HighEarnersInDepartmentView(APIView):
    def get(self, request, dept_id):
        employees = Employee.objects.filter(department_id=dept_id).order_by("-base_salary")
        # Get top 3 unique salaries
        top_salaries = employees.values_list("base_salary", flat=True).distinct()[:3]
        high_earners = employees.filter(base_salary__in=top_salaries)
        serializer = EmployeeSerializer(high_earners, many=True)
        return Response(serializer.data)


# 7. GET API - High Earners in Specific Month
class HighEarnersInMonthView(APIView):
    def get(self, request, dept_id, month, year):
        employees = Employee.objects.filter(department_id=dept_id)
        salaries = []

        for emp in employees:
            leave = LeaveApplication.objects.filter(employee=emp, month=month, year=year).first()
            leaves_taken = leave.leaves if leave else 0
            per_day = emp.base_salary / 25
            payable = emp.base_salary - (leaves_taken * per_day)
            salaries.append((emp, payable))

        # Sort and get top 3 unique
        salaries = sorted(salaries, key=lambda x: x[1], reverse=True)
        top_vals = sorted(list(set([s[1] for s in salaries])), reverse=True)[:3]
        high_earners = [s[0] for s in salaries if s[1] in top_vals]

        serializer = EmployeeSerializer(high_earners, many=True)
        return Response(serializer.data)

