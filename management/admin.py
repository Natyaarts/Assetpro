# management/admin.py
from django.contrib import admin
from .models import (
    Employee,
    Laptop, Desktop, Printer, iPad, iPhone, Smartphone, KeypadPhone,
    Headset, Keyboard, Mouse, Pendrive, HardDisk, LanAdapter,
    SIM, RentalAsset, Invoice, MacBook
)

# --- Employees ---------------------------------------------------------------

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        "employee_id", "name", "department", "designation",
        "branch", "work_location", "date_of_joining",
        "reporting_officer", "personal_email_id",
    )
    search_fields = ("employee_id", "name", "personal_email_id", "reporting_officer")
    list_filter = ("department", "branch", "work_location")
    ordering = ("-date_of_joining",)


# --- Hardware: Laptop / Desktop / Printer / MacBook / iPad -------------------

@admin.register(Laptop)
class LaptopAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "processor", "ram_capacity", "storage",
        "inch", "status", "building_name", "date_of_purchase", "warranty_date",
    )
    search_fields = ("serial_number", "brand", "processor")
    list_filter = ("brand", "status", "building_name")
    date_hierarchy = "date_of_purchase"


@admin.register(Desktop)
class DesktopAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "processor", "ram_capacity", "storage",
        "inch", "status", "building_name", "date_of_purchase", "warranty_date",
    )
    search_fields = ("serial_number", "brand", "processor")
    list_filter = ("brand", "status", "building_name")
    date_hierarchy = "date_of_purchase"


@admin.register(Printer)
class PrinterAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "model", "status", "building_name",
        "date_of_purchase", "warranty_date",
    )
    search_fields = ("serial_number", "brand", "model")
    list_filter = ("brand", "status", "building_name")
    date_hierarchy = "date_of_purchase"


@admin.register(MacBook)
class MacBookAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "processor", "ram_capacity", "storage",
        "inch", "status", "building_name", "date_of_purchase", "warranty_date",
    )
    search_fields = ("serial_number", "brand", "processor")
    list_filter = ("brand", "status", "building_name")
    date_hierarchy = "date_of_purchase"


@admin.register(iPad)
class IPadAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "processor", "ram_capacity", "storage",
        "inch", "status", "building_name", "date_of_purchase", "warranty_date",
    )
    search_fields = ("serial_number", "brand", "processor")
    list_filter = ("brand", "status", "building_name")
    date_hierarchy = "date_of_purchase"


# --- Phones ------------------------------------------------------------------

@admin.register(iPhone)
class IPhoneAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "mobile", "imei_no1", "imei_no2", "mobile_status",
        "charger", "date_of_purchase", "warranty_date",
    )
    search_fields = ("serial_number", "mobile", "imei_no1", "imei_no2")
    list_filter = ("mobile_status", "charger")
    date_hierarchy = "date_of_purchase"


@admin.register(Smartphone)
class SmartphoneAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "mobile", "imei_no1", "imei_no2", "mobile_status",
        "charger", "date_of_purchase", "warranty_date",
    )
    search_fields = ("serial_number", "mobile", "imei_no1", "imei_no2")
    list_filter = ("mobile_status", "charger")
    date_hierarchy = "date_of_purchase"


@admin.register(KeypadPhone)
class KeypadPhoneAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "mobile", "imei_no1", "imei_no2", "mobile_status",
        "charger", "date_of_purchase", "warranty_date",
    )
    search_fields = ("serial_number", "mobile", "imei_no1", "imei_no2")
    list_filter = ("mobile_status", "charger")
    date_hierarchy = "date_of_purchase"


# --- Accessories -------------------------------------------------------------

@admin.register(Headset)
class HeadsetAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "headset_status",
        "date_of_purchase", "warranty_date", "purchased_amount",
    )
    search_fields = ("serial_number", "brand")
    list_filter = ("brand", "headset_status")
    date_hierarchy = "date_of_purchase"


@admin.register(Keyboard)
class KeyboardAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "keyboard_status",
        "date_of_purchase", "warranty_date", "purchased_amount",
    )
    search_fields = ("serial_number", "brand")
    list_filter = ("brand", "keyboard_status")
    date_hierarchy = "date_of_purchase"


@admin.register(Mouse)
class MouseAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "mouse_status",
        "date_of_purchase", "warranty_date", "purchased_amount",
    )
    search_fields = ("serial_number", "brand")
    list_filter = ("brand", "mouse_status")
    date_hierarchy = "date_of_purchase"


@admin.register(Pendrive)
class PendriveAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "storage", "pendrive_status",
        "date_of_purchase", "warranty_date", "purchased_amount",
    )
    search_fields = ("serial_number", "brand", "storage")
    list_filter = ("brand", "pendrive_status", "storage")
    date_hierarchy = "date_of_purchase"


@admin.register(HardDisk)
class HardDiskAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "storage", "hard_disk_status",
        "date_of_purchase", "warranty_date", "purchased_amount",
    )
    search_fields = ("serial_number", "brand", "storage")
    list_filter = ("brand", "hard_disk_status", "storage")
    date_hierarchy = "date_of_purchase"


@admin.register(LanAdapter)
class LanAdapterAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "brand", "lan_adapter_status",
        "date_of_purchase", "warranty_date", "purchased_amount",
    )
    search_fields = ("serial_number", "brand")
    list_filter = ("brand", "lan_adapter_status")
    date_hierarchy = "date_of_purchase"


# --- SIM ---------------------------------------------------------------------

@admin.register(SIM)
class SIMAdmin(admin.ModelAdmin):
    list_display = ("sim_number", "sim_connection", "sim_status", "availability")
    search_fields = ("sim_number", "sim_connection")
    list_filter = ("sim_status", "availability")


# --- Rental Assets -----------------------------------------------------------

@admin.register(RentalAsset)
class RentalAssetAdmin(admin.ModelAdmin):
    list_display = (
        "serial_number", "rental_laptop_brand", "processor", "ram_capacity",
        "storage", "inch", "laptop_status", "building_name", "date_of_purchase",
    )
    search_fields = ("serial_number", "rental_laptop_brand", "processor")
    list_filter = ("rental_laptop_brand", "laptop_status", "building_name")
    date_hierarchy = "date_of_purchase"


# --- Finance / Invoice -------------------------------------------------------

@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        "purchase_date", "vendor", "product", "quantity", "payment_method",
        "payment_type", "amount", "status", "invoice_number",
        "department", "next_payment_date",
    )
    search_fields = (
        "invoice_number", "vendor", "product", "reference_transaction_id", "department"
    )
    list_filter = ("payment_method", "payment_type", "status", "department")
    date_hierarchy = "purchase_date"
    ordering = ("-purchase_date",)
