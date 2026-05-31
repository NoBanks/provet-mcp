"""Provet Cloud API client for the MCP server."""

from __future__ import annotations

import os
from typing import Any

import httpx
from pydantic import BaseModel, Field


class ProvetAPIError(Exception):
    """Exception raised for Provet Cloud API errors."""

    def __init__(self, status_code: int, message: str, response_data: dict[str, Any] | None = None):
        self.status_code = status_code
        self.message = message
        self.response_data = response_data
        super().__init__(f"Provet API Error ({status_code}): {message}")


class ProvetClient:
    """Async client for Provet Cloud REST API v1."""

    def __init__(
        self,
        api_token: str | None = None,
        base_url: str | None = None,
    ):
        """Initialize the Provet Cloud API client.

        Args:
            api_token: API token for authentication. Defaults to PROVET_API_TOKEN env var.
            base_url: Base URL for the API. Defaults to PROVET_API_BASE env var or
                      https://provetcloud.com/api/v1.
        """
        self.api_token = api_token or os.environ.get("PROVET_API_TOKEN", "")
        self.base_url = base_url or os.environ.get(
            "PROVET_API_BASE", "https://provetcloud.com/api/v1"
        )
        self._client: httpx.AsyncClient | None = None

    def _get_headers(self) -> dict[str, str]:
        """Get HTTP headers for API requests."""
        return {
            "Authorization": f"Token {self.api_token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create the HTTP client."""
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=self._get_headers(),
                timeout=60.0,
            )
        return self._client

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        json_data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make an HTTP request to the Provet Cloud API.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API endpoint path.
            params: Query parameters.
            json_data: JSON body data.

        Returns:
            Response data as a dictionary.

        Raises:
            ProvetAPIError: If the API returns an error response.
        """
        client = await self._get_client()

        try:
            response = await client.request(
                method=method,
                url=path,
                params=params,
                json=json_data,
            )

            if response.status_code >= 400:
                try:
                    error_data = response.json()
                    error_message = error_data.get("detail", response.text)
                except Exception:
                    error_message = response.text

                raise ProvetAPIError(
                    status_code=response.status_code,
                    message=error_message,
                    response_data=error_data if "error_data" in locals() else None,
                )

            if response.status_code == 204:
                return {}

            return response.json()

        except httpx.TimeoutException as e:
            raise ProvetAPIError(
                status_code=408,
                message=f"Request timed out: {e}",
            )
        except httpx.RequestError as e:
            raise ProvetAPIError(
                status_code=0,
                message=f"Request failed: {e}",
            )

    # Patient endpoints

    async def list_patients(self, limit: int = 50) -> dict[str, Any]:
        """List patients.

        Args:
            limit: Maximum number of patients to return (default 50).

        Returns:
            List of patients from the API.
        """
        return await self._request("GET", "/patient/", params={"limit": limit})

    async def get_patient(self, patient_id: int) -> dict[str, Any]:
        """Get a specific patient by ID.

        Args:
            patient_id: The unique identifier of the patient.

        Returns:
            Patient data from the API.
        """
        return await self._request("GET", f"/patient/{patient_id}/")

    # Client endpoints

    async def list_clients(self, limit: int = 50) -> dict[str, Any]:
        """List clients (pet owners).

        Args:
            limit: Maximum number of clients to return (default 50).

        Returns:
            List of clients from the API.
        """
        return await self._request("GET", "/client/", params={"limit": limit})

    # Appointment endpoints

    async def list_appointments(
        self,
        from_date: str | None = None,
        to_date: str | None = None,
        limit: int = 50,
    ) -> dict[str, Any]:
        """List appointments.

        Args:
            from_date: Filter appointments from this date (ISO format).
            to_date: Filter appointments until this date (ISO format).
            limit: Maximum number of appointments to return (default 50).

        Returns:
            List of appointments from the API.
        """
        params: dict[str, Any] = {"limit": limit}
        if from_date:
            params["from_date"] = from_date
        if to_date:
            params["to_date"] = to_date

        return await self._request("GET", "/appointment/", params=params)

    async def create_appointment(
        self,
        patient_id: int,
        client_id: int,
        start_time: str,
        end_time: str,
        appointment_type_id: int | None = None,
    ) -> dict[str, Any]:
        """Create a new appointment.

        Args:
            patient_id: The patient ID for the appointment.
            client_id: The client ID for the appointment.
            start_time: Start time in ISO format.
            end_time: End time in ISO format.
            appointment_type_id: Optional appointment type ID.

        Returns:
            Created appointment data from the API.
        """
        data: dict[str, Any] = {
            "patient": patient_id,
            "client": client_id,
            "start_time": start_time,
            "end_time": end_time,
        }
        if appointment_type_id is not None:
            data["appointment_type"] = appointment_type_id

        return await self._request("POST", "/appointment/", json_data=data)

    # Consultation endpoints

    async def list_consultations(self, limit: int = 50) -> dict[str, Any]:
        """List consultations.

        Args:
            limit: Maximum number of consultations to return (default 50).

        Returns:
            List of consultations from the API.
        """
        return await self._request("GET", "/consultation/", params={"limit": limit})

    # Invoice endpoints

    async def list_invoices(self, limit: int = 50) -> dict[str, Any]:
        """List invoices.

        Args:
            limit: Maximum number of invoices to return (default 50).

        Returns:
            List of invoices from the API.
        """
        return await self._request("GET", "/invoice/", params={"limit": limit})

    # Item endpoints

    async def list_items(self, limit: int = 50) -> dict[str, Any]:
        """List items (products and services catalog).

        Args:
            limit: Maximum number of items to return (default 50).

        Returns:
            List of items from the API.
        """
        return await self._request("GET", "/item/", params={"limit": limit})

    async def __aenter__(self) -> "ProvetClient":
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Async context manager exit."""
        await self.close()
