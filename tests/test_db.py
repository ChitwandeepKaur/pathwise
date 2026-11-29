from pathlib import Path

from sqlmodel import Session

from pathwise.db import ProgressStatus, TopicProgress, create_db_engine, init_db


def test_progress_persists_after_reopening_database(tmp_path: Path) -> None:
    database_url = f"sqlite:///{tmp_path / 'progress.db'}"
    writer_engine = create_db_engine(database_url)
    init_db(writer_engine)

    with Session(writer_engine) as session:
        session.add(
            TopicProgress(
                topic_id="dsa.arrays",
                status=ProgressStatus.COMPLETED,
            )
        )
        session.commit()

    writer_engine.dispose()

    reader_engine = create_db_engine(database_url)
    with Session(reader_engine) as session:
        saved = session.get(TopicProgress, "dsa.arrays")
        assert saved is not None
        assert saved.status is ProgressStatus.COMPLETED

    reader_engine.dispose()