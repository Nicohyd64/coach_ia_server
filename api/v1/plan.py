from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Literal, Optional
import json
from services.llm import chat_completion

router = APIRouter(prefix="/plan", tags=["plan"])

Level = Literal["debutant","intermediaire","avance"]
Goal  = Literal["prise_de_masse","perte_de_graisse","performance","general"]
Equip = Literal["aucun","minimal","complet"]

class PlanRequest(BaseModel):
    objectif: Goal
    niveau: Level
    temps_disponible_min: int = Field(ge=20, le=120)
    jours_par_semaine: int = Field(ge=1, le=7)
    focus: List[Literal["pecs","dos","epaules","jambes","bras","abdos","cardio"]] = []
    equipement: Equip = "minimal"

class Block(BaseModel):
    exercice: str
    details: str
    series: int
    reps: Optional[str] = None
    temps: Optional[str] = None
    repos: str

class DayPlan(BaseModel):
    jour: str
    theme: str
    duree_estimee_min: int
    blocs: List[Block]

class PlanResponse(BaseModel):
    titre: str
    resume: str
    jours: List[DayPlan]

SYSTEM_PROMPT = """Tu es un coach de musculation et cardio.
Produis STRICTEMENT du JSON valide conforme au schéma suivant:
{
  "titre": str,
  "resume": str,
  "jours": [
    {
      "jour": "Lundi" | "Mardi" | "...",
      "theme": str,
      "duree_estimee_min": int,
      "blocs": [
        {"exercice": str, "details": str, "series": int, "reps": str?, "temps": str?, "repos": str}
      ]
    }
  ]
}
Règles:
- Adapter au niveau, objectif et temps disponible.
- Prévoir échauffement court, travail principal, finisher éventuel.
- Répartition logique sur la semaine.
- Utiliser unités FR (min, s, kg si utile).
- Si "equipement" = "aucun" rester poids du corps; "minimal" = haltères/élastiques; "complet" = machines/charges libres.
- 0 texte hors JSON.
"""

def _user_prompt(req: PlanRequest) -> str:
    return (
        f"Objectif: {req.objectif}\n"
        f"Niveau: {req.niveau}\n"
        f"Temps par séance: {req.temps_disponible_min} min\n"
        f"Jours/semaine: {req.jours_par_semaine}\n"
        f"Focus: {', '.join(req.focus) if req.focus else 'general'}\n"
        f"Équipement: {req.equipement}\n"
        "Génère le plan JSON."
    )

@router.post("", response_model=PlanResponse)
async def generate_plan(req: PlanRequest):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": _user_prompt(req)},
    ]
    try:
        text = await chat_completion(messages)
        data = json.loads(text)
        return PlanResponse(**data)
    except json.JSONDecodeError:
        raise HTTPException(status_code=502, detail="Réponse IA invalide (JSON)")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
