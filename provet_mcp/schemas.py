"""Pydantic schemas for Provet Cloud MCP server."""

from typing import Annotated, Optional

from pydantic import BaseModel, ConfigDict, Field


class ListPatientsInput(BaseModel):
    """Input schema for list_patients tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of patients to return")] = 50


class GetPatientInput(BaseModel):
    """Input schema for get_patient tool."""

    model_config = {"extra": "forbid"}

    id: Annotated[int, Field(gt=0, description="Patient ID")]


class ListClientsInput(BaseModel):
    """Input schema for list_clients tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of clients to return")] = 50


class ListAppointmentsInput(BaseModel):
    """Input schema for list_appointments tool."""

    model_config = {"extra": "forbid"}

    from_date: Annotated[Optional[str], Field(description="Start date filter (ISO 8601 format)")] = None
    to_date: Annotated[Optional[str], Field(description="End date filter (ISO 8601 format)")] = None
    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of appointments to return")] = 50


class CreateAppointmentInput(BaseModel):
    """Input schema for create_appointment tool."""

    model_config = {"extra": "forbid"}

    patient_id: Annotated[int, Field(gt=0, description="Patient ID for the appointment")]
    client_id: Annotated[int, Field(gt=0, description="Client ID for the appointment")]
    start_time: Annotated[str, Field(description="Appointment start time (ISO 8601 format)")]
    end_time: Annotated[str, Field(description="Appointment end time (ISO 8601 format)")]
    appointment_type_id: Annotated[Optional[int], Field(gt=0, description="Appointment type ID")] = None


class ListConsultationsInput(BaseModel):
    """Input schema for list_consultations tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of consultations to return")] = 50


class ListInvoicesInput(BaseModel):
    """Input schema for list_invoices tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of invoices to return")] = 50


class ListItemsInput(BaseModel):
    """Input schema for list_items tool."""

    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of items to return")] = 50
