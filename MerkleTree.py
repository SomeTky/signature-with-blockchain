import hashlib

class MerkleTree:
    """简单的默克尔树，用于从数据块列表生成 Merkle root"""
    def __init__(self, data_chunks):
        """
        data_chunks: list of bytes
        """
        self.leaves = [hashlib.sha256(chunk).digest() for chunk in data_chunks]
        self.root = self._build_tree(self.leaves)

    def _build_tree(self, nodes):
        if len(nodes) == 0:
            return hashlib.sha256(b"").digest()
        if len(nodes) == 1:
            return nodes[0]

        new_level = []
        for i in range(0, len(nodes), 2):
            left = nodes[i]
            right = nodes[i + 1] if i + 1 < len(nodes) else left  # 奇数节点复制最后一个
            combined = left + right
            new_level.append(hashlib.sha256(combined).digest())
        return self._build_tree(new_level)

    def get_root_hex(self):
        return self.root.hex()
