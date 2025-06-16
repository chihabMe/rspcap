from django.db import models
from core.models import BaseModel # Assuming BaseModel provides created_at, updated_at

class LockerStation(BaseModel):
    """
    Represents a physical parcel locker station.
    """
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('maintenance', 'Under Maintenance'),
        ('full', 'Full'), # Can be derived or set manually for overall station status
    ]

    name = models.CharField(
        max_length=255,
        unique=True,
        help_text="Unique name for the locker station (e.g., 'Algiers Central Station Locker')"
    )
    station_id = models.CharField(
        max_length=50,
        unique=True,
        help_text="A concise, unique identifier for the station (e.g., 'ALG-001')"
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='active',
        help_text="Current operational status of the station."
    )
    description = models.TextField(
        null=True,
        blank=True,
        help_text="Optional description or notes about the station."
    )
    total_compartments = models.IntegerField(
        default=0,
        help_text="Total number of compartments in this station."
    )

    class Meta:
        verbose_name = 'Locker Station'
        verbose_name_plural = 'Locker Stations'
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.station_id})"


class HardwareDevice(BaseModel):
    """
    Represents a physical hardware device within the locker system (e.g., KR-BU, KR-CU, SKB).
    """
    DEVICE_TYPES = [
        ('BU', 'KR-BU (Ethernet to RS485 Converter)'),
        ('CU', 'KR-CU (Electronic Rotary Latch Controller)'),
        ('SKB', 'UPUS-SKB (Lock Control Board)'),
        ('BILL_ACCEPTOR', 'ICT104U (Bill Acceptor)'),
        # Add other types as needed
    ]
    STATUS_CHOICES = [
        ('online', 'Online'),
        ('offline', 'Offline'),
        ('error', 'Error'),
        ('maintenance', 'Under Maintenance'),
    ]

    device_type = models.CharField(
        max_length=20,
        choices=DEVICE_TYPES,
        help_text="Type of hardware device."
    )
    serial_number = models.CharField(
        max_length=100,
        unique=True,
        help_text="Unique serial number of the hardware device."
    )
    name = models.CharField(
        max_length=255,
        help_text="Descriptive name for the device (e.g., 'Station A CU-1')"
    )
    station = models.ForeignKey(
        LockerStation,
        on_delete=models.SET_NULL, # If station is deleted, device link is nulled
        null=True,
        blank=True,
        related_name='hardware_devices',
        help_text="The locker station this device belongs to."
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="IP Address for network-enabled devices (e.g., KR-BU)."
    )
    port = models.IntegerField(
        null=True,
        blank=True,
        help_text="Port number for network communication (e.g., 5000 for KR-BU)."
    )
    rs485_address = models.IntegerField(
        null=True,
        blank=True,
        help_text="RS485 address for devices on an RS485 bus (e.g., KR-CU, UPUS-SKB)."
    )
    parent_device = models.ForeignKey(
        'self', # Self-referential foreign key for hierarchical connections (e.g., CU connected to BU)
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='child_devices',
        help_text="The parent device in a hierarchical setup (e.g., a BU for a CU)."
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='offline',
        help_text="Current operational status of the device."
    )
    firmware_version = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        help_text="Firmware version of the device."
    )
    last_heartbeat = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp of the last successful communication/heartbeat from the device."
    )

    class Meta:
        verbose_name = 'Hardware Device'
        verbose_name_plural = 'Hardware Devices'
        ordering = ['station', 'name']

    def __str__(self):
        return f"{self.name} ({self.device_type} - SN: {self.serial_number})"


class LockerCompartment(BaseModel):
    """
    Represents an individual locker compartment within a LockerStation.
    """
    SIZE_CHOICES = [
        ('small', 'Small'),
        ('medium', 'Medium'),
        ('large', 'Large'),
        ('extra_large', 'Extra Large'),
    ]
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('faulty', 'Faulty'),
        ('reserved', 'Reserved'),
        ('out_of_service', 'Out of Service'),
    ]
    LOCK_STATUS_CHOICES = [
        ('locked', 'Locked'),
        ('unlocked', 'Unlocked'),
        ('unknown', 'Unknown'), # In case communication is lost
    ]

    station = models.ForeignKey(
        LockerStation,
        on_delete=models.CASCADE, # If station is deleted, compartments are deleted
        related_name='compartments',
        help_text="The locker station this compartment belongs to."
    )
    compartment_number = models.IntegerField(
        help_text="Unique number for this compartment within its station."
    )
    size = models.CharField(
        max_length=20,
        choices=SIZE_CHOICES,
        default='medium',
        help_text="Physical size of the compartment."
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='available',
        help_text="Current availability status of the compartment."
    )
    lock_status = models.CharField(
        max_length=20,
        choices=LOCK_STATUS_CHOICES,
        default='locked',
        help_text="Current state of the compartment's lock."
    )
    is_light_on = models.BooleanField(
        default=False,
        help_text="Indicates if the compartment's internal light/IR feedback light is on."
    )
    # Link to the specific CU device controlling this compartment's lock
    cu_device = models.ForeignKey(
        HardwareDevice,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'device_type': 'CU'}, # Ensures only CU devices can be linked
        related_name='controlled_compartments',
        help_text="The KR-CU or similar device controlling this compartment's lock."
    )
    # The specific address/port on the CU that controls this compartment's lock
    lock_address_on_cu = models.IntegerField(
        null=True,
        blank=True,
        help_text="The specific address or port on the CU/SKB that controls this compartment's lock."
    )
    # One-to-One relationship with the Package currently inside (will be created in 'packages' app)
    # Use a string reference 'packages.Package' as the 'packages' app does not exist yet.
    current_package = models.OneToOneField(
        'packages.Package', # String reference to avoid circular import now
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='occupied_compartment',
        help_text="The package currently stored in this compartment."
    )

    class Meta:
        verbose_name = 'Locker Compartment'
        verbose_name_plural = 'Locker Compartments'
        unique_together = ('station', 'compartment_number') # Each compartment number is unique per station
        ordering = ['station', 'compartment_number']

    def __str__(self):
        return f"Station: {self.station.name} - Compartment: {self.compartment_number} ({self.size.capitalize()})"
