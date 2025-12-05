import tkinter as tk
from tkinter import ttk, messagebox, filedialog

class UIManager:
    def __init__(self, root):
        self.root = root
        self.root.title("我的世界存档版本管理工具 (Git 版)")
        self.root.geometry("800x600")
        self.root.minsize(600, 500)

        self.path_var = tk.StringVar(value="C:\\Users\\YourName\\AppData\\Roaming\\.minecraft\\saves\\我的世界")
        self.savepoints = []  # 存档列表
        self.git_manager = None  # GitManager 实例

        self.create_widgets()

    def create_widgets(self):
        # 顶部：路径选择区域（统一使用 pack）
        frame_path = ttk.Frame(self.root, padding=10)
        frame_path.pack(fill="x", padx=10, pady=5)

        # 第一行：标签 + 输入框 + 浏览按钮
        frame_top = ttk.Frame(frame_path)
        frame_top.pack(fill="x", expand=True)

        ttk.Label(frame_top, text="存档路径:").pack(side="left", padx=5)
        entry_path = ttk.Entry(frame_top, textvariable=self.path_var, width=50)
        entry_path.pack(side="left", padx=5, fill="x", expand=True)
        btn_browse = ttk.Button(frame_top, text="浏览...", command=self.browse_path)
        btn_browse.pack(side="left", padx=5)

        # 第二行：示例路径提示
        example_text = "示例: C:\\Users\\YourName\\AppData\\Roaming\\.minecraft\\versions\\1.21.2\\saves\\newworld"
        label_example = ttk.Label(frame_path, text=example_text, foreground="gray", font=("Segoe UI", 8))
        label_example.pack(fill="x", padx=5, pady=(2, 0), anchor="w")

        # 中部：功能按钮区域
        frame_buttons = ttk.Frame(self.root, padding=10)
        frame_buttons.pack(fill="x", padx=10, pady=5)

        btn_init = ttk.Button(frame_buttons, text="初始化 Git 仓库", command=self.init_git)
        btn_init.pack(side="left", padx=5)

        btn_check = ttk.Button(frame_buttons, text="检测当前状态", command=self.check_status)
        btn_check.pack(side="left", padx=5)

        btn_save = ttk.Button(frame_buttons, text="立即存档并打标签", command=self.savepoint)
        btn_save.pack(side="left", padx=5)

        btn_rollback = ttk.Button(frame_buttons, text="回档到最近存档", command=self.rollback)
        btn_rollback.pack(side="left", padx=5)

        # 存档列表区域
        frame_list = ttk.LabelFrame(self.root, text="存档记录", padding=10)
        frame_list.pack(fill="both", expand=True, padx=10, pady=5)

        self.listbox_savepoints = tk.Listbox(frame_list, font=("Consolas", 10), height=10)
        self.listbox_savepoints.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(frame_list, orient="vertical", command=self.listbox_savepoints.yview)
        scrollbar.pack(side="right", fill="y")
        self.listbox_savepoints.config(yscrollcommand=scrollbar.set)

        # 列表操作按钮
        frame_list_buttons = ttk.Frame(frame_list)
        frame_list_buttons.pack(side="right", fill="y", padx=5)

        btn_rollback_selected = ttk.Button(frame_list_buttons, text="回档到选中存档",
                                           command=self.rollback_to_selected)
        btn_rollback_selected.pack(pady=5)

        btn_delete = ttk.Button(frame_list_buttons, text="删除选中存档", command=self.delete_tag)
        btn_delete.pack(pady=5)

        btn_refresh = ttk.Button(frame_list_buttons, text="刷新列表", command=self.refresh_list)
        btn_refresh.pack(pady=5)

        # 底部状态栏
        self.status_var = tk.StringVar(value="状态提示: 请先选择存档路径")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w", padding=5)
        status_bar.pack(fill="x", side="bottom")

        # 模拟初始数据（实际会从 Git 获取）
        self.refresh_list()

    def browse_path(self):
        path = filedialog.askdirectory(title="选择我的世界存档目录")
        if path:
            self.path_var.set(path)
            # 创建 GitManager 实例
            self.git_manager = GitManager(path)
            self.status_var.set(f"状态提示: 已选择路径 {path}")
            self.refresh_list()  # 刷新列表

    def init_git(self):
        if not self.git_manager:
            messagebox.showwarning("提示", "请先选择存档路径")
            return

        success, msg = self.git_manager.init_repo()
        if success:
            messagebox.showinfo("成功", msg)
            self.status_var.set(f"状态提示: {msg}")
        else:
            messagebox.showerror("错误", msg)
            self.status_var.set(f"状态提示: {msg}")

    def check_status(self):
        if not self.git_manager:
            messagebox.showwarning("提示", "请先选择存档路径")
            return

        success, msg = self.git_manager.get_status()
        if success:
            messagebox.showinfo("当前状态", msg)
            self.status_var.set(f"状态提示: {msg}")
        else:
            messagebox.showerror("错误", msg)
            self.status_var.set(f"状态提示: {msg}")

    def savepoint(self):
        if not self.git_manager:
            messagebox.showwarning("提示", "请先选择存档路径")
            return

        success, msg = self.git_manager.create_savepoint()
        if success:
            messagebox.showinfo("存档成功", msg)
            self.status_var.set(f"状态提示: {msg}")
            self.refresh_list()  # 刷新列表
        else:
            messagebox.showerror("错误", msg)
            self.status_var.set(f"状态提示: {msg}")

    def rollback(self):
        """回档到最近存档"""
        if not self.git_manager:
            messagebox.showwarning("提示", "请先选择存档路径")
            return

        success, tags = self.git_manager.get_tags()
        if not success:
            messagebox.showerror("错误", tags)
            self.status_var.set(f"状态提示: {tags}")
            return

        if not tags:
            messagebox.showwarning("提示", "没有找到任何存档点")
            self.status_var.set("状态提示: 没有找到任何存档点")
            return

        latest_tag = tags[0]  # 最新的在最前面
        confirm = messagebox.askyesno("确认回档", f"确定要回档到最近存档:\n{latest_tag}\n此操作不可逆！")
        if confirm:
            success, msg = self.git_manager.rollback_to_tag(latest_tag)
            if success:
                messagebox.showinfo("回档成功", msg)
                self.status_var.set(f"状态提示: {msg}")
            else:
                messagebox.showerror("错误", msg)
                self.status_var.set(f"状态提示: {msg}")

    def rollback_to_selected(self):
        """回档到选中存档"""
        if not self.git_manager:
            messagebox.showwarning("提示", "请先选择存档路径")
            return

        selected = self.listbox_savepoints.curselection()
        if not selected:
            messagebox.showwarning("提示", "请先选中一个存档点")
            return

        tag = self.listbox_savepoints.get(selected[0])
        confirm = messagebox.askyesno("确认回档", f"确定要回档到:\n{tag}\n此操作会覆盖当前存档，不可逆！")
        if confirm:
            success, msg = self.git_manager.rollback_to_tag(tag)
            if success:
                messagebox.showinfo("回档成功", msg)
                self.status_var.set(f"状态提示: {msg}")
            else:
                messagebox.showerror("错误", msg)
                self.status_var.set(f"状态提示: {msg}")

    def delete_tag(self):
        """删除选中存档点"""
        if not self.git_manager:
            messagebox.showwarning("提示", "请先选择存档路径")
            return

        selected = self.listbox_savepoints.curselection()
        if not selected:
            messagebox.showwarning("提示", "请先选中一个存档点")
            return

        tag = self.listbox_savepoints.get(selected[0])
        confirm = messagebox.askyesno("确认删除", f"确定要删除存档点:\n{tag}\n此操作不可逆！")
        if confirm:
            success, msg = self.git_manager.delete_tag(tag)
            if success:
                self.listbox_savepoints.delete(selected[0])
                self.status_var.set(f"状态提示: {msg}")
            else:
                messagebox.showerror("错误", msg)
                self.status_var.set(f"状态提示: {msg}")

    def refresh_list(self):
        """刷新存档列表"""
        if not self.git_manager:
            self.listbox_savepoints.delete(0, tk.END)
            self.listbox_savepoints.insert(tk.END, "请先选择存档路径")
            self.status_var.set("状态提示: 请先选择存档路径")
            return

        success, tags = self.git_manager.get_tags()
        if not success:
            self.listbox_savepoints.delete(0, tk.END)
            self.listbox_savepoints.insert(tk.END, f"错误: {tags}")
            self.status_var.set(f"状态提示: {tags}")
            return

        self.savepoints = tags
        self.listbox_savepoints.delete(0, tk.END)
        for tag in self.savepoints:
            self.listbox_savepoints.insert(tk.END, tag)

        if self.savepoints:
            self.status_var.set(f"状态提示: 共找到 {len(self.savepoints)} 个存档点")
        else:
            self.status_var.set("状态提示: 没有找到任何存档点")





