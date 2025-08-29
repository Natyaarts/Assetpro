from datetime import datetime

from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError

from .models import (
    Employee, Laptop, MacBook, Desktop, Printer, iPad, iPhone, Smartphone,
    KeypadPhone, Headset, Keyboard, Mouse, Pendrive, HardDisk, LanAdapter,
    SIM, RentalAsset, Invoice
)

# -----------------------------------------------------------------------------
# Widgets / Custom Fields
# -----------------------------------------------------------------------------

class CustomDateInput(forms.DateInput):
    """HTML5 date input."""
    input_type = 'date'


class FlexibleDateField(forms.DateField):
    """
    Accept several common date formats while still rendering as an HTML5 date input.
    """
    def __init__(self, *args, **kwargs):
        kwargs.setdefault('input_formats', [
            '%Y-%m-%d',  # HTML5 date input submits this
            '%d-%m-%Y',
            '%d/%m/%Y',
            '%m/%d/%Y',
        ])
        super().__init__(*args, **kwargs)

# -----------------------------------------------------------------------------
# User
# -----------------------------------------------------------------------------

class UserForm(forms.ModelForm):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Enter Password'})
    )

    class Meta:
        model = User
        fields = ['username', 'email', 'password']
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Username'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter Email'}),
        }

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])
        if commit:
            user.save()
        return user

# -----------------------------------------------------------------------------
# Employee
# -----------------------------------------------------------------------------

class EmployeeForm(forms.ModelForm):
    # If you want flexible parsing here too, switch to FlexibleDateField + CustomDateInput
    date_of_joining = FlexibleDateField(widget=CustomDateInput())

    class Meta:
        model = Employee
        fields = [
            'date_of_joining', 'employee_id', 'name', 'department',
            'designation', 'branch', 'work_location', 'reporting_officer',
            'personal_email_id'
        ]
        widgets = {
            'employee_id': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'EMP-NA-XXXX',
            }),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Name'}),
            'department': forms.Select(attrs={'class': 'form-control'}),
            'designation': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Designation'}),
            'branch': forms.Select(attrs={'class': 'form-control'}),
            'work_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Work Location'}),
            'reporting_officer': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Reporting Officer'}),
            'personal_email_id': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Enter Email ID'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields['employee_id'].widget.attrs['readonly'] = True
        else:
            self.fields['employee_id'].initial = 'EMP-NA-'

# -----------------------------------------------------------------------------
# Hardware
# -----------------------------------------------------------------------------

class LaptopForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = Laptop
        fields = [
            'serial_number', 'brand', 'processor', 'ram_capacity',
            'storage', 'inch', 'status', 'building_name',
            'date_of_purchase', 'purchased_amount', 'warranty_details',
            'warranty_date', 'remarks'
        ]
        widgets = {
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'processor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Processor'}),
            'ram_capacity': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter RAM Capacity'}),
            'storage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Storage'}),
            'inch': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Inch'}),
            'status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'building_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Building Name'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class MacBookForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = MacBook
        fields = [
            'serial_number', 'brand', 'processor', 'ram_capacity',
            'storage', 'inch', 'status', 'building_name',
            'date_of_purchase', 'purchased_amount', 'warranty_details',
            'warranty_date', 'remarks'
        ]
        widgets = {
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'processor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Processor'}),
            'ram_capacity': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter RAM Capacity'}),
            'storage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Storage'}),
            'inch': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Inch'}),
            'status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'building_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Building Name'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class DesktopForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = Desktop
        fields = [
            'serial_number', 'brand', 'processor', 'ram_capacity',
            'storage', 'inch', 'status', 'building_name',
            'date_of_purchase', 'purchased_amount', 'warranty_details',
            'warranty_date', 'remarks'
        ]
        widgets = {
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'processor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Processor'}),
            'ram_capacity': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter RAM Capacity'}),
            'storage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Storage'}),
            'inch': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Inch'}),
            'status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'building_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Building Name'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class PrinterForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = Printer
        fields = [
            'serial_number', 'brand', 'model', 'status', 'building_name',
            'date_of_purchase', 'purchased_amount', 'warranty_details',
            'warranty_date', 'remarks'
        ]
        widgets = {
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'model': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Model'}),
            'status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'building_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Building Name'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class iPadForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = iPad
        fields = [
            'serial_number', 'brand', 'processor', 'ram_capacity',
            'storage', 'inch', 'status', 'building_name',
            'date_of_purchase', 'purchased_amount', 'warranty_details',
            'warranty_date', 'remarks'
        ]
        widgets = {
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'processor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Processor'}),
            'ram_capacity': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter RAM Capacity'}),
            'storage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Storage'}),
            'inch': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Inch'}),
            'status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'building_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Building Name'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }

