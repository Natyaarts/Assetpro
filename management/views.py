from datetime import datetime
import csv
import os
from collections import Counter

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile, File
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Q, Sum
from django.http import (
    Http404,
    HttpResponse,
    JsonResponse,
)
from django.shortcuts import (
    get_object_or_404,
    redirect,
    render,
)
from django.urls import reverse

from .forms import (
    UserForm, EmployeeForm,
    LaptopForm, MacBookForm, DesktopForm, PrinterForm, iPadForm, iPhoneForm,
    SmartphoneForm, KeypadPhoneForm, HeadsetForm, KeyboardForm, MouseForm,
    PendriveForm, HardDiskForm, LanAdapterForm, SIMForm, RentalAssetForm,
    InvoiceForm
)
from .models import (
    Employee, Invoice,
    Laptop, MacBook, Desktop, Printer, iPad, iPhone, Smartphone,
    KeypadPhone, Headset, Keyboard, Mouse, Pendrive, HardDisk, LanAdapter,
    SIM, RentalAsset
)

# ---------------------------------------------------------------------------
# Constants / helpers
# ---------------------------------------------------------------------------

EMP_ID_PREFIX = "EMP-NA-"

def normalize_emp_id(emp_id: str) -> str:
    emp_id = (emp_id or "").strip()
    return emp_id if emp_id.startswith(EMP_ID_PREFIX) else f"{EMP_ID_PREFIX}{emp_id}"

ASSET_MODELS = {
    "Laptop": Laptop,
    "MacBook": MacBook,
    "Desktop": Desktop,
    "Printer": Printer,
    "iPad": iPad,
    "iPhone": iPhone,
    "Smartphone": Smartphone,
    "KeypadPhone": KeypadPhone,
    "Headset": Headset,
    "Keyboard": Keyboard,
    "Mouse": Mouse,
    "Pendrive": Pendrive,
    "HardDisk": HardDisk,
    "LanAdapter": LanAdapter,
    "SIM": SIM,
    "RentalAsset": RentalAsset,
}

# ---------------------------------------------------------------------------
# User management
# ---------------------------------------------------------------------------

@login_required
def add_user(request):
    if request.method == "POST":
        form = UserForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "User added successfully!")
            return redirect("settings")
    else:
        form = UserForm()
    return render(request, "management/add_user.html", {"form": form})

