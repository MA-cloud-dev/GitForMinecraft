import os
import subprocess
import sys

class MinecraftVersionRollback:
    def __init__(self, world_dir):
        self.world_dir = os.path.abspath(world_dir)
        self.git_dir = self.world_dir  # 假设世界目录就是 Git 仓库根目录
        if not os.path.exists(os.path.join(self.git_dir, ".git")):
            print(f"错误：{self.git_dir} 不是 Git 仓库！请先初始化：git init")
            sys.exit(1)

    def get_git_commits(self):
        """获取所有 Git 提交记录（带编号）"""
        cmd = ["git", "log", "--oneline", "--reflog"]
        result = subprocess.run(cmd, cwd=self.git_dir, capture_output=True, text=True, encoding='utf-8')
        if result.returncode != 0:
            print(f"获取提交记录失败：{result.stderr}")
            return []

        lines = result.stdout.strip().splitlines()
        commits = []
        for i, line in enumerate(lines):
            commit_hash = line.split()[0]
            commit_msg = " ".join(line.split()[1:])
            commits.append((i + 1, commit_hash, commit_msg))
        return commits

    def show_commits(self, commits):
        """显示提交记录"""
        print("\n" + "=" * 80)
        print("  Minecraft 世界版本历史（最近 20 条）")
        print("=" * 80)
        for idx, commit_hash, commit_msg in commits:
            print(f"{idx:2d} | | {commit_msg}")
        print("=" * 80)

    def select_commit(self, commits):
        """让用户选择回退到哪个版本"""
        while True:
            try:
                choice = input("\n请选择要回退到的版本编号（输入 q 退出）: ").strip()
                if choice.lower() == 'q':
                    print("退出回退操作。")
                    return None
                idx = int(choice)
                if 1 <= idx <= len(commits):
                    return commits[idx - 1][1]  # 返回 commit_hash
                else:
                    print(f"无效编号，请输入 1 - {len(commits)}")
            except ValueError:
                print("请输入数字或 q 退出。")

    def rollback_to_commit(self, commit_hash):
        """执行回退操作（git reset --hard）"""
        print(f"\n正在回退到版本: {commit_hash}")
        cmd = ["git", "reset", "--hard", commit_hash]
        result = subprocess.run(cmd, cwd=self.git_dir, capture_output=True, text=True, encoding='utf-8')
        if result.returncode == 0:
            print(f" 回退成功！当前状态已恢复到 {commit_hash}")
            return True
        else:
            print(f" 回退失败：{result.stderr}")
            return False

    def run(self):
        print(f"脚本启动，正在监控世界目录: {self.world_dir}")
        commits = self.get_git_commits()
        if not commits:
            print("没有找到任何 Git 提交记录。")
            return

        self.show_commits(commits)
        commit_hash = self.select_commit(commits)
        if commit_hash:
            self.rollback_to_commit(commit_hash)
if __name__ == "__main__":
    world_dir = r"D:\MC\.minecraft\versions\1.21.9-Fabric 0.17.2\saves\NewWorld"
    rollback = MinecraftVersionRollback(world_dir)
    rollback.run()
