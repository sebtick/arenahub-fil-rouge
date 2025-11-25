from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime
import uuid
import os

app = FastAPI(title="ArenaHub API")

# CORS : autoriser le front (en dev) à appeler l'API
FRONT_ORIGIN = os.getenv("FRONT_ORIGIN", "http://localhost:8081")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONT_ORIGIN, "http://localhost"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------- Modèles ---------

class TournamentCreate(BaseModel):
    name: str
    game: str
    date: Optional[str] = None  # ISO string
    format: Optional[str] = "Single Elimination"


class Tournament(BaseModel):
    id: str
    name: str
    game: str
    date: Optional[str]
    format: str
    created_at: str


class TeamCreate(BaseModel):
    name: str
    players: List[str]


class Team(BaseModel):
    id: str
    name: str
    players: List[str]
    created_at: str


class Match(BaseModel):
    id: str
    tournament_id: str
    team1_id: str
    team2_id: Optional[str]
    team1_name: str
    team2_name: Optional[str]
    score_team1: Optional[int]
    score_team2: Optional[int]
    status: str  # "scheduled", "finished", "bye"
    created_at: str


class MatchResult(BaseModel):
    score_team1: int
    score_team2: int


# --------- Stockage en mémoire (MVP) ---------

TOURNAMENTS: Dict[str, Tournament] = {}
TEAMS_BY_TOURNAMENT: Dict[str, Dict[str, Team]] = {}
MATCHES_BY_TOURNAMENT: Dict[str, Dict[str, Match]] = {}


# --------- Endpoints techniques ---------

@app.get("/health")
async def health():
    return {
        "status": "ok",
        "service": "arenahub-api",
        "ts": datetime.utcnow().isoformat() + "Z",
    }


@app.get("/")
async def root():
    return {
        "service": "arenahub-api",
        "ts": datetime.utcnow().isoformat() + "Z",
        "message": "Bienvenue sur ArenaHub – API fil rouge",
    }


# --------- Tournois ---------

@app.get("/tournaments", response_model=List[Tournament])
async def list_tournaments():
    return list(TOURNAMENTS.values())


@app.post("/tournaments", response_model=Tournament, status_code=201)
async def create_tournament(payload: TournamentCreate):
    tid = str(uuid.uuid4())
    tournament = Tournament(
        id=tid,
        name=payload.name,
        game=payload.game,
        date=payload.date,
        format=payload.format or "Single Elimination",
        created_at=datetime.utcnow().isoformat() + "Z",
    )
    TOURNAMENTS[tid] = tournament
    TEAMS_BY_TOURNAMENT[tid] = {}
    MATCHES_BY_TOURNAMENT[tid] = {}
    return tournament


@app.get("/tournaments/{tournament_id}", response_model=Tournament)
async def get_tournament(tournament_id: str):
    if tournament_id not in TOURNAMENTS:
        raise HTTPException(status_code=404, detail="Tournament not found")
    return TOURNAMENTS[tournament_id]


# --------- Équipes ---------

@app.post(
    "/tournaments/{tournament_id}/teams",
    response_model=Team,
    status_code=201,
)
async def add_team(tournament_id: str, payload: TeamCreate):
    if tournament_id not in TOURNAMENTS:
        raise HTTPException(status_code=404, detail="Tournament not found")
    team_id = str(uuid.uuid4())
    team = Team(
        id=team_id,
        name=payload.name,
        players=payload.players,
        created_at=datetime.utcnow().isoformat() + "Z",
    )
    TEAMS_BY_TOURNAMENT[tournament_id][team_id] = team
    return team


@app.get("/tournaments/{tournament_id}/teams", response_model=List[Team])
async def list_teams(tournament_id: str):
    if tournament_id not in TOURNAMENTS:
        raise HTTPException(status_code=404, detail="Tournament not found")
    return list(TEAMS_BY_TOURNAMENT[tournament_id].values())


# --------- Matches ---------

@app.post(
    "/tournaments/{tournament_id}/generate-matches",
    response_model=List[Match],
)
async def generate_matches(tournament_id: str):
    if tournament_id not in TOURNAMENTS:
        raise HTTPException(status_code=404, detail="Tournament not found")

    teams_dict = TEAMS_BY_TOURNAMENT.get(tournament_id, {})
    teams = sorted(teams_dict.values(), key=lambda t: t.name.lower())

    if len(teams) < 2:
        raise HTTPException(
            status_code=400,
            detail="Il faut au moins deux équipes pour générer des matches.",
        )

    matches_for_tournament: Dict[str, Match] = {}

    # On écrase les matches précédents pour ce tournoi (MVP)
    for i in range(0, len(teams), 2):
        team1 = teams[i]
        team2 = teams[i + 1] if i + 1 < len(teams) else None

        mid = str(uuid.uuid4())
        status = "scheduled"
        score1 = None
        score2 = None

        if team2 is None:
            # Bye : victoire automatique pour team1 (on marque comme "bye")
            status = "bye"

        match = Match(
            id=mid,
            tournament_id=tournament_id,
            team1_id=team1.id,
            team2_id=team2.id if team2 else None,
            team1_name=team1.name,
            team2_name=team2.name if team2 else None,
            score_team1=score1,
            score_team2=score2,
            status=status,
            created_at=datetime.utcnow().isoformat() + "Z",
        )
        matches_for_tournament[mid] = match

    MATCHES_BY_TOURNAMENT[tournament_id] = matches_for_tournament
    return list(matches_for_tournament.values())


@app.get(
    "/tournaments/{tournament_id}/matches",
    response_model=List[Match],
)
async def list_matches(tournament_id: str):
    if tournament_id not in TOURNAMENTS:
        raise HTTPException(status_code=404, detail="Tournament not found")
    return list(MATCHES_BY_TOURNAMENT.get(tournament_id, {}).values())


@app.post(
    "/tournaments/{tournament_id}/matches/{match_id}/result",
    response_model=Match,
)
async def set_match_result(
    tournament_id: str, match_id: str, payload: MatchResult
):
    if tournament_id not in TOURNAMENTS:
        raise HTTPException(status_code=404, detail="Tournament not found")

    matches_for_tournament = MATCHES_BY_TOURNAMENT.get(tournament_id)
    if not matches_for_tournament or match_id not in matches_for_tournament:
        raise HTTPException(status_code=404, detail="Match not found")

    match = matches_for_tournament[match_id]

    if match.team2_id is None:
        raise HTTPException(
            status_code=400,
            detail="Impossible de saisir un résultat pour un match 'bye'.",
        )

    match.score_team1 = payload.score_team1
    match.score_team2 = payload.score_team2
    match.status = "finished"

    matches_for_tournament[match_id] = match
    MATCHES_BY_TOURNAMENT[tournament_id] = matches_for_tournament
    return match
