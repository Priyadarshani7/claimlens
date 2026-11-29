
import uuid
from datetime import date, datetime

from sqlalchemy import String, Date, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func

from app.core.database import Base


class Policy(Base):
    __tablename__ = "policies"

    # Unique ID for every insurance policy
    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    # Unique insurance policy number
    policy_number: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    # Name of the insurance policy
    policy_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # Insurance company name
    insurer_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # Health, Motor, Life, etc.
    policy_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    # Policy validity start date
    start_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    # Policy validity end date
    end_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    # Automatically records when the policy is created
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
