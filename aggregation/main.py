import time
from aggregation.collection.main import collect_jobs


def start_polling(job_queue=None):
    while True:
        collect_jobs(job_queue)
        time.sleep(3600)


if __name__ == "__main__":
    start_polling()
