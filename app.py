import os
import sys
from cryptography.hazmat.backends import default_backend
from VeriCenter import file_to_blockchain, verify_file_from_blockchain
from blockchain_lab_package.rsa_key_generator import generate_rsa_keys


def input_file_path(prompt: str) -> str:
    """封装文件路径输入，验证文件存在性"""
    while True:
        file_path = input(prompt).strip()
        if not file_path:
            print("⚠️  路径不能为空，请重新输入！")
            continue
        if os.path.exists(file_path):
            return file_path
        else:
            print(f"❌ 文件不存在：{file_path}，请重新输入！")

def main():
    """用户交互主程序"""
    # 清屏（跨平台兼容）
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print("=" * 60)
    print("🎨 区块链文件签名与验证工具 - 交互式客户端")
    print("=" * 60)
    
    while True:
        # 显示主菜单
        print("\n请选择操作：")
        print("[1] 📤 文件签名并上链")
        print("[2] 🔍 验证文件（完整性+数字签名）")
        print("[3] 🔑 生成RSA密钥对")
        print("[4] ✏️  新签名")
        print("[5] 🚪 退出程序")
        
        # 获取用户选择
        choice = input("\n输入选项编号（1-5）：").strip()
        
        # 1. 文件签名上链
        if choice == "1":
            print("\n----- 文件签名并上链 -----")
            file_path = input_file_path("请输入要上链的文件路径：")
            private_key_path = input_file_path("请输入私钥文件路径（.pem）：")
            
            print("\n🚀 开始处理文件上链...")
            chain, merkle_root, signature = file_to_blockchain(file_path, private_key_path)
            if chain:
                print("\n🎉 签名上链操作完成！")
                if merkle_root:
                    print(f"🌳 文件默克尔根：{merkle_root}")
                input("\n按回车键返回主菜单...")
        
        # 2. 文件验证
        elif choice == "2":
            print("\n----- 验证文件 -----")
            file_path = input_file_path("请输入要验证的文件路径：")
            public_key_path = input_file_path("请输入公钥文件路径（.pem）：")
            
            print("\n🔍 开始验证文件...")
            result = verify_file_from_blockchain(file_path, public_key_path)
            print(f"\n📌 验证操作完成 → 最终结果：{'✅ 通过' if result else '❌ 失败'}")
            input("\n按回车键返回主菜单...")
        
        # 3. 生成密钥对
        elif choice == "3":
            if os.path.exists("my_private.pem") and os.path.exists("my_public.pem"):
                print("密钥已存在")
                input("\n按回车键返回主菜单...")
            else:
                generate_rsa_keys("my_private.pem", "my_public.pem", 2048)
                input("\n按回车键返回主菜单...")
        elif choice == '4':
            from WriteBoard import start_pad
            start_pad()
        
        # 5. 退出程序
        elif choice == "5":
            print("\n👋 感谢使用，程序已退出！")
            sys.exit(0)
        
        # 无效选项
        else:
            print(f"\n❌ 无效选项：{choice}，请输入1-5之间的数字！")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  用户手动中断操作，程序退出！")
    except Exception as e:
        print(f"\n❌ 程序运行出错：{str(e)}")
        sys.exit(1)