@login_required
def edit_user(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if request.method == "POST":
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            messages.success(request, "User updated successfully!")
            return redirect("settings")
    else:
        form = UserForm(instance=user)
    return render(request, "management/edit_user.html", {"form": form})

@login_required
def delete_user(request, user_id):
    user = get_object_or_404(User, pk=user_id)
    if request.method == "POST":
        user.delete()
        messages.success(request, "User deleted successfully!")
        return redirect("settings")
    return render(request, "management/delete_user.html", {"user": user})

@login_required
def settings(request):
    return render(request, "management/settings.html")

@login_required
def homepage(request):
    return render(request, "management/homepage.html")

def logout_view(request):
    logout(request)
    return redirect(reverse("login"))

# ---------------------------------------------------------------------------
# Dashboard
# ---------------------------------------------------------------------------

@login_required
def dashboard(request):
    # Prefetch each asset type with related employee to minimize queries
    qsets = {
        "laptops": Laptop.objects.select_related("employee").all(),
        "macbooks": MacBook.objects.select_related("employee").all(),
        "desktops": Desktop.objects.select_related("employee").all(),
        "printers": Printer.objects.select_related("employee").all(),
        "ipads": iPad.objects.select_related("employee").all(),
        "iphones": iPhone.objects.select_related("employee").all(),
        "smartphones": Smartphone.objects.select_related("employee").all(),
        "keypadphones": KeypadPhone.objects.select_related("employee").all(),
        "headsets": Headset.objects.select_related("employee").all(),
        "keyboards": Keyboard.objects.select_related("employee").all(),
        "mice": Mouse.objects.select_related("employee").all(),
        "pendrives": Pendrive.objects.select_related("employee").all(),
        "harddisks": HardDisk.objects.select_related("employee").all(),
        "lanadapters": LanAdapter.objects.select_related("employee").all(),
        "sims": SIM.objects.select_related("employee").all(),
        "rental_assets": RentalAsset.objects.select_related("employee").all(),
    }

    all_assets = []
    for qs in qsets.values():
        all_assets.extend(list(qs))

    assigned_assets = [a for a in all_assets if getattr(a, "employee", None)]

    # Branch / Department charts for assigned assets
    branch_counts = Counter(
        a.employee.branch for a in assigned_assets
        if a.employee and a.employee.branch
    )
    dept_counts = Counter(
        a.employee.department for a in assigned_assets
        if a.employee and a.employee.department
    )

    branch_labels = list(branch_counts.keys())
    branch_values = list(branch_counts.values())
    department_labels = list(dept_counts.keys())
    department_values = list(dept_counts.values())

    # Employee stats
    employees = Employee.objects.all()
    current_employees = employees.filter(exited=False)
    exited_employees = employees.filter(exited=True)
    current_employee_count = current_employees.count()
    exited_employee_count = exited_employees.count()

    branch_employee_counts = Counter(employees.values_list("branch", flat=True))
    department_employee_counts = Counter(employees.values_list("department", flat=True))

    branch_employee_labels = list(branch_employee_counts.keys())
    branch_employee_values = list(branch_employee_counts.values())
    department_employee_labels = list(department_employee_counts.keys())
    department_employee_values = list(department_employee_counts.values())

    # Assigned assets by department
    assigned_dept_counts = Counter(
        a.employee.department for a in assigned_assets
        if a.employee and a.employee.department
    )
    assigned_department_labels = list(assigned_dept_counts.keys())
    assigned_department_values = list(assigned_dept_counts.values())

    # Totals
    total_employees = employees.count()
    total_assets = len(all_assets)
    assigned_assets_count = len(assigned_assets)

    asset_types = [
        "Laptop", "MacBook", "Desktop", "Printer", "iPad", "iPhone", "Smartphone",
        "KeypadPhone", "Headset", "Keyboard", "Mouse", "Pendrive", "HardDisk",
        "LanAdapter", "SIM", "RentalAsset"
    ]
    asset_counts = [
        qsets["laptops"].count(),
        qsets["macbooks"].count(),
        qsets["desktops"].count(),
        qsets["printers"].count(),
        qsets["ipads"].count(),
        qsets["iphones"].count(),
        qsets["smartphones"].count(),
        qsets["keypadphones"].count(),
        qsets["headsets"].count(),
        qsets["keyboards"].count(),
        qsets["mice"].count(),
        qsets["pendrives"].count(),
        qsets["harddisks"].count(),
        qsets["lanadapters"].count(),
        qsets["sims"].count(),
        qsets["rental_assets"].count(),
    ]

    free_assets_by_type = [
        qsets["laptops"].filter(employee__isnull=True).count(),
        qsets["macbooks"].filter(employee__isnull=True).count(),
        qsets["desktops"].filter(employee__isnull=True).count(),
        qsets["printers"].filter(employee__isnull=True).count(),
        qsets["ipads"].filter(employee__isnull=True).count(),
        qsets["iphones"].filter(employee__isnull=True).count(),
        qsets["smartphones"].filter(employee__isnull=True).count(),
        qsets["keypadphones"].filter(employee__isnull=True).count(),
        qsets["headsets"].filter(employee__isnull=True).count(),
        qsets["keyboards"].filter(employee__isnull=True).count(),
        qsets["mice"].filter(employee__isnull=True).count(),
        qsets["pendrives"].filter(employee__isnull=True).count(),
        qsets["harddisks"].filter(employee__isnull=True).count(),
        qsets["lanadapters"].filter(employee__isnull=True).count(),
        qsets["sims"].filter(employee__isnull=True).count(),
        qsets["rental_assets"].filter(employee__isnull=True).count(),
    ]

    context = {
        "branch_labels": branch_labels,
        "branch_values": branch_values,
        "department_labels": department_labels,
        "department_values": department_values,
        "branch_employee_labels": branch_employee_labels,
        "branch_employee_values": branch_employee_values,
        "department_employee_labels": department_employee_labels,
        "department_employee_values": department_employee_values,
        "assigned_department_labels": assigned_department_labels,
        "assigned_department_values": assigned_department_values,
        "total_employees": total_employees,
        "total_assets": total_assets,
        "assigned_assets_count": assigned_assets_count,
        "asset_types": asset_types,
        "asset_counts": asset_counts,
        "free_assets_by_type": free_assets_by_type,
        "current_employee_count": current_employee_count,
        "exited_employee_count": exited_employee_count,
    }
    return render(request, "management/dashboard.html", context)

# ---------------------------------------------------------------------------
# Onboarding / Exit shell
# ---------------------------------------------------------------------------

@login_required
def onboarding_exit_clearance(request):
    return render(request, "management/onboarding_exit_clearance.html")

# ---------------------------------------------------------------------------
# Employee management
# ---------------------------------------------------------------------------

@login_required
def add_employee(request):
    if request.method == "POST":
        form = EmployeeForm(request.POST)
        if form.is_valid():
            normalized_id = normalize_emp_id(form.cleaned_data["employee_id"])
            if Employee.objects.filter(employee_id=normalized_id).exists():
                messages.error(request, "This employee ID already exists.")
            else:
                form.instance.employee_id = normalized_id
                form.save()
                messages.success(request, "Employee added successfully.")
                return redirect("view_employee")
    else:
        form = EmployeeForm()
    return render(request, "management/add_employee.html", {"form": form})

@login_required
def view_employee(request):
    employee_list = Employee.objects.filter(exited=False)

    department = request.GET.get("department")
    designation = request.GET.get("designation")
    branch = request.GET.get("branch")
    search_query = request.GET.get("search")

    if department:
        employee_list = employee_list.filter(department=department)
    if designation:
        employee_list = employee_list.filter(designation=designation)
    if branch:
        employee_list = employee_list.filter(branch=branch)
    if search_query:
        employee_list = employee_list.filter(
            Q(name__icontains=search_query) |
            Q(employee_id__icontains=search_query)
        )

    paginator = Paginator(employee_list.order_by("id"), 20)
    page_number = request.GET.get("page")
    employees = paginator.get_page(page_number)

    context = {
        "employees": employees,
        "departments": Employee.objects.values_list("department", flat=True).distinct(),
        "designations": Employee.objects.values_list("designation", flat=True).distinct(),
        "branches": Employee.objects.values_list("branch", flat=True).distinct(),
    }
    return render(request, "management/view_employee.html", context)

@login_required
def export_selected_employees_to_csv(request):
    selected_ids = request.POST.getlist("selected_employees")
    employees = Employee.objects.filter(employee_id__in=selected_ids)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="selected_employees.csv"'
    writer = csv.writer(response)
    writer.writerow([
        "Date of Joining", "Employee ID", "Name", "Department", "Designation",
        "Branch", "Work Location", "Reporting Officer", "Personal Email ID",
    ])
    for e in employees:
        writer.writerow([
            e.date_of_joining, e.employee_id, e.name, e.department, e.designation,
            e.branch, e.work_location, e.reporting_officer, e.personal_email_id,
        ])
    return response

@login_required
def edit_employee(request, employee_id):
    employee = get_object_or_404(Employee, employee_id=employee_id)
    if request.method == "POST":
        try:
            doj = request.POST.get("date_of_joining")
            if doj:
                employee.date_of_joining = datetime.strptime(doj, "%Y-%m-%d").date()
            employee.name = request.POST.get("name")
            employee.department = request.POST.get("department")
            employee.designation = request.POST.get("designation")
            employee.branch = request.POST.get("branch")
            employee.work_location = request.POST.get("work_location")
            employee.reporting_officer = request.POST.get("reporting_officer")
            employee.personal_email_id = request.POST.get("personal_email_id")
            employee.save()
            messages.success(request, "Employee details updated successfully.")
            return redirect("view_employee")
        except ValidationError as e:
            messages.error(request, f"Error updating employee: {e}")
    return render(request, "management/edit_employee.html", {"employee": employee})

@login_required
def bulk_import_employees(request):
    if request.method == "POST":
        csv_file = request.FILES.get("employee_csv")
        if not csv_file:
            messages.error(request, "No CSV file uploaded.")
            return redirect("add_employee")

        decoded_file = csv_file.read().decode("utf-8-sig").splitlines()
        reader = csv.DictReader(decoded_file)

        for row in reader:
            row = { (k or "").lower().strip(): (v.strip() if isinstance(v, str) else v) for k, v in row.items() }

            employee_id_raw = row.get("employee_id")
            employee_id = normalize_emp_id(employee_id_raw)
            date_of_joining = row.get("date_of_joining")
            name = row.get("name")
            work_location = row.get("work_location", "Default Location")
            reporting_officer = row.get("reporting_officer", "Unknown Officer")

            if not name or not date_of_joining or not employee_id_raw:
                messages.error(request, "Required fields are missing. Skipping row.")
                continue

            try:
                # Expecting DD-MM-YYYY in CSV
                date_of_joining = datetime.strptime(date_of_joining, "%d-%m-%Y").date()
            except ValueError:
                messages.error(request, f"Invalid date format for Employee ID {employee_id_raw}. Skipping row.")
                continue

            if not Employee.objects.filter(employee_id=employee_id).exists():
                try:
                    Employee.objects.create(
                        date_of_joining=date_of_joining,
                        employee_id=employee_id,
                        name=name,
                        department=row.get("department"),
                        designation=row.get("designation"),
                        branch=row.get("branch"),
                        work_location=work_location,
                        reporting_officer=reporting_officer,
                        personal_email_id=row.get("personal_email_id"),
                    )
                except IntegrityError as e:
                    messages.error(request, f"Error saving Employee ID {employee_id}: {str(e)}")
            else:
                messages.warning(request, f"Employee ID {employee_id} already exists. Skipping row.")

        messages.success(request, "Bulk import completed successfully.")
        return redirect("view_employee")

    return redirect("add_employee")

@login_required
def exit_employee(request):
    employees_list = Employee.objects.filter(exited=False)

    department = request.GET.get("department")
    designation = request.GET.get("designation")
    branch = request.GET.get("branch")
    search_query = request.GET.get("search")

    if department:
        employees_list = employees_list.filter(department=department)
    if designation:
        employees_list = employees_list.filter(designation=designation)
    if branch:
        employees_list = employees_list.filter(branch=branch)
    if search_query:
        employees_list = employees_list.filter(
            Q(name__icontains=search_query) | Q(employee_id__icontains=search_query)
        )

    paginator = Paginator(employees_list.order_by("id"), 20)
    page_number = request.GET.get("page")
    employees = paginator.get_page(page_number)

    context = {
        "employees": employees,
        "departments": Employee.objects.values_list("department", flat=True).distinct(),
        "designations": Employee.objects.values_list("designation", flat=True).distinct(),
        "branches": Employee.objects.values_list("branch", flat=True).distinct(),
    }
    return render(request, "management/exit_employee.html", context)

@login_required
def confirm_exit_employee(request, employee_id):
    employee = get_object_or_404(Employee, employee_id=employee_id)
    if request.method == "POST":
        employee.exited = True
        employee.save()
        messages.success(request, f"Employee {employee.employee_id} has been exited.")
        return redirect("exit_employee")
    return render(request, "management/confirm_exit_employee.html", {"employee": employee})

@login_required
def exit_tracker(request):
    exited_employees = Employee.objects.filter(exited=True).order_by("id")
    paginator = Paginator(exited_employees, 20)
    page_number = request.GET.get("page")
    employees = paginator.get_page(page_number)
    return render(request, "management/exit_tracker.html", {"employees": employees})

@login_required
def restore_employee(request, employee_id):
    employee = get_object_or_404(Employee, employee_id=employee_id)
    if request.method == "POST":
        employee.exited = False
        employee.save()
        messages.success(request, f"Employee {employee.employee_id} has been restored.")
        return redirect("exit_tracker")
    return render(request, "management/restore_employee.html", {"employee": employee})

# ---------------------------------------------------------------------------
# Asset management shells
# ---------------------------------------------------------------------------

@login_required
def asset_management(request):
    return render(request, "management/asset_management.html")

@login_required
def add_asset(request):
    return render(request, "management/add_asset.html")

@login_required
def view_asset(request):
    return render(request, "management/view_asset.html")

@login_required
def add_hardware(request):
    return render(request, "management/add_hardware.html")

@login_required
def add_accessories(request):
    return render(request, "management/add_accessories.html")

@login_required
def add_communication_devices(request):
    return render(request, "management/add_communication_devices.html")

# ---------------------------------------------------------------------------
# Laptop
# ---------------------------------------------------------------------------

@login_required
def add_laptop(request):
    if request.method == "POST":
        form = LaptopForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_laptops")
    else:
        form = LaptopForm()
    return render(request, "management/add_laptop.html", {"form": form})

@login_required
def view_laptops(request):
    search_query = request.GET.get("search", "")
    qs = Laptop.objects.all()
    if search_query:
        qs = qs.filter(serial_number__icontains=search_query)

    laptops_count = qs.count()
    paginator = Paginator(qs.order_by("id"), 20)
    page = paginator.get_page(request.GET.get("page"))

    per_page = page.paginator.per_page
    start_index = (page.number - 1) * per_page
    laptops_with_serial_number = []
    for idx, laptop in enumerate(page.object_list):
        laptop.serial_number_display = start_index + idx + 1
        laptops_with_serial_number.append(laptop)

    return render(request, "management/view_laptops.html", {
        "laptops": page,
        "laptops_with_serial_number": laptops_with_serial_number,
        "search_query": search_query,
        "laptops_count": laptops_count,
    })

@login_required
def edit_laptop(request, laptop_id):
    laptop = get_object_or_404(Laptop, pk=laptop_id)
    if request.method == "POST":
        form = LaptopForm(request.POST, instance=laptop)
        if form.is_valid():
            form.save()
            return redirect("view_laptops")
    else:
        form = LaptopForm(instance=laptop)
    return render(request, "management/edit_laptop.html", {"form": form})

@login_required
def delete_laptop(request, laptop_id):
    laptop = get_object_or_404(Laptop, pk=laptop_id)
    if request.method == "POST":
        laptop.delete()
        return redirect("view_laptops")
    return render(request, "management/delete_laptop.html", {"laptop": laptop})

# ---------------------------------------------------------------------------
# MacBook
# ---------------------------------------------------------------------------

@login_required
def add_macbook(request):
    if request.method == "POST":
        form = MacBookForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_macbooks")
    else:
        form = MacBookForm()
    return render(request, "management/add_macbook.html", {"form": form})

@login_required
def view_macbooks(request):
    search_query = request.GET.get("search", "")
    qs = MacBook.objects.all()
    if search_query:
        qs = qs.filter(serial_number__icontains=search_query)

    paginator = Paginator(qs.order_by("id"), 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_macbooks.html", {
        "macbooks": page,
        "assets": page,
        "search_query": search_query,
    })

