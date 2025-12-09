# tests/test_db.py
import tempfile
import os
from todo_app import db


def test_crud_operations(tmp_path):
    db_file = str(tmp_path / "test_tasks.db")
    db.init_db(db_file)

    # create
    t1 = db.create_task(db_file, "Task 1", "desc 1")
    assert t1.id is not None
    assert t1.title == "Task 1"
    assert not t1.completed

    # get_tasks
    all_tasks = db.get_tasks(db_file)
    assert len(all_tasks) == 1

    # update
    updated = db.update_task(db_file, t1.id, title="Task 1 updated", completed=True)
    assert updated.title == "Task 1 updated"
    assert updated.completed

    # get_task
    got = db.get_task(db_file, t1.id)
    assert got.title == "Task 1 updated"

    # delete
    db.delete_task(db_file, t1.id)
    remaining = db.get_tasks(db_file)
    assert len(remaining) == 0

    # deleting non-existent raises
    try:
        db.delete_task(db_file, 9999)
        assert False, "should have raised"
    except KeyError:
        pass