import subprocess
import os
import re

class GitManager:
    def __init__(self, repo_path):
        """
        初始化 GitManager，指定存档目录
        :param repo_path: 我的世界存档目录（如 C:\\Users\\...\\saves\\world）
        """
        self.repo_path = repo_path
        self.git_executable = "git"  # 确保系统 PATH 中有 git

    def _run_git_command(self, command, capture_output=True):
        """
        执行 Git 命令
        :param command: 命令列表，如 ['git', 'status']
        :param capture_output: 是否捕获输出
        :return: (success: bool, output: str, error: str)
        """
        try:
            result = subprocess.run(
                command,
                cwd=self.repo_path,
                check=True,
                capture_output=capture_output,
                text=True,
                encoding='utf-8'
            )
            return True, result.stdout.strip(), ""
        except subprocess.CalledProcessError as e:
            return False, "", e.stderr.strip()
        except FileNotFoundError:
            return False, "", "Git 命令未找到，请安装 Git 并确保已添加到系统 PATH"

    def init_repo(self):
        """初始化 Git 仓库"""
        success, output, error = self._run_git_command([self.git_executable, "init"])
        if success:
            return True, "Git 仓库初始化成功"
        else:
            return False, error

    def is_git_repo(self):
        """检查当前目录是否已是 Git 仓库"""
        success, output, error = self._run_git_command([self.git_executable, "rev-parse", "--is-inside-work-tree"])
        return success

    def get_status(self):
        """获取当前 Git 状态"""
        success, output, error = self._run_git_command([self.git_executable, "status", "--porcelain"])
        if not success:
            return False, error

        if output == "":
            return True, "当前无未提交变更"

        # 解析变更文件
        changes = []
        for line in output.splitlines():
            status = line[:2].strip()
            filename = line[3:].strip()
            changes.append(f"{status} {filename}")

        return True, f"发现 {len(changes)} 个变更:\n" + "\n".join(changes)

    def get_tags(self):
        """获取所有 Git 标签（存档点）"""
        success, output, error = self._run_git_command([self.git_executable, "tag", "--list"])
        if not success:
            return False,error

        tags = output.splitlines()
        # 过滤出以 'savepoint/' 开头的标签（符合你的命名规范）
        savepoint_tags = [tag for tag in tags if tag.startswith("savepoint/")]
        savepoint_tags.sort(reverse=True)  # 最新的在前

        return True, savepoint_tags

    def create_savepoint(self, tag_name=None):
        """
        创建存档点：添加所有变更 + 提交 + 打标签
        :param tag_name: 标签名，如 "savepoint/20250405-1430"，若未提供则自动生成
        :return: (success: bool, message: str)
        """
        if tag_name is None:
            from datetime import datetime
            tag_name = f"savepoint/{datetime.now().strftime('%Y%m%d-%H%M')}"

        # 1. git add .
        success, output, error = self._run_git_command([self.git_executable, "add", "."])
        if not success:
            return False, f"添加文件失败: {error}"

        # 2. git commit -m "存档点: {tag_name}"
        commit_msg = f"存档点: {tag_name}"
        success, output, error = self._run_git_command([self.git_executable, "commit", "-m", commit_msg])
        if not success:
            return False, f"提交失败: {error}"

        # 3. git tag <tag_name>
        success, output, error = self._run_git_command([self.git_executable, "tag", tag_name])
        if not success:
            return False, f"打标签失败: {error}"

        return True, f"存档点 {tag_name} 创建成功"

    def rollback_to_tag(self, tag_name):
        """
        回档到指定标签
        :param tag_name: 标签名，如 "savepoint/20250405-1430"
        :return: (success: bool, message: str)
        """
        # 先检查标签是否存在
        success, tags = self.get_tags()
        if not success:
            return False
        if tag_name not in tags:
            return False, f"标签 {tag_name} 不存在"

        # 执行回档
        success, output, error = self._run_git_command([self.git_executable, "reset", "--hard", tag_name])
        if not success:
            return False, f"回档失败: {error}"

        return True, f"已回档到 {tag_name}"

    def delete_tag(self, tag_name):
        """
        删除指定标签
        :param tag_name: 标签名
        :return: (success: bool, message: str)
        """
        success, output, error = self._run_git_command([self.git_executable, "tag", "-d", tag_name])
        if not success:
            return False, f"删除标签失败: {error}"
        return True, f"标签 {tag_name} 已删除"

# =============================
# 主程序入口
# =============================
if __name__ == "__main__":
    root = tk.Tk()
    app = UIManager(root)
    root.mainloop()