@login_required
def edit_macbook(request, macbook_id):
    macbook = get_object_or_404(MacBook, pk=macbook_id)
    if request.method == "POST":
        form = MacBookForm(request.POST, instance=macbook)
        if form.is_valid():
            form.save()
            return redirect("view_macbooks")
    else:
        form = MacBookForm(instance=macbook)
    return render(request, "management/edit_macbook.html", {"form": form})

@login_required
def delete_macbook(request, macbook_id):
    macbook = get_object_or_404(MacBook, pk=macbook_id)
    if request.method == "POST":
        macbook.delete()
        return redirect("view_macbooks")
    return render(request, "management/delete_macbook.html", {"macbook": macbook})

# ---------------------------------------------------------------------------
# Desktop
# ---------------------------------------------------------------------------

@login_required
def view_desktops(request):
    search_query = request.GET.get("search", "")
    qs = Desktop.objects.all()
    if search_query:
        qs = qs.filter(serial_number__icontains=search_query)

    desktops_count = qs.count()
    paginator = Paginator(qs.order_by("id"), 10)
    page = paginator.get_page(request.GET.get("page"))

    return render(request, "management/view_desktops.html", {
        "desktops": page,
        "search_query": search_query,
        "desktops_count": desktops_count,
    })

@login_required
def add_desktop(request):
    if request.method == "POST":
        form = DesktopForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_desktops")
    else:
        form = DesktopForm()
    return render(request, "management/add_desktop.html", {"form": form})

@login_required
def edit_desktop(request, desktop_id):
    desktop = get_object_or_404(Desktop, pk=desktop_id)
    if request.method == "POST":
        form = DesktopForm(request.POST, instance=desktop)
        if form.is_valid():
            form.save()
            return redirect("view_desktops")
    else:
        form = DesktopForm(instance=desktop)
    return render(request, "management/edit_desktop.html", {"form": form})

@login_required
def delete_desktop(request, desktop_id):
    desktop = get_object_or_404(Desktop, pk=desktop_id)
    if request.method == "POST":
        desktop.delete()
        return redirect("view_desktops")
    return render(request, "management/delete_desktop.html", {"desktop": desktop})

# ---------------------------------------------------------------------------
# Printer
# ---------------------------------------------------------------------------

@login_required
def view_printers(request):
    search_query = request.GET.get("search", "")
    qs = Printer.objects.all()
    if search_query:
        qs = qs.filter(serial_number__icontains=search_query)

    printers_count = qs.count()
    paginator = Paginator(qs.order_by("id"), 10)
    page = paginator.get_page(request.GET.get("page"))

    return render(request, "management/view_printers.html", {
        "printers": page,
        "search_query": search_query,
        "printers_count": printers_count,
    })

@login_required
def add_printer(request):
    if request.method == "POST":
        form = PrinterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_printers")
        messages.error(request, "Please correct the errors below.")
    else:
        form = PrinterForm()
    return render(request, "management/add_printer.html", {"form": form})

@login_required
def edit_printer(request, printer_id):
    printer = get_object_or_404(Printer, pk=printer_id)
    if request.method == "POST":
        form = PrinterForm(request.POST, instance=printer)
        if form.is_valid():
            form.save()
            return redirect("view_printers")
    else:
        form = PrinterForm(instance=printer)
    return render(request, "management/edit_printer.html", {"form": form})