# -----------------------------------------------------------------------------
# Phones
# -----------------------------------------------------------------------------

class iPhoneForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # iPhone model fields are optional; mirror that in the form
        for field in self.fields.values():
            field.required = False

    class Meta:
        model = iPhone
        fields = [
            'serial_number', 'mobile', 'imei_no1', 'imei_no2', 'mobile_status',
            'charger', 'date_of_purchase', 'purchased_amount', 'warranty_details',
            'warranty_date', 'remarks'
        ]
        widgets = {
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'mobile': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Mobile'}),
            'imei_no1': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter IMEI No1'}),
            'imei_no2': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter IMEI No2'}),
            'mobile_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Mobile Status'}),
            'charger': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class SmartphoneForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.required = False

    class Meta:
        model = Smartphone
        fields = '__all__'
        widgets = {
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'mobile': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Mobile'}),
            'imei_no1': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter IMEI No1'}),
            'imei_no2': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter IMEI No2'}),
            'mobile_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Mobile Status'}),
            'charger': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class KeypadPhoneForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.required = False

    class Meta:
        model = KeypadPhone
        fields = '__all__'
        widgets = {
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'mobile': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Mobile'}),
            'imei_no1': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter IMEI No1'}),
            'imei_no2': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter IMEI No2'}),
            'mobile_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Mobile Status'}),
            'charger': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }

# -----------------------------------------------------------------------------
# Accessories
# -----------------------------------------------------------------------------

class HeadsetForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = Headset
        fields = [
            'date_of_purchase', 'brand', 'serial_number', 'headset_status',
            'remarks', 'warranty_details', 'warranty_date', 'purchased_amount'
        ]
        widgets = {
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'headset_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class KeyboardForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = Keyboard
        fields = [
            'date_of_purchase', 'brand', 'serial_number', 'keyboard_status',
            'remarks', 'warranty_details', 'warranty_date', 'purchased_amount'
        ]
        widgets = {
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'keyboard_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class MouseForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = Mouse
        fields = [
            'date_of_purchase', 'brand', 'serial_number', 'mouse_status',
            'remarks', 'warranty_details', 'warranty_date', 'purchased_amount'
        ]
        widgets = {
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'mouse_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }

# -----------------------------------------------------------------------------
# Storage & Adapters
# -----------------------------------------------------------------------------

class PendriveForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = Pendrive
        fields = [
            'date_of_purchase', 'brand', 'serial_number', 'pendrive_status',
            'storage', 'remarks', 'warranty_details', 'warranty_date', 'purchased_amount'
        ]
        widgets = {
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'pendrive_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'storage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Storage'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class HardDiskForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = HardDisk
        fields = [
            'date_of_purchase', 'brand', 'serial_number', 'hard_disk_status',
            'storage', 'remarks', 'warranty_details', 'warranty_date', 'purchased_amount'
        ]
        widgets = {
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'hard_disk_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'storage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Storage'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class LanAdapterForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)
    warranty_date = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = LanAdapter
        fields = [
            'date_of_purchase', 'brand', 'serial_number', 'lan_adapter_status',
            'remarks', 'warranty_details', 'warranty_date', 'purchased_amount'
        ]
        widgets = {
            'brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Brand'}),
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'lan_adapter_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'purchased_amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Purchased Amount'}),
            'warranty_details': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Warranty Details'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }

# -----------------------------------------------------------------------------
# SIM / Rental
# -----------------------------------------------------------------------------

class SIMForm(forms.ModelForm):
    class Meta:
        model = SIM
        fields = ['sim_number', 'sim_connection', 'sim_status', 'availability', 'remarks']
        widgets = {
            'sim_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter SIM Number'}),
            'sim_connection': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter SIM Connection'}),
            'sim_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter SIM Status'}),
            'availability': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Availability'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }


class RentalAssetForm(forms.ModelForm):
    date_of_purchase = FlexibleDateField(widget=CustomDateInput(), required=False)

    class Meta:
        model = RentalAsset
        fields = [
            'serial_number', 'rental_laptop_brand', 'processor',
            'ram_capacity', 'storage', 'inch', 'laptop_status',
            'building_name', 'date_of_purchase', 'remarks'
        ]
        widgets = {
            'serial_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Serial Number'}),
            'rental_laptop_brand': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Laptop Brand'}),
            'processor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Processor'}),
            'ram_capacity': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter RAM Capacity'}),
            'storage': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Storage'}),
            'inch': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Inch'}),
            'laptop_status': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Status'}),
            'building_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Building Name'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Enter Remarks'}),
        }

