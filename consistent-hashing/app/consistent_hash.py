import hashlib
import bisect

class ConsistentHash:
    def __init__(self, virtual_nodes=100):
        self.virtual_nodes = virtual_nodes
        self.ring = {}
        self.sorted_keys = []
        self.nodes = set()
    
    def _hash(self, key: str) -> int:
        digest = hashlib.sha256(key.encode()).hexdigest()
        return int(digest, 16)
    
    def add_node(self, node: str):
        if node in self.nodes:
            return
        
        self.nodes.add(node)

        for i in range(self.virtual_nodes):
            virtual_key = f"{node}#{i}"
            hash_value = self._hash(virtual_key)

            self.ring[hash_value] = node
            self.sorted_keys.append(hash_value)
        
        self.sorted_keys.sort()
    

    def remove_node(self, node: str):
        if node not in self.nodes:
            return
        
        self.nodes.remove(node)

        for i in range(self.virtual_nodes):
            virtual_key = f"{node}#{i}"
            hash_value = self._hash(virtual_key)

            del self.ring[hash_value]
            self.sorted_keys.remove(hash_value)
    

    def get_node(self, key: str):
        if not self.ring:
            return None
        
        hash_value = self._hash(key)

        index = bisect.bisect(
            self.sorted_keys, hash_value
        )

        if index == len(self.sorted_keys):
            index = 0
        
        return self.ring[self.sorted_keys[index]]