@login_required
def delete_printer(request, printer_id):
    printer = get_object_or_404(Printer, pk=printer_id)
    if request.method == "POST":
        printer.delete()
        return redirect("view_printers")
    return render(request, "management/delete_printer.html", {"printer": printer})

# ---------------------------------------------------------------------------
# iPad
# ---------------------------------------------------------------------------

@login_required
def view_ipads(request):
    qs = iPad.objects.all().order_by("id")
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_ipads.html", {"ipads": page})

@login_required
def add_ipad(request):
    if request.method == "POST":
        form = iPadForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_ipads")
    else:
        form = iPadForm()
    return render(request, "management/add_ipad.html", {"form": form})

@login_required
def edit_ipad(request, ipad_id):
    ipad = get_object_or_404(iPad, pk=ipad_id)
    if request.method == "POST":
        form = iPadForm(request.POST, instance=ipad)
        if form.is_valid():
            form.save()
            return redirect("view_ipads")
    else:
        form = iPadForm(instance=ipad)
    return render(request, "management/edit_ipad.html", {"form": form})

@login_required
def delete_ipad(request, ipad_id):
    ipad = get_object_or_404(iPad, pk=ipad_id)
    if request.method == "POST":
        ipad.delete()
        return redirect("view_ipads")
    return render(request, "management/delete_ipad.html", {"ipad": ipad})

# ---------------------------------------------------------------------------
# iPhone
# ---------------------------------------------------------------------------

@login_required
def view_iphones(request):
    qs = iPhone.objects.all().order_by("id")
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_iphones.html", {"iphones": page})

@login_required
def add_iphone(request):
    if request.method == "POST":
        form = iPhoneForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "iPhone added successfully!")
            return redirect("view_iphones")
    else:
        form = iPhoneForm()
    return render(request, "management/add_iphone.html", {"form": form})

@login_required
def edit_iphone(request, iphone_id):
    phone = get_object_or_404(iPhone, pk=iphone_id)
    if request.method == "POST":
        form = iPhoneForm(request.POST, instance=phone)
        if form.is_valid():
            form.save()
            return redirect("view_iphones")
    else:
        form = iPhoneForm(instance=phone)
    return render(request, "management/edit_iphone.html", {"form": form})

@login_required
def delete_iphone(request, iphone_id):
    phone = get_object_or_404(iPhone, pk=iphone_id)
    if request.method == "POST":
        phone.delete()
        return redirect("view_iphones")
    return render(request, "management/delete_iphone.html", {"iphone": phone})

# ---------------------------------------------------------------------------
# Smartphone
# ---------------------------------------------------------------------------

@login_required
def view_smartphones(request):
    search_query = request.GET.get("search", "")
    qs = Smartphone.objects.all()
    if search_query:
        qs = qs.filter(
            Q(serial_number__icontains=search_query) |
            Q(imei_no1__icontains=search_query) |
            Q(imei_no2__icontains=search_query)
        )
    smartphones_count = qs.count()
    paginator = Paginator(qs.order_by("id"), 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_smartphones.html", {
        "smartphones": page,
        "search_query": search_query,
        "smartphones_count": smartphones_count,
    })

@login_required
def add_smartphone(request):
    if request.method == "POST":
        form = SmartphoneForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_smartphones")
    else:
        form = SmartphoneForm()
    return render(request, "management/add_smartphone.html", {"form": form})

@login_required
def edit_smartphone(request, smartphone_id):
    phone = get_object_or_404(Smartphone, pk=smartphone_id)
    if request.method == "POST":
        form = SmartphoneForm(request.POST, instance=phone)
        if form.is_valid():
            form.save()
            return redirect("view_smartphones")
    else:
        form = SmartphoneForm(instance=phone)
    return render(request, "management/edit_smartphone.html", {"form": form})

@login_required
def delete_smartphone(request, smartphone_id):
    phone = get_object_or_404(Smartphone, pk=smartphone_id)
    if request.method == "POST":
        phone.delete()
        return redirect("view_smartphones")
    return render(request, "management/delete_smartphone.html", {"smartphone": phone})

# ---------------------------------------------------------------------------
# KeypadPhone
# ---------------------------------------------------------------------------

@login_required
def view_keypadphones(request):
    qs = KeypadPhone.objects.all().order_by("id")
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_keypadphones.html", {"keypadphones": page})

@login_required
def add_keypadphone(request):
    if request.method == "POST":
        form = KeypadPhoneForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_keypadphones")
    else:
        form = KeypadPhoneForm()
    return render(request, "management/add_keypadphone.html", {"form": form})

@login_required
def edit_keypadphone(request, keypadphone_id):
    device = get_object_or_404(KeypadPhone, pk=keypadphone_id)
    if request.method == "POST":
        form = KeypadPhoneForm(request.POST, instance=device)
        if form.is_valid():
            form.save()
            return redirect("view_keypadphones")
    else:
        form = KeypadPhoneForm(instance=device)
    return render(request, "management/edit_keypadphone.html", {"form": form})

@login_required
def delete_keypadphone(request, keypadphone_id):
    device = get_object_or_404(KeypadPhone, pk=keypadphone_id)
    if request.method == "POST":
        device.delete()
        return redirect("view_keypadphones")
    return render(request, "management/delete_keypadphone.html", {"keypadphone": device})

# ---------------------------------------------------------------------------
# Accessories: Headset / Keyboard / Mouse
# ---------------------------------------------------------------------------

@login_required
def view_headsets(request):
    search_query = request.GET.get("search", "")
    qs = Headset.objects.all()
    if search_query:
        qs = qs.filter(serial_number__icontains=search_query)
    count = qs.count()
    paginator = Paginator(qs.order_by("id"), 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_headsets.html", {
        "headsets": page,
        "search_query": search_query,
        "headsets_count": count,
    })

@login_required
def add_headset(request):
    if request.method == "POST":
        form = HeadsetForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_headsets")
    else:
        form = HeadsetForm()
    return render(request, "management/add_headset.html", {"form": form})

@login_required
def edit_headset(request, headset_id):
    device = get_object_or_404(Headset, pk=headset_id)
    if request.method == "POST":
        form = HeadsetForm(request.POST, instance=device)
        if form.is_valid():
            form.save()
            return redirect("view_headsets")
    else:
        form = HeadsetForm(instance=device)
    return render(request, "management/edit_headset.html", {"form": form})

@login_required
def delete_headset(request, headset_id):
    device = get_object_or_404(Headset, pk=headset_id)
    if request.method == "POST":
        device.delete()
        return redirect("view_headsets")
    return render(request, "management/delete_headset.html", {"headset": device})

@login_required
def view_keyboards(request):
    qs = Keyboard.objects.all().order_by("id")
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_keyboards.html", {"keyboards": page})

@login_required
def add_keyboard(request):
    if request.method == "POST":
        form = KeyboardForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_keyboards")
    else:
        form = KeyboardForm()
    return render(request, "management/add_keyboard.html", {"form": form})

@login_required
def edit_keyboard(request, keyboard_id):
    device = get_object_or_404(Keyboard, pk=keyboard_id)
    if request.method == "POST":
        form = KeyboardForm(request.POST, instance=device)
        if form.is_valid():
            form.save()
            return redirect("view_keyboards")
    else:
        form = KeyboardForm(instance=device)
    return render(request, "management/edit_keyboard.html", {"form": form})

