from .database import SessionLocal
from .models import Denomination


def seed_denominations():

    db = SessionLocal()

    denominations = [
        (500, 10),
        (200, 10),
        (100, 20),
        (50, 20),
        (20, 30),
        (10, 30),
    ]

    for value, count in denominations:

        existing = (
            db.query(Denomination)
            .filter(
                Denomination.value == value
            )
            .first()
        )

        if not existing:

            denomination = Denomination(
                value=value,
                available_count=count
            )

            db.add(denomination)

    db.commit()
    db.close()

    print("Denominations seeded successfully.")


if __name__ == "__main__":
    seed_denominations()