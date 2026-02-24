from pydantic import BaseModel, Field, model_validator, ValidationError
from enum import Enum
from datetime import datetime


class Rank(Enum):
    CADET = 1
    OFFICER = 2
    LIEUTENANT = 3
    CAPTAIN = 4
    COMMANDER = 5


class CrewMember(BaseModel):
    member_id: str = Field(..., min_length=3, max_length=10)
    name: str = Field(..., min_length=2, max_length=50)
    rank: Rank = Field(...)
    age: int = Field(..., ge=18, le=80)
    specialization: str = Field(..., min_length=3, max_length=30)
    years_experience: int = Field(..., ge=0, le=50)
    is_active: bool = Field(True)

    def __str__(self) -> str:
        return f'{self.name.title()} ({self.rank.name}) - ' \
               f'{self.specialization}'


class SpaceMission(BaseModel):
    mission_id: str = Field(..., min_length=5, max_length=15)
    mission_name: str = Field(..., min_length=3, max_length=100)
    destination: str = Field(..., min_length=3, max_length=50)
    launch_date: datetime = Field(...)
    duration_days: int = Field(..., ge=1, le=3650)
    crew: list[CrewMember] = Field(..., min_length=1, max_length=12)
    mission_status: str = Field('planned')
    budget_millions: float = Field(..., ge=1.0, le=10000.0)

    @model_validator(mode='after')
    def model_validator(self) -> 'SpaceMission':
        if not self.mission_id.startswith('M'):
            raise ValueError('mission_id must start with \'M\'')
        has_captain_or_commander = any(
            member.rank in [Rank.CAPTAIN, Rank.COMMANDER]
            for member in self.crew
        )
        if not has_captain_or_commander:
            raise ValueError('At least one crew member must be a '
                             'Captain or Commander')

        has_experienced_member = any(
            member.years_experience > 5
            for member in self.crew
        )
        if self.duration_days > 360 and not has_experienced_member:
            raise ValueError('For missions longer than 360 days, at '
                             'least one crew member must have more than'
                             ' 5 years of experience')

        all_members_active = all(member.is_active for member in self.crew)
        if not all_members_active:
            raise ValueError('All crew members must be active for the '
                             'mission to be valid')

        return self

    def __str__(self) -> str:
        lines = [
            f'Mission: {self.mission_name}',
            f'ID: {self.mission_id}',
            f'Destination: {self.destination}',
            f'Duration: {self.duration_days} days',
            f'Budget: ${self.budget_millions}M',
            f'Crew size: {len(self.crew)}',
            'Crew members:'
        ]
        for member in self.crew:
            lines.append(f'  - {member}')
        return '\n'.join(lines)


def print_validation_errors(e: ValidationError) -> None:
    print('\nValidation errors:')
    for error in list(e.errors()):
        if error['loc']:
            print(f" - {error['loc'][0]}: {error['msg']}")
        else:
            for err in error['msg'].lstrip('Value error, ').split(';'):
                print(f" - {err.strip()}")


def main() -> None:
    print('\nSpace Mission Crew Validation')
    print('=========================================')
    print('Valid mission created:')

    try:
        crew_members = [
            CrewMember(
                member_id='C001',
                name='Sarah Connor',
                rank=Rank.COMMANDER,
                age=40,
                specialization='Mission Command',
                years_experience=15,
                is_active=True
            ),
            CrewMember(
                member_id='C002',
                name='John Smith',
                rank=Rank.LIEUTENANT,
                age=35,
                specialization='Navigation',
                years_experience=10,
                is_active=True
            ),
            CrewMember(
                member_id='C003',
                name='Alice Johnson',
                rank=Rank.OFFICER,
                age=30,
                specialization='Engineering',
                years_experience=8,
                is_active=True
            )
        ]

        mission = SpaceMission(
            mission_id='M2026_MARS',
            mission_name='Mars Colony Establishment',
            destination='Mars',
            launch_date=datetime(2026, 3, 16),
            duration_days=400,
            crew=crew_members,
            budget_millions=2500.0
        )

        print(mission)

    except ValidationError as e:
        print_validation_errors(e)

    print('\n=========================================')
    print('Expected validation error:')
    try:
        crew_members = [
            CrewMember(
                member_id='C001',
                name='Sarah Connor',
                rank=Rank.CADET,
                age=40,
                specialization='Mission Command',
                years_experience=15,
                is_active=True
            ),
            CrewMember(
                member_id='C002',
                name='John Smith',
                rank=Rank.LIEUTENANT,
                age=35,
                specialization='Navigation',
                years_experience=10,
                is_active=True
            ),
            CrewMember(
                member_id='C003',
                name='Alice Johnson',
                rank=Rank.OFFICER,
                age=30,
                specialization='Engineering',
                years_experience=8,
                is_active=True
            )
        ]

        mission = SpaceMission(
            mission_id='M2026_MARS',
            mission_name='Mars Colony Establishment',
            destination='Mars',
            launch_date=datetime(2026, 3, 16),
            duration_days=400,
            crew=crew_members,
            budget_millions=2500.0
        )

        print(mission)

    except ValidationError as e:
        print_validation_errors(e)


if __name__ == '__main__':
    main()
