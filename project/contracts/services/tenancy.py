from django.db import transaction
from contracts.models import Tenancy, TenancyMeter, TenancyTenant, TenancyService
from billing.models import (
    TenancyServicePeriod,
    TenancyVehiclePeriod,
    TenancyTenantPeriod,
    MeterLog,
)
from properties.models import Room


def create_tenancy_service_periods(tenancy, tenancy_service):
    service_periods = []
    service_periods.extend(
        [
            TenancyServicePeriod(
                tenancy=tenancy,
                service=TenancyServicePeriod.Service.ELECTRICITY,
                price=tenancy_service.electricity_price,
                start_date=tenancy.contract_start_date,
                end_date=tenancy.contract_end_date,
                note=f"Initialize for tenancy {str(tenancy)}",
            ),
            TenancyServicePeriod(
                tenancy=tenancy,
                service=(
                    TenancyServicePeriod.Service.WATER_FIXED
                    if tenancy_service.is_water_fixed_price
                    else TenancyServicePeriod.Service.WATER_METERED
                ),
                price=tenancy_service.water_price,
                start_date=tenancy.contract_start_date,
                end_date=tenancy.contract_end_date,
                note=f"Initialize for tenancy {str(tenancy)}",
            ),
        ]
    )

    other_services = [
        (
            TenancyServicePeriod.Service.PARKING,
            tenancy.vehicle_plate_numbers,
            tenancy_service.parking_price,
        ),
        (
            TenancyServicePeriod.Service.INTERNET,
            tenancy_service.internet,
            tenancy_service.internet_price,
        ),
        (
            TenancyServicePeriod.Service.CLEANER,
            tenancy_service.cleaner,
            tenancy_service.cleaner_price,
        ),
        (
            TenancyServicePeriod.Service.LAUNDRY,
            tenancy_service.laundry,
            tenancy_service.laundry_price,
        ),
    ]
    for service, is_enabled, price in other_services:
        if is_enabled:
            service_periods.append(
                TenancyServicePeriod(
                    tenancy=tenancy,
                    service=service,
                    price=price,
                    start_date=tenancy.contract_start_date,
                    end_date=tenancy.contract_end_date,
                    note=f"Initialize for tenancy {str(tenancy)}",
                )
            )

    TenancyServicePeriod.objects.bulk_create(service_periods)


def create_tenancy_vehicle_periods(tenancy):
    if tenancy.vehicle_plate_numbers:
        vehicle_periods = [
            TenancyVehiclePeriod(
                tenancy=tenancy,
                license_plate=plate_number,
                start_date=tenancy.contract_start_date,
                end_date=tenancy.contract_end_date,
                note=f"Initialize for tenancy {str(tenancy)} (id: {tenancy.id})",
            )
            for plate_number in tenancy.vehicle_plate_numbers
        ]
        TenancyVehiclePeriod.objects.bulk_create(vehicle_periods)


def create_tenancy_tenant_periods(tenancy, tenancy_tenants):
    tenant_periods = []
    for item in tenancy_tenants:
        tenant_periods.append(
            TenancyTenantPeriod(
                tenancy=tenancy,
                tenant=item.tenant,
                role=item.role,
                start_date=tenancy.contract_start_date,
                end_date=tenancy.contract_end_date,
                note=f"Initialize for tenancy {str(tenancy)}",
            )
        )
    TenancyTenantPeriod.objects.bulk_create(tenant_periods)


def create_meter_logs(tenancy, tenancy_meters):
    meter_logs = []
    for item in tenancy_meters:
        meter_logs.append(
            MeterLog(
                meter=item.meter,
                meter_reading=item.meter_reading,
                created_at=tenancy.contract_start_date,
                note=f"Initialize {item.meter.meter_type} meter for tenancy {str(tenancy)}",
            )
        )
    MeterLog.objects.bulk_create(meter_logs)

@transaction.atomic
def officialize_tenancy(tenancy_id):
    tenancy = Tenancy.objects.select_for_update().get(pk=tenancy_id)

    if tenancy.status != Tenancy.Status.DRAFT:
        raise ValueError("Only draft tenancies can be officialized.")

    tenancy_tenants = TenancyTenant.objects.filter(tenancy=tenancy)
    tenancy_service = TenancyService.objects.get(tenancy=tenancy)
    tenancy_meters = TenancyMeter.objects.filter(tenancy=tenancy)

    create_tenancy_service_periods(tenancy, tenancy_service)
    create_tenancy_vehicle_periods(tenancy)
    create_tenancy_tenant_periods(tenancy, tenancy_tenants)
    create_meter_logs(tenancy, tenancy_meters)

    tenancy.status = Tenancy.Status.OFFICIAL
    tenancy.save()

    room = Room.objects.get(pk=tenancy.room_id)
    room.status = Room.Status.OCCUPY
    room.save()