# -----------------------------------------------------------------------------
# Finance / Invoices
# -----------------------------------------------------------------------------

class InvoiceForm(forms.ModelForm):
    PAYMENT_METHOD_CHOICES = [
        ('Credit Card', 'Credit Card'),
        ('Bank Transfer', 'Bank Transfer'),
        ('Cash', 'Cash'),
    ]
    STATUS_CHOICES = [
        ('Paid', 'Paid'),
        ('Pending', 'Pending'),
        ('Overdue', 'Overdue'),
    ]
    PAYMENT_TYPE_CHOICES = [
        ('One Time Payment', 'One Time Payment'),
        ('Quarterly Payment', 'Quarterly Payment'),
        ('Half Yearly Payment', 'Half Yearly Payment'),
        ('Yearly Payment', 'Yearly Payment'),
    ]

    requested_date = FlexibleDateField(widget=CustomDateInput())
    purchase_date = FlexibleDateField(widget=CustomDateInput())
    payment_method = forms.ChoiceField(choices=PAYMENT_METHOD_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))
    payment_type = forms.ChoiceField(choices=PAYMENT_TYPE_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}), required=False)
    status = forms.ChoiceField(choices=STATUS_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))
    next_payment_date = FlexibleDateField(widget=CustomDateInput())  # required by model
    invoice_number = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Invoice Number'}))
    invoice_file = forms.FileField(required=False)

    class Meta:
        model = Invoice
        fields = [
            'requested_date', 'purchase_date', 'vendor', 'product', 'quantity', 'payment_method',
            'payment_type', 'amount', 'status', 'reference_transaction_id', 'invoice_number',
            'next_payment_date', 'department', 'invoice_file'
        ]
        widgets = {
            'vendor': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Vendor'}),
            'product': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Product'}),
            'quantity': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Quantity'}),
            'amount': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Enter Amount'}),
            'reference_transaction_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Transaction ID'}),
            'department': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Department'}),
        }

# Bulk Upload Form
class BulkUploadForm(forms.Form):
    csv_file = forms.FileField()

# Invoice Filter Form
class InvoiceFilterForm(forms.Form):
    purchase_date_from = FlexibleDateField(required=False, widget=CustomDateInput())
    purchase_date_to = FlexibleDateField(required=False, widget=CustomDateInput())
    invoice_number = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Invoice Number'}))
    vendor = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Vendor Name'}))
    department = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Department Name'}))
