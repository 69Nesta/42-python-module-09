from pydantic import BaseModel, Field, ValidationError
from datetime import datetime


class SpaceStation(BaseModel):
    station_id: str = Field(str, max_length=10, min_length=3)
    name: str = Field(str, max_length=50, min_length=1)
    crew_size: int = Field(int, ge=1, le=20)
    power_level: float = Field(float, ge=0.0, le=100.0)
    oxygen_level: float = Field(float, ge=0.0, le=100.0)
    last_maintenance: datetime = Field(datetime)
    is_operational: bool = Field(True)
    notes: str = Field(str, max_length=200)

    def display(self) -> None:
        print(f"ID: {self.station_id}")
        print(f"Name: {self.name}")
        print(f"Crew: {self.crew_size} people")
        print(f"Power: {self.power_level:.1f}%")
        print(f"Oxygen: {self.oxygen_level:.1f}%")
        status = 'Operational' if self.is_operational else 'Non-operational'
        print(f"Status: {status}")


def main() -> None:
    print('Space Station Data Validation')
    print('========================================')
    print('Valid station created:')
    station: SpaceStation = SpaceStation(
        station_id="ISS001",
        name="International Space Station",
        crew_size=6,
        power_level=85.5,
        oxygen_level=90.0,
        last_maintenance=datetime(2024, 5, 1, 12, 0),
        is_operational=True,
        notes="All systems nominal."
    )
    station.display()

    print('\n========================================')
    print('Expected validation error:')
    try:
        invalid_station = SpaceStation(
            station_id="ISS002",
            name="Test Station",
            crew_size=42,  # Invalid crew size
            power_level=50.0,
            oxygen_level=50.0,
            last_maintenance=datetime(2024, 5, 1, 12, 0),
            is_operational=True,
            notes="This should fail."
        )
        invalid_station.display()
    except ValidationError as e:
        print('\nValidations errors:')
        for error in e.errors():
            print(f" - {error['loc'][0]}: {error['msg']}")


if __name__ == '__main__':
    main()
