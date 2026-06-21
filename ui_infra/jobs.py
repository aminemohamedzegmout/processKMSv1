from concurrent.futures import ThreadPoolExecutor
from itertools import count
import threading


class BackgroundJobManager:
    def __init__(self, root, max_workers=3):
        self.root = root
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self._counter = count(1)
        self._latest_by_feature = {}
        self._cancelled = set()
        self._lock = threading.Lock()

    def cancel_feature(self, feature_name):
        with self._lock:
            job_id = self._latest_by_feature.get(feature_name)
            if job_id is not None:
                self._cancelled.add(job_id)

    def run_job(self, feature_name, fn, on_success, on_error):
        with self._lock:
            job_id = next(self._counter)
            prev_id = self._latest_by_feature.get(feature_name)
            self._latest_by_feature[feature_name] = job_id
            if prev_id is not None:
                self._cancelled.add(prev_id)

        def is_cancelled():
            with self._lock:
                return job_id in self._cancelled

        def worker():
            try:
                result = fn(is_cancelled)
            except Exception as exc:
                self.root.after(0, lambda: on_error(exc))
                return

            def deliver():
                with self._lock:
                    is_latest = self._latest_by_feature.get(feature_name) == job_id
                    cancelled = job_id in self._cancelled
                    self._cancelled.discard(job_id)
                if is_latest and not cancelled:
                    on_success(result)

            self.root.after(0, deliver)

        self.executor.submit(worker)
