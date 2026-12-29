CREATE OR REPLACE FUNCTION get_tasks_to_process(num_tasks integer)
RETURNS SETOF task_processor_task AS $$
DECLARE
    row_to_return task_processor_task;
    abandoned_task task_processor_task;
BEGIN
    -- Release tasks whose worker died or failed to write the result before the lock expired
    -- (timeout, or one day for tasks without a timeout, plus one minute grace period for overhead),
    -- recording the abandoned run as a failure so that the retry limit still applies
    FOR abandoned_task IN
        SELECT *
        FROM task_processor_task
        WHERE is_locked = TRUE AND completed = FALSE AND locked_at IS NOT NULL
          AND locked_at < NOW() - COALESCE(timeout, INTERVAL '1 day') - INTERVAL '1 minute'
        FOR UPDATE SKIP LOCKED
    LOOP
        INSERT INTO task_processor_taskrun (started_at, finished_at, result, error_details, task_id)
        VALUES (
            abandoned_task.locked_at,
            NOW(),
            'FAILURE',
            'TaskAbandonedError: no result was written before the SQL reaper unlocked the task',
            abandoned_task.id
        );
        UPDATE task_processor_task
        SET is_locked = FALSE, locked_at = NULL, num_failures = num_failures + 1
        WHERE id = abandoned_task.id;
    END LOOP;

    -- Select the tasks that needs to be processed
    FOR row_to_return IN
        SELECT *
        FROM task_processor_task
        WHERE num_failures < 3 AND scheduled_for < NOW() AND completed = FALSE AND is_locked = FALSE
        ORDER BY priority ASC, scheduled_for ASC, created_at ASC
        LIMIT num_tasks
        -- Select for update to ensure that no other workers can select these tasks while in this transaction block
        FOR UPDATE SKIP LOCKED
    LOOP
        -- Lock every selected task(by updating `is_locked` to true)
        UPDATE task_processor_task
        -- Lock this row by setting is_locked True, so that no other workers can select these tasks after this
        -- transaction is complete (but the tasks are still being executed by the current worker)
        SET is_locked = TRUE, locked_at = NOW()
        WHERE id = row_to_return.id;
        -- If we don't explicitly update the columns here, the client will receive a row
        -- that is locked but still shows `is_locked` as `False` and `locked_at` as `None`.
        row_to_return.is_locked := TRUE;
        row_to_return.locked_at := NOW();
        RETURN NEXT row_to_return;
    END LOOP;

    RETURN;
END;
$$ LANGUAGE plpgsql