@login_required
def delete_keyboard(request, keyboard_id):
    device = get_object_or_404(Keyboard, pk=keyboard_id)
    if request.method == "POST":
        device.delete()
        return redirect("view_keyboards")
    return render(request, "management/delete_keyboard.html", {"keyboard": device})

@login_required
def view_mice(request):
    qs = Mouse.objects.all().order_by("id")
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_mice.html", {"mice": page})

@login_required
def add_mouse(request):
    if request.method == "POST":
        form = MouseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_mice")
    else:
        form = MouseForm()
    return render(request, "management/add_mouse.html", {"form": form})

@login_required
def edit_mouse(request, mouse_id):
    device = get_object_or_404(Mouse, pk=mouse_id)
    if request.method == "POST":
        form = MouseForm(request.POST, instance=device)
        if form.is_valid():
            form.save()
            return redirect("view_mice")
    else:
        form = MouseForm(instance=device)
    return render(request, "management/edit_mouse.html", {"form": form})

@login_required
def delete_mouse(request, mouse_id):
    device = get_object_or_404(Mouse, pk=mouse_id)
    if request.method == "POST":
        device.delete()
        return redirect("view_mice")
    return render(request, "management/delete_mouse.html", {"mouse": device})

# ---------------------------------------------------------------------------
# Storage & Adapters: Pendrive / HardDisk / LanAdapter
# ---------------------------------------------------------------------------

@login_required
def view_pendrives(request):
    qs = Pendrive.objects.all().order_by("id")
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_pendrives.html", {"pendrives": page})

@login_required
def add_pendrive(request):
    if request.method == "POST":
        form = PendriveForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_pendrives")
    else:
        form = PendriveForm()
    return render(request, "management/add_pendrive.html", {"form": form})

@login_required
def edit_pendrive(request, pendrive_id):
    device = get_object_or_404(Pendrive, pk=pendrive_id)
    if request.method == "POST":
        form = PendriveForm(request.POST, instance=device)
        if form.is_valid():
            form.save()
            return redirect("view_pendrives")
    else:
        form = PendriveForm(instance=device)
    return render(request, "management/edit_pendrive.html", {"form": form})

@login_required
def delete_pendrive(request, pendrive_id):
    device = get_object_or_404(Pendrive, pk=pendrive_id)
    if request.method == "POST":
        device.delete()
        return redirect("view_pendrives")
    return render(request, "management/delete_pendrive.html", {"pendrive": device})

@login_required
def view_harddisks(request):
    qs = HardDisk.objects.all().order_by("id")
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_harddisks.html", {"harddisks": page})

@login_required
def add_harddisk(request):
    if request.method == "POST":
        form = HardDiskForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_harddisks")
    else:
        form = HardDiskForm()
    return render(request, "management/add_harddisk.html", {"form": form})

@login_required
def edit_harddisk(request, harddisk_id):
    device = get_object_or_404(HardDisk, pk=harddisk_id)
    if request.method == "POST":
        form = HardDiskForm(request.POST, instance=device)
        if form.is_valid():
            form.save()
            return redirect("view_harddisks")
    else:
        form = HardDiskForm(instance=device)
    return render(request, "management/edit_harddisk.html", {"form": form})

@login_required
def delete_harddisk(request, harddisk_id):
    device = get_object_or_404(HardDisk, pk=harddisk_id)
    if request.method == "POST":
        device.delete()
        return redirect("view_harddisks")
    return render(request, "management/delete_harddisk.html", {"harddisk": device})

@login_required
def view_lanadapters(request):
    qs = LanAdapter.objects.all().order_by("id")
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_lanadapters.html", {"lanadapters": page})

@login_required
def add_lanadapter(request):
    if request.method == "POST":
        form = LanAdapterForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_lanadapters")
        messages.error(request, "Please correct the errors below.")
    else:
        form = LanAdapterForm()
    return render(request, "management/add_lanadapter.html", {"form": form})

@login_required
def edit_lanadapter(request, lanadapter_id):
    device = get_object_or_404(LanAdapter, pk=lanadapter_id)
    if request.method == "POST":
        form = LanAdapterForm(request.POST, instance=device)
        if form.is_valid():
            form.save()
            return redirect("view_lanadapters")
    else:
        form = LanAdapterForm(instance=device)
    return render(request, "management/edit_lanadapter.html", {"form": form})

@login_required
def delete_lanadapter(request, lanadapter_id):
    device = get_object_or_404(LanAdapter, pk=lanadapter_id)
    if request.method == "POST":
        device.delete()
        return redirect("view_lanadapters")
    return render(request, "management/delete_lanadapter.html", {"lanadapter": device})

# ---------------------------------------------------------------------------
# SIM
# ---------------------------------------------------------------------------

@login_required
def view_sims(request):
    qs = SIM.objects.all().order_by("id")
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_sims.html", {"sims": page})

@login_required
def add_sim(request):
    if request.method == "POST":
        form = SIMForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_sims")
    else:
        form = SIMForm()
    return render(request, "management/add_sim.html", {"form": form})

@login_required
def edit_sim(request, sim_id):
    sim = get_object_or_404(SIM, pk=sim_id)
    if request.method == "POST":
        form = SIMForm(request.POST, instance=sim)
        if form.is_valid():
            form.save()
            return redirect("view_sims")
    else:
        form = SIMForm(instance=sim)
    return render(request, "management/edit_sim.html", {"form": form})

@login_required
def delete_sim(request, sim_id):
    sim = get_object_or_404(SIM, pk=sim_id)
    if request.method == "POST":
        sim.delete()
        return redirect("view_sims")
    return render(request, "management/delete_sim.html", {"sim": sim})

# ---------------------------------------------------------------------------
# RentalAsset
# ---------------------------------------------------------------------------

@login_required
def view_rental_assets(request):
    qs = RentalAsset.objects.all().order_by("id")
    paginator = Paginator(qs, 10)
    page = paginator.get_page(request.GET.get("page"))
    return render(request, "management/view_rental_assets.html", {"rental_assets": page})

@login_required
def add_rental_asset(request):
    if request.method == "POST":
        form = RentalAssetForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("view_rental_assets")
    else:
        form = RentalAssetForm()
    return render(request, "management/add_rental_asset.html", {"form": form})

@login_required
def edit_rental_asset(request, rental_asset_id):
    ra = get_object_or_404(RentalAsset, pk=rental_asset_id)
    if request.method == "POST":
        form = RentalAssetForm(request.POST, instance=ra)
        if form.is_valid():
            form.save()
            return redirect("view_rental_assets")
    else:
        form = RentalAssetForm(instance=ra)
    return render(request, "management/edit_rental_asset.html", {"form": form})

@login_required
def delete_rental_asset(request, rental_asset_id):
    ra = get_object_or_404(RentalAsset, pk=rental_asset_id)
    if request.method == "POST":
        ra.delete()
        return redirect("view_rental_assets")
    return render(request, "management/delete_rental_asset.html", {"rental_asset": ra})

# ---------------------------------------------------------------------------
# Assets: totals / free / assign
# ---------------------------------------------------------------------------

@login_required
def total_assets(request):
    asset_type = request.GET.get("asset_type", "Laptop")
    brand_filter = request.GET.get("brand", "")

    asset_model = ASSET_MODELS.get(asset_type, Laptop)
    has_brand_field = hasattr(asset_model, "brand")

    if has_brand_field and brand_filter:
        assets = asset_model.objects.filter(brand=brand_filter)
    else:
        assets = asset_model.objects.all()

    brands = asset_model.objects.values_list("brand", flat=True).distinct() if has_brand_field else []

    paginator = Paginator(assets.order_by("id"), 5)
    page = paginator.get_page(request.GET.get("page"))

    context = {
        "asset_type": asset_type,
        "brands": brands if has_brand_field else None,
        "selected_brand": brand_filter,
        "page_obj": page,
    }
    return render(request, "management/total_assets.html", context)

