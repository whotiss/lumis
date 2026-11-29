"""Dermatology clinic directory (FR6): every listed place, or the nearest ones to a location.

No login is needed: the list is public reference information. A location is used only to sort the list and is
never stored or logged (see app/clinics.py)."""
from fastapi import APIRouter, Depends, Query, Request

from ..clinics import COVERAGE_KM
from ..deps import get_lang
from ..i18n import clinic_access
from ..schemas import ClinicListOut, ClinicType, NearbyIn, NearbyOut

router = APIRouter(prefix="/clinics", tags=["clinics"])


def _localized(clinics: list[dict], lang: str) -> list[dict]:
    """The access note in the person's language; names and addresses stay as written."""
    return clinics if lang == "en" else [{**c, "access": clinic_access(c["access"], lang)} for c in clinics]


@router.get("", response_model=ClinicListOut)
def all_clinics(request: Request, type: list[ClinicType] | None = Query(None), lang: str = Depends(get_lang)):
    """Every place in the directory, A to Z. Use this when the person has not turned on location."""
    directory = request.app.state.clinics
    return {"directory": directory.meta, "clinics": _localized(directory.all(type), lang)}


@router.post("/nearby", response_model=NearbyOut)
def nearby_clinics(body: NearbyIn, request: Request, lang: str = Depends(get_lang)):
    """The nearest places to a location, closest first, with the straight-line distance.

    POST, not GET, so the location travels in the request body and never appears in request logs. It is not
    stored. Places without a map pin are not in this list (they are in GET /clinics)."""
    directory = request.app.state.clinics
    found = directory.nearest(body.lat, body.lon, body.limit, body.types)
    return {"directory": directory.meta, "clinics": _localized(found, lang),
            "outside_coverage": not found or found[0]["distance_km"] > COVERAGE_KM}
