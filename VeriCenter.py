import json
import os
from MerkleTree import MerkleTree
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.backends import default_backend
from blockchain_lab_package.simple_blockchain import Blockchain, Block
from cryptography.exceptions import InvalidSignature

# 配置常量
CHUNK_SIZE = 4096   # 文件分块大小（字节）
BLOCKCHAIN_FILE = "blockchain_data.json"  # 区块链存储文件

def calculate_file_merkle_root(filepath):
    """分块读取文件并返回默克尔根的十六进制字符串"""
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"文件不存在：{filepath}")
        
    chunks = []
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(CHUNK_SIZE)
            if not chunk:
                break
            chunks.append(chunk)
    tree = MerkleTree(chunks)
    return tree.get_root_hex()

def sign_hash(hash_value, private_key_path):
    """使用 RSA 私钥对哈希值（十六进制字符串）进行签名"""
    if not os.path.exists(private_key_path):
        raise FileNotFoundError(f"私钥文件不存在：{private_key_path}")
        
    with open(private_key_path, "rb") as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(),
            password=None,
            backend=default_backend()
        )

    signature = private_key.sign(
        hash_value.encode(),
        padding.PKCS1v15(),
        hashes.SHA256()
    )
    return signature

def load_existing_blockchain():
    """加载已存在的区块链，不存在则返回新链"""
    chain = Blockchain()
    if not os.path.exists(BLOCKCHAIN_FILE):
        return chain  # 无旧数据，返回新链
    
    # 加载历史区块链数据
    with open(BLOCKCHAIN_FILE, "r") as f:
        blockchain_data = json.load(f)
    
    # 重建区块链
    chain.chain = []
    for block_data in blockchain_data:
        block = Block(
            block_data["index"],
            block_data["timestamp"],
            block_data["data"],
            block_data["previous_hash"]
        )
        block.hash = block_data["hash"]
        chain.chain.append(block)
    
    # 验证历史链完整性（防止被篡改）
    if not chain.is_chain_valid():
        raise Exception("❌ 历史区块链数据已被篡改，无法加载！")
    return chain

def check_duplicate_file(chain, target_file):
    """检查文件是否已经上链，避免重复添加"""
    for block in chain.chain[1:]:  # 跳过创世块
        if f"PixelArt:{target_file}" in block.data:
            return True
    return False

def verify_signature(hash_value, signature_bytes, public_key_path):
    """使用 RSA 公钥验证数字签名"""
    with open(public_key_path, "rb") as key_file:
        public_key = serialization.load_pem_public_key(
            key_file.read(),
            backend=default_backend()
        )

    try:
        public_key.verify(
            signature_bytes,
            hash_value.encode(),
            padding.PKCS1v15(),
            hashes.SHA256()
        )
        return True
    except InvalidSignature:
        return False

def find_block_by_filename(chain, target_filename):
    """
    遍历区块链，查找目标文件对应的区块
    :param chain: 区块链对象
    :param target_filename: 要验证的文件名
    :return: 找到的区块 / None（未找到）
    """
    # 跳过创世块（index=0），遍历所有数据区块
    for block in chain.chain[1:]:
        if f"PixelArt:{target_filename}" in block.data:
            return block
    return None

def file_to_blockchain(file_path, private_key_path):
    """
    将文件生成默克尔根 → 私钥签名 → 上链 → 验证 → 导出区块链数据
    :param file_path: 待上链的文件路径（如 signature.png）
    :param private_key_path: 私钥文件路径（如 my_private.pem）
    :return: 区块链对象、默克尔根、数字签名
    """
    try:
        # 1. 加载历史区块链（核心：保留所有记录，追加新块）
        chain = load_existing_blockchain()

        # 2. 防重复：检查文件是否已上链
        if check_duplicate_file(chain, file_path):
            print(f"⚠️  文件 {file_path} 已存在于区块链中，无需重复上链")
            return chain, None, None

        # 3. 计算文件的默克尔根
        merkle_root = calculate_file_merkle_root(file_path)
        print(f"📄 文件：{file_path}")
        print(f"🌳 默克尔根: {merkle_root}")

        # 4. 对默克尔根进行签名
        signature = sign_hash(merkle_root, private_key_path)
        print(f"✍️  数字签名（hex）: {signature.hex()}")

        # 5. 追加区块到区块链末尾
        record = f"PixelArt:{file_path}|MerkleRoot:{merkle_root}|Signature:{signature.hex()}"
        chain.add_block(record)
        print(f"✅ 区块已追加到区块链末尾")

        # 6. 验证完整区块链完整性
        is_valid = chain.is_chain_valid()
        print(f"🔍 区块链完整性验证: {'✓ 有效' if is_valid else '✗ 无效'}")

        # 7. 导出完整区块链数据（历史+新数据）
        blockchain_data = []
        for block in chain.chain:
            blockchain_data.append({
                "index": block.index,
                "timestamp": block.timestamp,
                "data": block.data,
                "previous_hash": block.previous_hash,
                "hash": block.hash
            })

        with open(BLOCKCHAIN_FILE, "w") as f:
            json.dump(blockchain_data, f, indent=2)

        # 8. 打印提示信息
        print(f"\n💾 区块链数据已导出到 {BLOCKCHAIN_FILE}")
        return chain, merkle_root, signature

    except Exception as e:
        print(f"❌ 上链失败：{str(e)}")
        return None, None, None

