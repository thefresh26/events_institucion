from datetime import date
from typing import Literal

from fastapi import HTTPException, Query
from pydantic import BaseModel, EmailStr, Field, model_validator

CONFIG = {"str_strip_whitespace": True, "extra": "forbid"}


class Filtros(BaseModel):
    """Criterios de busqueda del reporte (todos opcionales; el rango de fechas es sobre la fecha del evento)."""
    model_config = CONFIG
    desde: date | None = None
    hasta: date | None = None
    estado: Literal["pendiente", "aceptada", "rechazada"] | None = None
    categoria: str | None = Field(default=None, max_length=100)
    ciudad: str | None = Field(default=None, max_length=100)
    q: str | None = Field(default=None, max_length=80)

    @model_validator(mode="after")
    def rango(self):
        if self.desde and self.hasta and self.hasta < self.desde:
            raise ValueError("La fecha final no puede ser anterior a la inicial")
        return self


def filtros_de_url(desde: date | None = None, hasta: date | None = None, estado: Literal["pendiente", "aceptada", "rechazada"] | None = None,
                   categoria: str | None = Query(None, max_length=100), ciudad: str | None = Query(None, max_length=100),
                   q: str | None = Query(None, max_length=80)) -> Filtros:
    try:
        return Filtros(desde=desde, hasta=hasta, estado=estado, categoria=categoria or None, ciudad=ciudad or None, q=q or None)
    except ValueError as e:  # un error de validacion dentro de una dependencia seria 500: se devuelve 422 con el motivo
        raise HTTPException(status_code=422, detail=str(e.errors()[0]["msg"]).replace("Value error, ", ""))


class EnvioReporte(BaseModel):
    model_config = CONFIG
    formato: Literal["pdf", "xlsx"]
    correo: EmailStr
    filtros: Filtros = Filtros()
