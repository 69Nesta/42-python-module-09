from pydantic import BaseModel, Field, ValidationError, model_validator
from enum import Enum
from datetime import datetime


class ContactType(str, Enum):
    RADIO = 'radio'
    VISUAL = 'visual'
    PHYSICAL = 'physical'
    TELEPATHIC = 'telepathic'


class AlienContact(BaseModel):
    contact_id: str = Field(..., min_length=5, max_length=15)
    timestamp: datetime = Field(...)
    location: str = Field(..., min_length=3, max_length=100)
    contact_type: ContactType = Field(...)
    signal_strength: float = Field(..., ge=0.0, le=10.0)
    duration_minutes: int = Field(..., ge=1, le=1440)
    witness_count: int = Field(ge=1, le=100)
    message_received: str = Field('', max_length=500)
    is_verified: bool = Field(False)

    @model_validator(mode='after')
    def custom_validation(self) -> 'AlienContact':
        errors = []
        if (not self.contact_id.startswith('AC')):
            errors.append("contact_id must start with 'AC'")

        if (self.contact_type == ContactType.PHYSICAL
           and not self.is_verified):
            errors.append("PHYSICAL contacts must be verified "
                          "(is_verified=True)")

        if (self.contact_type == ContactType.TELEPATHIC
           and self.signal_strength <= 3.0):
            errors.append("TELEPATHIC contacts require signal_strength > 3.0")

        if (self.signal_strength > 7.0 and not self.message_received):
            errors.append("signal_strength > 7.0 requires a "
                          "non-empty message_received")

        if errors:
            raise ValueError(';'.join(errors))

        return self

    def __str__(self) -> str:
        lines = [
            f'ID: {self.contact_id}',
            f'Type: {self.contact_type}',
            f'Location: {self.location}',
            f'Signal: {self.signal_strength:.1f}/10',
            f'Duration: {self.duration_minutes} minutes',
            f'Witnesses: {self.witness_count}',
        ]
        if self.message_received:
            lines.append(f"Message: '{self.message_received}'")
        status = 'Verified' if self.is_verified else 'Unverified'
        lines.append(f'Status: {status}')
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
    print('Alien Contact Log Validation')
    print('======================================')
    print('Valid contact report:')
    try:
        alien_contact = AlienContact(
            contact_id='AC12345',
            timestamp=datetime(2024, 6, 1, 14, 30),
            location='Sector 7G',
            contact_type=ContactType.RADIO,
            signal_strength=5.5,
            duration_minutes=30,
            witness_count=3,
            message_received='Hello from the stars!',
            is_verified=True
        )
        print(alien_contact)
    except ValidationError as e:
        print_validation_errors(e)

    print('\n======================================')
    print('Expected validation error:')
    try:
        invalid_contact = AlienContact(
            contact_id='12345',  # Invalid ID (does not start with 'AC')
            timestamp=datetime(2024, 6, 1, 14, 30),
            location='Sector 7G',
            contact_type=ContactType.PHYSICAL,
            signal_strength=5.5,
            duration_minutes=30,
            witness_count=3,
            message_received='This should fail.',
            is_verified=False  # Invalid for PHYSICAL contact
        )
        print(invalid_contact)
    except ValidationError as e:
        print_validation_errors(e)


if __name__ == '__main__':
    main()
