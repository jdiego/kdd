def reset_stuck_jobs():
    """Marca como REVOKED jobs ativos há mais de 30 minutos."""
    ...


class LockJanitor:
    def delete_locks_from_finished_jobs(self):
        ...
