import psutil
import subprocess
import time
import os
from pathlib import Path
from datetime import datetime
class MinecraftGitSaver:
    def __init__(self, world_dir, remote_repo=False, remote_branch="master"):
        self.world_dir = Path(world_dir).resolve()
        self.remote_repo = remote_repo
        self.remote_branch = remote_branch
        self.game_started = False  # 新增状态变量：记录是否曾检测到游戏启动
        self.count = 0 # 记录循环次数
    def is_minecraft_running(self):
        for proc in psutil.process_iter(['name']):
            try:
                info = proc.info
                if info["name"] == "java.exe":
                    print("游戏已经启动")
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                pass
        return False
    def run_git_commit(self):
        """执行 Git 提交操作"""
        os.chdir(self.world_dir)
        try:
            subprocess.run(["git", "add", "."], check=True, capture_output=True, text=True)
            current_time = datetime.now().strftime("%Y-%m-%d:%H-%M")
            subprocess.run(["git", "commit", "-m", f"commitTime:{current_time}"], check=True, capture_output=True, text=True)
            print("Git 提交成功")
        except subprocess.CalledProcessError as e:
            print(f"Git 提交失败: {e}")
            print(f"错误输出: {e.stderr}")
            return False

        if self.remote_repo:
            try:
                subprocess.run(["git", "push", "origin", self.remote_branch], check=True, capture_output=True, text=True)
                print("推送远程仓库成功")
            except subprocess.CalledProcessError as e:
                print(f"推送失败: {e}")
                print(f"错误输出: {e.stderr}")
                return False
        return True
# 开启游戏的时间和退出游戏的包含一个节点,即可实现提交
    def monitor_minecraft(self):
        """持续监控 Minecraft 进程，仅在游戏启动后退出时执行提交"""
        print("脚本启动，正在监控 Minecraft")
        print(f"监控目录: {self.world_dir}")

        while True or self.count > 5:
            is_running = self.is_minecraft_running()

            if is_running:
                # 如果游戏当前正在运行，且之前未被记录为启动，则标记已启动
                if not self.game_started:
                    self.game_started = True
                    print("Minecraft 已启动，等待退出")
            else:
                # 如果游戏已退出，且之前曾被记录为启动，则执行提交并退出脚本
                if self.game_started:
                    print("Minecraft 已退出，开始提交版本")
                    self.run_git_commit()
                    print("脚本执行完毕，即将退出")
                    break

            time.sleep(5)  # 进入游戏的时间要大于十分钟一定被扫到,一个小时自动停止或者四十分钟后进入游戏
            self.count += 1
if __name__ == "__main__":
    saver = MinecraftGitSaver(
        world_dir=r"D:\MC\.minecraft\versions\1.21.9-Fabric 0.17.2\saves\NewWorld",
        remote_repo=False,
        remote_branch="master"
    )
    saver.monitor_minecraft()
