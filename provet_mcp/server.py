"""Provet Cloud MCP Server."""

import asyncio
import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import ProvetClient, ProvetAPIError
from .schemas import (
    ListPatientsInput,
    GetPatientInput,
    ListClientsInput,
    ListAppointmentsInput,
    CreateAppointmentInput,
    ListConsultationsInput,
    ListInvoicesInput,
    ListItemsInput,
)


APP_NAME = "provet-mcp"
server = Server(APP_NAME)


def _check_write_enabled() -> tuple[bool, str | None]:
    enabled = os.environ.get("PROVET_ALLOW_WRITE", "false")
    if enabled.lower() != "true":
        return False, "write_disabled"
    return True, None


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(name="list_patients", description="Inventory animal patients on the operator's Provet Cloud account. Standard read path for triaging cases.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 1000}}, "required": []}),
        Tool(name="get_patient", description="Get full metadata for a single animal patient by id.", inputSchema={"type": "object", "properties": {"id": {"type": "integer", "minimum": 1}}, "required": ["id"]}),
        Tool(name="list_clients", description="Inventory pet owners (clients) on the operator's account.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 1000}}, "required": []}),
        Tool(name="list_appointments", description="List appointments with optional date range filter.", inputSchema={"type": "object", "properties": {"from_date": {"type": "string"}, "to_date": {"type": "string"}, "limit": {"type": "integer", "minimum": 1, "maximum": 1000}}, "required": []}),
        Tool(name="create_appointment", description="Create a new appointment on the operator's Provet Cloud account. Gated by PROVET_ALLOW_WRITE=true because every created appointment shows up on a real vet's calendar.", inputSchema={"type": "object", "properties": {"patient_id": {"type": "integer", "minimum": 1}, "client_id": {"type": "integer", "minimum": 1}, "start_time": {"type": "string"}, "end_time": {"type": "string"}, "appointment_type_id": {"type": "integer"}}, "required": ["patient_id", "client_id", "start_time", "end_time"]}),
        Tool(name="list_consultations", description="Inventory consultation (clinical visit) records.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 1000}}, "required": []}),
        Tool(name="list_invoices", description="Inventory invoices on the operator's account.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 1000}}, "required": []}),
        Tool(name="list_items", description="Inventory the product / service catalog (items billable on invoices).", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 1000}}, "required": []}),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    client = ProvetClient()
    try:
        if name == "list_patients":
            validated = ListPatientsInput(**arguments)
            result = await client.list_patients(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_patient":
            validated = GetPatientInput(**arguments)
            result = await client.get_patient(patient_id=validated.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_clients":
            validated = ListClientsInput(**arguments)
            result = await client.list_clients(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_appointments":
            validated = ListAppointmentsInput(**arguments)
            result = await client.list_appointments(from_date=validated.from_date, to_date=validated.to_date, limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "create_appointment":
            enabled, error = _check_write_enabled()
            if not enabled:
                return [TextContent(type="text", text=json.dumps({"error": error, "message": "PROVET_ALLOW_WRITE must be set to 'true' to enable appointment creation."}))]
            validated = CreateAppointmentInput(**arguments)
            result = await client.create_appointment(
                patient_id=validated.patient_id,
                client_id=validated.client_id,
                start_time=validated.start_time,
                end_time=validated.end_time,
                appointment_type_id=validated.appointment_type_id,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_consultations":
            validated = ListConsultationsInput(**arguments)
            result = await client.list_consultations(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_invoices":
            validated = ListInvoicesInput(**arguments)
            result = await client.list_invoices(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_items":
            validated = ListItemsInput(**arguments)
            result = await client.list_items(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        else:
            return [TextContent(type="text", text=json.dumps({"error": "unknown_tool", "name": name}))]

    except ProvetAPIError as e:
        return [TextContent(type="text", text=json.dumps({"error": "provet_api_error", "status_code": e.status_code, "message": e.message}))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": "internal_error", "message": str(e)}))]
    finally:
        await client.close()


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main_sync() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
