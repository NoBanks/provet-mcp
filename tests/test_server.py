"""Smoke tests for provet-mcp."""

import os
from unittest.mock import patch

import pytest

from provet_mcp.schemas import (
    ListPatientsInput,
    GetPatientInput,
    ListClientsInput,
    ListAppointmentsInput,
    CreateAppointmentInput,
    ListConsultationsInput,
    ListInvoicesInput,
    ListItemsInput,
)
from provet_mcp.server import _check_write_enabled, list_tools
from provet_mcp.client import ProvetClient, ProvetAPIError


@pytest.fixture(autouse=True)
def clean_env():
    original = dict(os.environ)
    for key in list(os.environ.keys()):
        if key.startswith("PROVET_"):
            del os.environ[key]
    yield
    os.environ.clear()
    os.environ.update(original)


@pytest.mark.asyncio
async def test_list_tools_registers_eight_tools():
    tools = await list_tools()
    names = {t.name for t in tools}
    assert names == {"list_patients", "get_patient", "list_clients", "list_appointments", "create_appointment", "list_consultations", "list_invoices", "list_items"}


@pytest.mark.asyncio
async def test_all_tools_have_descriptions():
    for t in await list_tools():
        assert t.description and len(t.description) > 20


def test_list_patients_default():
    assert ListPatientsInput().limit == 50


def test_get_patient_valid():
    assert GetPatientInput(id=42).id == 42


def test_get_patient_rejects_zero():
    with pytest.raises(Exception):
        GetPatientInput(id=0)


def test_list_clients_default():
    assert ListClientsInput().limit == 50


def test_list_appointments_default():
    inp = ListAppointmentsInput()
    assert inp.limit == 50


def test_create_appointment_valid():
    inp = CreateAppointmentInput(patient_id=1, client_id=2, start_time="2026-06-01T10:00:00", end_time="2026-06-01T10:30:00")
    assert inp.patient_id == 1


def test_list_consultations_default():
    assert ListConsultationsInput().limit == 50


def test_list_invoices_default():
    assert ListInvoicesInput().limit == 50


def test_list_items_default():
    assert ListItemsInput().limit == 50


def test_write_gate_disabled_default():
    enabled, err = _check_write_enabled()
    assert enabled is False
    assert err == "write_disabled"


def test_write_gate_enables_with_env():
    with patch.dict(os.environ, {"PROVET_ALLOW_WRITE": "true"}):
        enabled, err = _check_write_enabled()
        assert enabled is True


def test_client_with_token():
    with patch.dict(os.environ, {"PROVET_API_TOKEN": "test-token"}, clear=True):
        client = ProvetClient()
        assert client is not None


def test_provet_api_error_carries_status_code():
    err = ProvetAPIError(status_code=403, message="forbidden")
    assert err.status_code == 403
    assert err.message == "forbidden"
