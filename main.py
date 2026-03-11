import queue
import threading

from aggregation.main import start_polling
from resume.main import generate_resume

job_queue = queue.Queue()


def resume_worker():
    while True:
        job = job_queue.get()
        if job is None:
            break
        try:
            generate_resume(job)
        except Exception as e:
            print(f"[WARN] resume generation failed for {job.source_id}: {e}")
        finally:
            job_queue.task_done()


worker = threading.Thread(target=resume_worker, daemon=True)
worker.start()
start_polling(job_queue)