@login_required
def free_assets(request):
    asset_types = list(ASSET_MODELS.keys())

    field_map = {
        "Laptop": ["serial_number", "brand", "processor", "ram_capacity", "storage", "inch", "date_of_purchase"],
        "MacBook": ["serial_number", "brand", "processor", "ram_capacity", "storage", "inch", "date_of_purchase"],
        "Desktop": ["serial_number", "brand", "processor", "ram_capacity", "storage", "inch", "date_of_purchase"],
        "Printer": ["serial_number", "brand", "model", "date_of_purchase"],
        "iPad": ["serial_number", "brand", "processor", "ram_capacity", "storage", "inch", "date_of_purchase"],
        "iPhone": ["serial_number", "mobile", "imei_no1", "imei_no2", "date_of_purchase"],
        "Smartphone": ["serial_number", "mobile", "imei_no1", "imei_no2", "date_of_purchase"],
        "KeypadPhone": ["serial_number", "mobile", "imei_no1", "imei_no2", "date_of_purchase"],
        "Headset": ["serial_number", "brand", "date_of_purchase"],
        "Keyboard": ["serial_number", "brand", "date_of_purchase"],
        "Mouse": ["serial_number", "brand", "date_of_purchase"],
        "Pendrive": ["serial_number", "brand", "storage", "date_of_purchase"],
        "HardDisk": ["serial_number", "brand", "storage", "date_of_purchase"],
        "LanAdapter": ["serial_number", "brand", "date_of_purchase"],
        "SIM": ["sim_number", "sim_connection", "sim_status", "availability", "remarks"],
        "RentalAsset": ["serial_number", "rental_laptop_brand", "processor", "ram_capacity", "storage", "inch", "date_of_purchase"],
    }

    asset_type = request.GET.get("asset_type", "Laptop")
    model = ASSET_MODELS.get(asset_type, Laptop)
    fields = field_map.get(asset_type, ["serial_number", "brand"])
    headers = [f.replace("_", " ").capitalize() for f in fields]

    assets = model.objects.filter(employee__isnull=True)

    search_query = request.GET.get("search", "").strip()
    if search_query:
        q = Q()
        for f in fields:
            q |= Q(**{f"{f}__icontains": search_query})
        assets = assets.filter(q)

    paginator = Paginator(assets.order_by("id"), 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    rows = []
    for asset in page_obj:
        rows.append({"data": [getattr(asset, f, "") for f in fields], "id": asset.id})

    context = {
        "asset_type": asset_type,
        "page_obj": page_obj,
        "field_headers": headers,
        "asset_rows": rows,
        "search_query": search_query,
        "asset_types": asset_types,
    }
    return render(request, "management/free_assets.html", context)

@login_required
def assign_asset(request):
    return render(request, "management/assign_asset.html")

@login_required
def assign_asset_to_employee(request, asset_id):
    asset_type = request.GET.get("asset_type")
    if not asset_type:
        raise Http404("Asset type is missing")

    asset_model = ASSET_MODELS.get(asset_type)
    if not asset_model:
        raise Http404(f"Asset type '{asset_type}' is not recognized.")

    asset = get_object_or_404(asset_model, id=asset_id)

    employees = Employee.objects.filter(exited=False).order_by("id")
    unique_departments = employees.values_list("department", flat=True).distinct()
    unique_locations = employees.values_list("work_location", flat=True).distinct()

    search_name = request.GET.get("search_name", "").strip()
    department_filter = request.GET.get("department_filter", "").strip()
    location_filter = request.GET.get("location_filter", "").strip()

    if search_name:
        employees = employees.filter(name__icontains=search_name)
    if department_filter:
        employees = employees.filter(department=department_filter)
    if location_filter:
        employees = employees.filter(work_location=location_filter)

    paginator = Paginator(employees, 30)
    employees_page = paginator.get_page(request.GET.get("page"))

    if request.method == "POST":
        employee_id = request.POST.get("employee_id")
        employee = get_object_or_404(Employee, id=employee_id)
        asset.employee = employee
        asset.save()
        messages.success(request, f"{asset_type} assigned to {employee.name}.")
        return redirect("assigned_assets")

    return render(request, "management/assign_asset_to_employee.html", {
        "asset": asset,
        "employees": employees_page,
        "asset_type": asset_type,
        "search_name": search_name,
        "department_filter": department_filter,
        "location_filter": location_filter,
        "unique_departments": unique_departments,
        "unique_locations": unique_locations,
    })

@login_required
def search_employee(request):
    query = request.GET.get("query", "")
    if query:
        employees = Employee.objects.filter(
            Q(name__icontains=query) | Q(employee_id__icontains=query)
        )
        results = [{"id": e.id, "name": e.name, "employee_id": e.employee_id} for e in employees]
        return JsonResponse({"results": results})
    return JsonResponse({"results": []})

@login_required
def assigned_employee_assets(request, employee_id):
    employee = get_object_or_404(Employee, id=employee_id)

    asset_models = [
        ("Laptop", Laptop, ["serial_number", "brand", "date_of_purchase", "warranty_date", "status"]),
        ("MacBook", MacBook, ["serial_number", "brand", "date_of_purchase", "warranty_date", "status"]),
        ("Desktop", Desktop, ["serial_number", "brand", "date_of_purchase", "warranty_date", "status"]),
        ("Printer", Printer, ["serial_number", "brand", "date_of_purchase", "warranty_date", "status"]),
        ("iPad", iPad, ["serial_number", "brand", "date_of_purchase", "warranty_date", "status"]),
        ("iPhone", iPhone, ["serial_number", "mobile", "imei_no1", "imei_no2", "date_of_purchase", "warranty_date", "mobile_status"]),
        ("Smartphone", Smartphone, ["serial_number", "mobile", "imei_no1", "imei_no2", "date_of_purchase", "warranty_date", "mobile_status"]),
        ("KeypadPhone", KeypadPhone, ["serial_number", "mobile", "imei_no1", "imei_no2", "date_of_purchase", "warranty_date", "mobile_status"]),
        ("Headset", Headset, ["serial_number", "brand", "date_of_purchase", "warranty_date", "headset_status"]),
        ("Keyboard", Keyboard, ["serial_number", "brand", "date_of_purchase", "warranty_date", "keyboard_status"]),
        ("Mouse", Mouse, ["serial_number", "brand", "date_of_purchase", "warranty_date", "mouse_status"]),
        ("Pendrive", Pendrive, ["serial_number", "brand", "storage", "date_of_purchase", "warranty_date", "pendrive_status"]),
        ("HardDisk", HardDisk, ["serial_number", "brand", "storage", "date_of_purchase", "warranty_date", "hard_disk_status"]),
        ("LanAdapter", LanAdapter, ["serial_number", "brand", "date_of_purchase", "warranty_date", "lan_adapter_status"]),
        ("SIM", SIM, ["sim_number", "sim_connection", "sim_status", "availability", "remarks"]),
    ]

    selected_type = request.GET.get("asset_type")
    items = []
    for atype, model, fields in asset_models:
        if selected_type and selected_type != atype:
            continue
        for row in model.objects.filter(employee=employee).values(*fields):
            row["asset_type"] = atype
            items.append(row)

    paginator = Paginator(items, 5)
    page_obj = paginator.get_page(request.GET.get("page"))

    # Only show types that employee actually has
    assigned_types = []
    for atype, model, _ in asset_models:
        if model.objects.filter(employee=employee).exists():
            assigned_types.append(atype)

    return render(request, "management/assigned_employee_assets.html", {
        "employee": employee,
        "page_obj": page_obj,
        "asset_types": assigned_types,
        "selected_type": selected_type,
    })

@login_required
def assigned_assets(request):
    # Filters
    asset_type_filter = request.GET.get("asset_type")
    department_filter = request.GET.get("department")
    search_query = request.GET.get("search")

    # Handle unassign
    if request.method == "POST" and "unassign" in request.POST:
        asset_id = request.POST.get("asset_id")
        asset_type = request.POST.get("asset_type")
        model = ASSET_MODELS.get(asset_type)
        if not model:
            messages.error(request, "Invalid asset type provided.")
            return redirect("assigned_assets")
        try:
            asset = model.objects.get(id=asset_id)
            asset.employee = None
            asset.save()
            messages.success(request, f"{asset_type} asset unassigned successfully.")
        except model.DoesNotExist:
            messages.error(request, f"{asset_type} asset not found.")
        return redirect("assigned_assets")

    # Build results
    assets = []
    models_to_scan = [asset_type_filter] if asset_type_filter and asset_type_filter != "All" else ASSET_MODELS.keys()

    for model_name in models_to_scan:
        model = ASSET_MODELS.get(model_name)
        if not model:
            continue
        qs = model.objects.filter(employee__isnull=False).select_related("employee")
        if department_filter:
            qs = qs.filter(employee__department=department_filter)
        if search_query:
            qs = qs.filter(
                Q(employee__name__icontains=search_query) |
                Q(employee__employee_id__icontains=search_query)
            )
        for asset in qs:
            asset.asset_type = model_name
            # Show all model fields except id and employee
            asset.fields = {
                f.verbose_name: getattr(asset, f.name)
                for f in model._meta.fields if f.name not in ["id", "employee"]
            }
            assets.append(asset)

    paginator = Paginator(assets, 50)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(request, "management/assigned_assets.html", {
        "assets": page_obj,
        "departments": Employee.objects.values_list("department", flat=True).distinct(),
        "asset_types": ["All"] + list(ASSET_MODELS.keys()),
        "selected_asset_type": asset_type_filter,
        "selected_department": department_filter,
        "search_query": search_query,
    })

@login_required
def unassign_asset(request, asset_id, asset_type):
    model = ASSET_MODELS.get(asset_type)
    if not model:
        raise Http404(f"Invalid asset type: {asset_type}")

    asset = get_object_or_404(model, id=asset_id)
    if request.method == "POST":
        asset.employee = None
        asset.save()
        return redirect("assigned_assets")

    return render(request, "management/confirm_unassign.html", {"asset": asset})

def export_assigned_assets_csv(assets):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="assigned_assets.csv"'
    writer = csv.writer(response)
    writer.writerow(["Asset Type", "Serial Number", "Brand", "Employee Name", "Department"])
    for asset in assets:
        writer.writerow([
            asset.__class__.__name__,
            getattr(asset, "serial_number", ""),
            getattr(asset, "brand", ""),
            asset.employee.name if asset.employee else "",
            asset.employee.department if asset.employee else "",
        ])
    return response

# ---------------------------------------------------------------------------
# Finance / Invoices
# ---------------------------------------------------------------------------

@login_required
def finance_management(request):
    return render(request, "management/finance_management.html")

def calculate_pending_amount():
    return Invoice.objects.filter(status="Pending").aggregate(total_amount=Sum("amount"))["total_amount"] or 0

def calculate_overdue_amount():
    return Invoice.objects.filter(status="Overdue").aggregate(total_amount=Sum("amount"))["total_amount"] or 0

@login_required
def finance_module(request):
    total_amount = Invoice.objects.aggregate(total_amount=Sum("amount"))["total_amount"] or 0
    total_paid_amount = Invoice.objects.filter(status="Paid").aggregate(total_paid_amount=Sum("amount"))["total_paid_amount"] or 0
    pending_amount = calculate_pending_amount()
    overdue_amount = calculate_overdue_amount()
    context = {
        "total_amount": total_amount,
        "total_paid_amount": total_paid_amount,
        "pending_amount": pending_amount,
        "overdue_amount": overdue_amount,
    }
    return render(request, "management/finance_module.html", context)

@login_required
def invoice_list(request):
    invoices = Invoice.objects.all().order_by("id")

    purchase_date_from = request.GET.get("purchase_date_from")
    purchase_date_to = request.GET.get("purchase_date_to")
    invoice_number = request.GET.get("invoice_number")
    vendor = request.GET.get("vendor")
    department = request.GET.get("department")
    status = request.GET.get("status")

    if purchase_date_from and purchase_date_from != "None":
        invoices = invoices.filter(purchase_date__gte=purchase_date_from)
    if purchase_date_to and purchase_date_to != "None":
        invoices = invoices.filter(purchase_date__lte=purchase_date_to)
    if invoice_number and invoice_number != "None":
        invoices = invoices.filter(invoice_number__icontains=invoice_number)
    if vendor and vendor != "None":
        invoices = invoices.filter(vendor__icontains=vendor)
    if department and department != "None":
        invoices = invoices.filter(department__icontains=department)
    if status and status != "None":
        invoices = invoices.filter(status__iexact=status)

    paginator = Paginator(invoices, 50)
    page_obj = paginator.get_page(request.GET.get("page"))

    context = {
        "page_obj": page_obj,
        "purchase_date_from": purchase_date_from,
        "purchase_date_to": purchase_date_to,
        "invoice_number": invoice_number,
        "vendor": vendor,
        "department": department,
        "status": status,
    }
    return render(request, "management/invoice_list.html", context)

@login_required
def add_invoice(request):
    if request.method == "POST":
        form = InvoiceForm(request.POST, request.FILES)
        if form.is_valid():
            invoice = form.save()
            return JsonResponse({"success": True, "amount": invoice.amount, "status": invoice.status})
        return JsonResponse({"success": False, "errors": form.errors})
    else:
        form = InvoiceForm()
    return render(request, "management/add_invoice.html", {"form": form})

@login_required
def edit_invoice(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    if request.method == "POST":
        form = InvoiceForm(request.POST, request.FILES, instance=invoice)
        if form.is_valid():
            form.save()
            return redirect("invoice_list")
    else:
        form = InvoiceForm(instance=invoice)
    return render(request, "management/edit_invoice.html", {"form": form})

@login_required
def bulk_upload(request):
    if request.method == "POST":
        csv_file = request.FILES.get("csv_file")
        if not csv_file or not csv_file.name.endswith(".csv"):
            messages.error(request, "Please upload a CSV file.")
            return redirect("invoice_list")

        decoded_file = csv_file.read().decode("utf-8").splitlines()
        reader = csv.DictReader(decoded_file)
        date_formats = ["%Y-%m-%d", "%d-%m-%Y"]

        for row in reader:
            try:
                for df in ["requested_date", "purchase_date", "next_payment_date"]:
                    val = row.get(df)
                    if not val:
                        row[df] = None
                        continue
                    for fmt in date_formats:
                        try:
                            row[df] = datetime.strptime(val, fmt).date()
                            break
                        except ValueError:
                            continue
                    else:
                        messages.error(request, f"Invalid date format for {df} in row: {row}")
                        return redirect("invoice_list")

                invoice_file_path = row.get("invoice_file")
                saved_path = None
                if invoice_file_path:
                    if os.path.exists(invoice_file_path):
                        with open(invoice_file_path, "rb") as f:
                            file_content = ContentFile(f.read())
                            invoice_file_name = os.path.basename(invoice_file_path)
                            saved_path = os.path.join("invoices", invoice_file_name)
                            dest_path = os.path.join(settings.MEDIA_ROOT, saved_path)
                            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                            with open(dest_path, "wb") as destination:
                                destination.write(file_content.read())
                    else:
                        messages.error(request, f"File {invoice_file_path} does not exist.")
                        return redirect("invoice_list")

                Invoice.objects.create(
                    requested_date=row.get("requested_date"),
                    purchase_date=row.get("purchase_date"),
                    vendor=row.get("vendor"),
                    product=row.get("product"),
                    quantity=int(row.get("quantity") or 0),
                    payment_method=row.get("payment_method"),
                    payment_type=row.get("payment_type") or None,
                    amount=float(row.get("amount") or 0),
                    status=row.get("status"),
                    reference_transaction_id=row.get("reference_transaction_id"),
                    invoice_number=row.get("invoice_number"),
                    next_payment_date=row.get("next_payment_date"),
                    department=row.get("department"),
                    invoice_file=saved_path,
                )
            except Exception as e:
                messages.error(request, f"Error in row {row}: {e}")
                return redirect("invoice_list")

        messages.success(request, "Invoices uploaded successfully.")
        return redirect("invoice_list")

    return render(request, "management/bulk_upload.html")

@login_required
def export_invoices(request):
    if request.method == "POST":
        selected_invoice_ids = request.POST.get("selected_invoice_ids", "")
        invoice_ids = [i for i in selected_invoice_ids.split(",") if i]

        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="invoices.csv"'
        writer = csv.writer(response)
        writer.writerow([
            "Requested Date", "Purchase Date", "Vendor", "Product", "Quantity",
            "Payment Method", "Payment Type", "Amount", "Status",
            "Reference/Transaction ID", "Invoice Number", "Next Payment Date",
            "Department", "Invoice File",
        ])

        invoices = Invoice.objects.filter(id__in=invoice_ids)
        for inv in invoices.values_list(
            "requested_date", "purchase_date", "vendor", "product", "quantity",
            "payment_method", "payment_type", "amount", "status",
            "reference_transaction_id", "invoice_number", "next_payment_date",
            "department", "invoice_file"
        ):
            writer.writerow(inv)
        return response

    # If GET, redirect to list
    return redirect("invoice_list")

@login_required
def delete_invoices(request):
    if request.method == "POST":
        invoice_ids = request.POST.get("invoice_ids", "")
        ids = [i for i in invoice_ids.split(",") if i]
        Invoice.objects.filter(pk__in=ids).delete()
        messages.success(request, "Selected invoices deleted successfully.")
        return redirect("invoice_list")
    return redirect("invoice_list")

# ---------------------------------------------------------------------------
# Reports (with CSV export options)
# ---------------------------------------------------------------------------

@login_required
def report(request):
    employees = Employee.objects.all().order_by("id")
    exited_employees = employees.filter(exited=True)

    export_type = request.GET.get("export")
    DEVICE_MODELS = ASSET_MODELS

    # Exports
    def export_to_csv(data, filename, fieldnames):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = f'attachment; filename="{filename}.csv"'
        writer = csv.DictWriter(response, fieldnames=fieldnames)
        writer.writeheader()
        for row in data:
            writer.writerow(row)
        return response

    if export_type == "employees":
        fieldnames = [
            "employee_id", "name", "department", "designation", "branch",
            "work_location", "reporting_officer", "personal_email_id", "date_of_joining"
        ]
        return export_to_csv(employees.values(*fieldnames), "employees", fieldnames)

    elif export_type == "exited_employees":
        # add optional exit date fields if exist in model
        fieldnames = [
            "employee_id", "name", "department", "designation", "branch",
            "work_location", "reporting_officer", "personal_email_id"
        ]
        # If your model has exit date field, include it
        if hasattr(Employee, "exit_date"):
            fieldnames.append("exit_date")
        elif hasattr(Employee, "date_of_exit"):
            fieldnames.append("date_of_exit")
        return export_to_csv(exited_employees.values(*fieldnames), "exited_employees", fieldnames)

    elif export_type == "total_assets":
        total_assets = {k: m.objects.count() for k, m in DEVICE_MODELS.items()}
        rows = [{"asset_type": k, "total_count": v} for k, v in total_assets.items()]
        return export_to_csv(rows, "total_assets", ["asset_type", "total_count"])

    elif export_type == "free_assets":
        free_assets = {k: m.objects.filter(employee__isnull=True).count() for k, m in DEVICE_MODELS.items()}
        rows = [{"asset_type": k, "free_count": v} for k, v in free_assets.items()]
        return export_to_csv(rows, "free_assets", ["asset_type", "free_count"])

    elif export_type == "assigned_assets":
        assigned_assets = {k: m.objects.filter(employee__isnull=False).count() for k, m in DEVICE_MODELS.items()}
        rows = [{"asset_type": k, "assigned_count": v} for k, v in assigned_assets.items()]
        return export_to_csv(rows, "assigned_assets", ["asset_type", "assigned_count"])

    # Charts / page data
    departments = employees.values_list("department", flat=True)
    department_counts = Counter(departments)

    active_employees = employees.filter(exited=False)
    active_department_counts = Counter(active_employees.values_list("department", flat=True))
    exited_department_counts = Counter(exited_employees.values_list("department", flat=True))

    department_labels = list(department_counts.keys())
    active_values = [active_department_counts.get(d, 0) for d in department_labels]
    exited_values = [exited_department_counts.get(d, 0) for d in department_labels]

    total_exited = exited_employees.count()
    exited_per_department = [exited_department_counts.get(d, 0) for d in department_labels]

    total_assets = {k: m.objects.count() for k, m in DEVICE_MODELS.items()}
    total_assets_labels = list(total_assets.keys())
    total_assets_values = list(total_assets.values())

    free_assets = {k: m.objects.filter(employee__isnull=True).count() for k, m in DEVICE_MODELS.items()}
    free_assets_labels = list(free_assets.keys())
    free_assets_values = list(free_assets.values())

    assigned_assets_counts = {k: m.objects.filter(employee__isnull=False).count() for k, m in DEVICE_MODELS.items()}
    assigned_assets_labels = list(assigned_assets_counts.keys())
    assigned_assets_values = list(assigned_assets_counts.values())

    context = {
        "employees_page_obj": Paginator(employees, 50).get_page(request.GET.get("page", 1)),
        "exited_employees_page_obj": Paginator(exited_employees, 50).get_page(request.GET.get("page", 1)),
        "department_labels": department_labels,
        "active_values": active_values,
        "exited_values": exited_values,
        "exited_per_department": exited_per_department,
        "total_exited": total_exited,
        "total_assets": total_assets,
        "total_assets_labels": total_assets_labels,
        "total_assets_values": total_assets_values,
        "free_assets": free_assets,
        "free_assets_labels": free_assets_labels,
        "free_assets_values": free_assets_values,
        "assigned_assets_labels": assigned_assets_labels,
        "assigned_assets_values": assigned_assets_values,
        "total_assets_sum": sum(total_assets_values),
        "free_assets_sum": sum(free_assets_values),
        "assigned_assets_sum": sum(assigned_assets_values),
    }
    return render(request, "management/report.html", context)
