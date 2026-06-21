import hashlib
import json


class AppCache:
    def __init__(self):
        self.interactions_cache = {}
        self.graph_image_cache = {}
        self.heatmap_cache = {}

    def interactions_key(self, scope, value):
        return (scope, value)

    def graph_key(self, graph_type, process_id=None, version=None, status=None, zoom=None):
        return (graph_type, process_id, version, status, zoom)

    def heatmap_key(self, interactions):
        payload = json.dumps(interactions, sort_keys=True, default=str)
        return hashlib.sha256(payload.encode('utf-8')).hexdigest()

    def invalidate_process(self, process_id):
        self.interactions_cache = {
            k: v for k, v in self.interactions_cache.items()
            if not (k[0] == 'process' and k[1] == process_id)
        }
        self.graph_image_cache = {
            k: v for k, v in self.graph_image_cache.items()
            if k[1] != process_id
        }
        self.heatmap_cache.clear()

    def invalidate_global(self):
        self.interactions_cache.clear()
        self.graph_image_cache.clear()
        self.heatmap_cache.clear()