# ====================== 【封装完成】核心验证函数 ======================
def verify_file_from_blockchain(target_file, public_key_path):
    """
    从区块链中验证指定文件（封装完整验证流程）
    :param target_file: 要验证的文件名
    :param public_key_path: 公钥文件路径
    :return: 验证结果（True=通过，False=失败）
    """
    # 1. 加载并重建区块链
    try:
        with open(BLOCKCHAIN_FILE, "r") as f:
            blockchain_data = json.load(f)
    except FileNotFoundError:
        print(f"❌ 错误：区块链文件 {BLOCKCHAIN_FILE} 不存在！")
        return False

    chain = Blockchain()
    chain.chain = []
    for block_data in blockchain_data:
        block = Block(
            block_data["index"],
            block_data["timestamp"],
            block_data["data"],
            block_data["previous_hash"]
        )
        block.hash = block_data["hash"]
        chain.chain.append(block)

    # 2. 验证区块链整体完整性
    chain_valid = chain.is_chain_valid()
    print(f"区块链完整性验证: {'✓ 通过（数据未被篡改）' if chain_valid else '✗ 失败（数据可能被篡改！）'}")
    if not chain_valid:
        print("❌ 区块链已被篡改，终止验证")
        return False

    # 3. 根据文件名查找对应区块
    target_block = find_block_by_filename(chain, target_file)
    if not target_block:
        print(f"❌ 错误：文件 {target_file} 未在区块链中上链！")
        return False

    # 4. 解析区块数据
    data_str = target_block.data
    parts = data_str.split("|")
    filename = parts[0].split(":")[1]
    original_merkle_root = parts[1].split(":")[1]
    signature_hex = parts[2].split(":")[1]
    signature = bytes.fromhex(signature_hex)

    # 5. 打印验证信息
    print(f"\n===== 开始验证文件：{filename} =====")
    print(f"  所在区块高度: {target_block.index}")
    print(f"  链上存储默克尔根: {original_merkle_root}")

    # 6. 验证文件内容
    try:
        computed_merkle_root = calculate_file_merkle_root(filename)
    except FileNotFoundError:
        print(f"❌ 错误：本地文件 {filename} 不存在！")
        return False

    print(f"  本地文件默克尔根: {computed_merkle_root}")
    root_match = computed_merkle_root == original_merkle_root
    print(f"  默克尔根匹配: {'✓ 一致' if root_match else '✗ 不一致'}")

    # 7. 验证数字签名
    signature_valid = verify_signature(original_merkle_root, signature, public_key_path)
    print(f"数字签名验证: {'✓ 通过（签名有效，确认来自原作者）' if signature_valid else '✗ 失败（签名无效！）'}")

    # 8. 综合判断
    print("\n===== 最终验证结果 =====")
    final_result = chain_valid and signature_valid and root_match
    if final_result:
        print("✅ 文件验证完全通过！")
        print("  1. 区块链完整未篡改")
        print("  2. 数字签名有效，来源可信")
        print("  3. 文件内容完整未修改")
    else:
        print("❌ 文件验证失败！")
        if not signature_valid:
            print("  ⚠ 签名无效，文件可能被伪造")
        if not root_match:
            print("  ⚠ 文件内容已被修改")
    
    return final_result
