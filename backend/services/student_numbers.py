from sqlalchemy import exists, select
from sqlalchemy.dialects.postgresql import insert as postgres_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from backend.database import Session
from backend.models import Student, StudentNumber

def backfill_student_numbers():
    """Assign numbers to students saved before display numbers were introduced."""
    with Session.begin() as db:
        missing = db.scalars(
            select(Student.id)
            .where(~exists(select(StudentNumber.number).where(StudentNumber.student_id == Student.id)))
            .order_by(Student.created_at, Student.id)
        ).all()
        if missing:
            insert = sqlite_insert if db.bind.dialect.name == "sqlite" else postgres_insert
            stmt = insert(StudentNumber).on_conflict_do_nothing(index_elements=["student_id"])
            db.execute(stmt, [{"student_id": student_id} for student_id in missing])

def prediction_result(prediction):
    number = prediction.record.student.display_number
    return {**prediction.result, "student_number": number.number if number else None}
