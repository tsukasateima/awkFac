import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import json
import os
from typing import List, Dict, Any
import re


class AWKCommandGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("AWK命令生成器")
        self.root.geometry("1000x800")

        # 配置项存储
        self.configs = {}
        self.current_config_name = ""

        # 匹配条件存储
        self.conditions = []

        # 修改规则存储
        self.modification_rules = []

        self.setup_ui()
        self.load_configs_list()

    def setup_ui(self):
        # 创建主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # 配置行权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

        # 文件信息部分
        self.create_file_section(main_frame)

        # 匹配条件部分
        self.create_conditions_section(main_frame)

        # 修改规则部分
        self.create_modifications_section(main_frame)

        # 配置管理部分
        self.create_config_section(main_frame)

        # 输出部分
        self.create_output_section(main_frame)

        # 按钮部分
        self.create_buttons(main_frame)

    def create_file_section(self, parent):
        file_frame = ttk.LabelFrame(parent, text="文件设置", padding="10")
        file_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        # 文件名
        ttk.Label(file_frame, text="文件名:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.filename_var = tk.StringVar()
        ttk.Entry(file_frame, textvariable=self.filename_var, width=30).grid(row=0, column=1, sticky=tk.W)
        ttk.Button(file_frame, text="浏览", command=self.browse_file).grid(row=0, column=2, padx=(5, 0))

        # 表头行数
        ttk.Label(file_frame, text="表头行数:").grid(row=1, column=0, sticky=tk.W, padx=(0, 5), pady=(5, 0))
        self.header_rows_var = tk.StringVar(value="0")
        ttk.Entry(file_frame, textvariable=self.header_rows_var, width=10).grid(row=1, column=1, sticky=tk.W,
                                                                                pady=(5, 0))

    def create_conditions_section(self, parent):
        conditions_frame = ttk.LabelFrame(parent, text="匹配条件（多个条件是OR关系）", padding="10")
        conditions_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 5), pady=(0, 10))

        # 可滑动的Canvas - 增加宽度
        self.conditions_canvas = tk.Canvas(conditions_frame, height=250, width=500)
        conditions_scrollbar = ttk.Scrollbar(conditions_frame, orient="vertical", command=self.conditions_canvas.yview)

        # 滚动区域
        self.conditions_scrollable_frame = ttk.Frame(self.conditions_canvas)
        self.conditions_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.conditions_canvas.configure(scrollregion=self.conditions_canvas.bbox("all"))
        )

        # 创建窗口
        self.conditions_canvas.create_window((0, 0), window=self.conditions_scrollable_frame, anchor="nw", width=480)
        self.conditions_canvas.configure(yscrollcommand=conditions_scrollbar.set)

        # 绑定鼠标滚轮事件
        self.bind_mousewheel(self.conditions_canvas)
        self.conditions_scrollable_frame.bind("<Enter>", lambda e: self.bind_mousewheel(self.conditions_canvas))
        self.conditions_scrollable_frame.bind("<Leave>", lambda e: self.unbind_mousewheel(self.conditions_canvas))

        # 布局
        self.conditions_canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        conditions_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        conditions_frame.columnconfigure(0, weight=1)
        conditions_frame.rowconfigure(0, weight=1)

        # 条件添加按钮
        btn_frame = ttk.Frame(conditions_frame)
        btn_frame.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(5, 0))

        ttk.Button(btn_frame, text="+ 添加条件",
                   command=self.add_condition_row).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(btn_frame, text="清空所有条件",
                   command=self.clear_conditions).pack(side=tk.LEFT)

        # 初始添加一行
        self.add_condition_row()

    def create_modifications_section(self, parent):
        mod_frame = ttk.LabelFrame(parent, text="修改规则", padding="10")
        mod_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(5, 0), pady=(0, 10))

        # 可滑动的Canvas - 增加宽度
        self.modifications_canvas = tk.Canvas(mod_frame, height=250, width=400)
        mod_scrollbar = ttk.Scrollbar(mod_frame, orient="vertical", command=self.modifications_canvas.yview)

        # 滚动区域
        self.modifications_scrollable_frame = ttk.Frame(self.modifications_canvas)
        self.modifications_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.modifications_canvas.configure(scrollregion=self.modifications_canvas.bbox("all"))
        )

        # 创建窗口
        self.modifications_canvas.create_window((0, 0), window=self.modifications_scrollable_frame, anchor="nw",
                                                width=380)
        self.modifications_canvas.configure(yscrollcommand=mod_scrollbar.set)

        # 绑定鼠标滚轮事件
        self.bind_mousewheel(self.modifications_canvas)
        self.modifications_scrollable_frame.bind("<Enter>", lambda e: self.bind_mousewheel(self.modifications_canvas))
        self.modifications_scrollable_frame.bind("<Leave>", lambda e: self.unbind_mousewheel(self.modifications_canvas))

        # 布局
        self.modifications_canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        mod_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))

        mod_frame.columnconfigure(0, weight=1)
        mod_frame.rowconfigure(0, weight=1)

        # 规则添加按钮
        btn_frame = ttk.Frame(mod_frame)
        btn_frame.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(5, 0))

        ttk.Button(btn_frame, text="+ 添加规则",
                   command=self.add_modification_row).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(btn_frame, text="清空所有规则",
                   command=self.clear_modifications).pack(side=tk.LEFT)

        # 初始添加一行
        self.add_modification_row()

    def add_condition_row(self, condition_data=None):
        row_frame = ttk.Frame(self.conditions_scrollable_frame)
        row_frame.pack(fill=tk.X, pady=(0, 5), padx=(5, 5))

        # 列号
        ttk.Label(row_frame, text="列号:").pack(side=tk.LEFT, padx=(0, 5))
        col_var = tk.StringVar(value=condition_data["col"] if condition_data else "")
        col_entry = ttk.Entry(row_frame, textvariable=col_var, width=10)
        col_entry.pack(side=tk.LEFT, padx=(0, 10))

        # 比较操作符
        operators = ["==", "!=", ">", ">=", "<", "<=", "包含", "不包含"]
        op_var = tk.StringVar(value=condition_data["op"] if condition_data else "==")
        op_combo = ttk.Combobox(row_frame, textvariable=op_var, values=operators, width=12, state="readonly")
        op_combo.pack(side=tk.LEFT, padx=(0, 10))

        # 值
        ttk.Label(row_frame, text="值:").pack(side=tk.LEFT, padx=(0, 5))
        value_var = tk.StringVar(value=condition_data["value"] if condition_data else "")
        value_entry = ttk.Entry(row_frame, textvariable=value_var, width=20)
        value_entry.pack(side=tk.LEFT, padx=(0, 10))

        # 范围值（用于范围比较）
        range_frame = ttk.Frame(row_frame)
        range_frame.pack(side=tk.LEFT)
        ttk.Label(range_frame, text="到:").pack(side=tk.LEFT, padx=(0, 5))
        range_value_var = tk.StringVar(value=condition_data["range_value"] if condition_data else "")
        range_entry = ttk.Entry(range_frame, textvariable=range_value_var, width=15)
        range_entry.pack(side=tk.LEFT)

        # 删除按钮
        delete_btn = ttk.Button(row_frame, text="×", width=3,
                                command=lambda f=row_frame: self.delete_condition_row(f))
        delete_btn.pack(side=tk.RIGHT, padx=(10, 0))

        # 存储变量引用
        row_frame.vars = {
            "col": col_var,
            "op": op_var,
            "value": value_var,
            "range_value": range_value_var
        }

    def add_modification_row(self, mod_data=None):
        row_frame = ttk.Frame(self.modifications_scrollable_frame)
        row_frame.pack(fill=tk.X, pady=(0, 5), padx=(5, 5))

        # 列号
        ttk.Label(row_frame, text="列号:").pack(side=tk.LEFT, padx=(0, 5))
        col_var = tk.StringVar(value=mod_data["col"] if mod_data else "")
        col_entry = ttk.Entry(row_frame, textvariable=col_var, width=10)
        col_entry.pack(side=tk.LEFT, padx=(0, 15))

        # 修改为
        ttk.Label(row_frame, text="修改为:").pack(side=tk.LEFT, padx=(0, 5))
        value_var = tk.StringVar(value=mod_data["value"] if mod_data else "")
        value_entry = ttk.Entry(row_frame, textvariable=value_var, width=25)
        value_entry.pack(side=tk.LEFT, padx=(0, 15))

        # 删除按钮
        delete_btn = ttk.Button(row_frame, text="×", width=3,
                                command=lambda f=row_frame: self.delete_modification_row(f))
        delete_btn.pack(side=tk.RIGHT, padx=(10, 0))

        # 存储变量引用
        row_frame.vars = {
            "col": col_var,
            "value": value_var
        }


    def create_config_section(self, parent):
        config_frame = ttk.LabelFrame(parent, text="配置管理", padding="10")
        config_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        # 配置列表
        ttk.Label(config_frame, text="配置名称:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.config_name_var = tk.StringVar()
        ttk.Entry(config_frame, textvariable=self.config_name_var, width=20).grid(row=0, column=1, sticky=tk.W)

        # 配置列表下拉框
        self.config_combo = ttk.Combobox(config_frame, state="readonly", width=20)
        self.config_combo.grid(row=0, column=2, padx=(5, 0))
        self.config_combo.bind("<<ComboboxSelected>>", self.load_config)

        # 配置管理按钮
        ttk.Button(config_frame, text="保存配置", command=self.save_config).grid(row=0, column=3, padx=(5, 0))
        ttk.Button(config_frame, text="加载配置",
                   command=lambda: self.load_config_by_name(self.config_combo.get())).grid(row=0, column=4, padx=(5, 0))
        ttk.Button(config_frame, text="删除配置", command=self.delete_config).grid(row=0, column=5, padx=(5, 0))

    def create_output_section(self, parent):
        output_frame = ttk.LabelFrame(parent, text="生成的AWK命令", padding="10")
        output_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))

        # 输出文本框
        self.output_text = scrolledtext.ScrolledText(output_frame, height=8, width=80)
        self.output_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        output_frame.columnconfigure(0, weight=1)
        output_frame.rowconfigure(0, weight=1)

    def create_buttons(self, parent):
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=4, column=0, columnspan=2, pady=(0, 10))

        ttk.Button(button_frame, text="生成AWK命令",
                   command=self.generate_awk_command).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="复制到剪贴板",
                   command=self.copy_to_clipboard).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="重置所有设置",
                   command=self.reset_all).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="退出",
                   command=self.root.quit).pack(side=tk.LEFT)

    def add_condition_row(self, condition_data=None):
        row_frame = ttk.Frame(self.conditions_scrollable_frame)
        row_frame.pack(fill=tk.X, pady=(0, 5))

        # 列号
        ttk.Label(row_frame, text="列号:").pack(side=tk.LEFT, padx=(0, 5))
        col_var = tk.StringVar(value=condition_data["col"] if condition_data else "")
        col_entry = ttk.Entry(row_frame, textvariable=col_var, width=8)
        col_entry.pack(side=tk.LEFT, padx=(0, 10))

        # 比较操作符
        operators = ["==", "!=", ">", ">=", "<", "<=", "包含", "不包含"]
        op_var = tk.StringVar(value=condition_data["op"] if condition_data else "==")
        op_combo = ttk.Combobox(row_frame, textvariable=op_var, values=operators, width=10, state="readonly")
        op_combo.pack(side=tk.LEFT, padx=(0, 10))

        # 值
        ttk.Label(row_frame, text="值:").pack(side=tk.LEFT, padx=(0, 5))
        value_var = tk.StringVar(value=condition_data["value"] if condition_data else "")
        value_entry = ttk.Entry(row_frame, textvariable=value_var, width=15)
        value_entry.pack(side=tk.LEFT, padx=(0, 10))

        # 范围值（用于范围比较）
        range_frame = ttk.Frame(row_frame)
        range_frame.pack(side=tk.LEFT)
        ttk.Label(range_frame, text="到").pack(side=tk.LEFT, padx=(0, 5))
        range_value_var = tk.StringVar(value=condition_data["range_value"] if condition_data else "")
        range_entry = ttk.Entry(range_frame, textvariable=range_value_var, width=10)
        range_entry.pack(side=tk.LEFT)

        # 删除按钮
        delete_btn = ttk.Button(row_frame, text="×", width=2,
                                command=lambda f=row_frame: self.delete_condition_row(f))
        delete_btn.pack(side=tk.RIGHT)

        # 存储变量引用
        row_frame.vars = {
            "col": col_var,
            "op": op_var,
            "value": value_var,
            "range_value": range_value_var
        }

    def add_modification_row(self, mod_data=None):
        row_frame = ttk.Frame(self.modifications_scrollable_frame)
        row_frame.pack(fill=tk.X, pady=(0, 5))

        # 列号
        ttk.Label(row_frame, text="列号:").pack(side=tk.LEFT, padx=(0, 5))
        col_var = tk.StringVar(value=mod_data["col"] if mod_data else "")
        col_entry = ttk.Entry(row_frame, textvariable=col_var, width=8)
        col_entry.pack(side=tk.LEFT, padx=(0, 10))

        # 修改为
        ttk.Label(row_frame, text="修改为:").pack(side=tk.LEFT, padx=(0, 5))
        value_var = tk.StringVar(value=mod_data["value"] if mod_data else "")
        value_entry = ttk.Entry(row_frame, textvariable=value_var, width=20)
        value_entry.pack(side=tk.LEFT, padx=(0, 10))

        # 删除按钮
        delete_btn = ttk.Button(row_frame, text="×", width=2,
                                command=lambda f=row_frame: self.delete_modification_row(f))
        delete_btn.pack(side=tk.RIGHT)

        # 存储变量引用
        row_frame.vars = {
            "col": col_var,
            "value": value_var
        }

    def delete_condition_row(self, row_frame):
        row_frame.destroy()

    def delete_modification_row(self, row_frame):
        row_frame.destroy()

    def clear_conditions(self):
        for widget in self.conditions_scrollable_frame.winfo_children():
            widget.destroy()
        self.add_condition_row()

    def clear_modifications(self):
        for widget in self.modifications_scrollable_frame.winfo_children():
            widget.destroy()
        self.add_modification_row()

    def browse_file(self):
        filename = filedialog.askopenfilename()
        if filename:
            self.filename_var.set(filename)

    def generate_awk_command(self):
        try:
            # 获取文件名和表头行数
            filename = self.filename_var.get().strip()
            if not filename:
                messagebox.showerror("错误", "请输入文件名")
                return

            base_filename = os.path.splitext(filename)[0]

            try:
                header_rows = int(self.header_rows_var.get())
                if header_rows < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("错误", "表头行数必须是非负整数")
                return

            # 收集匹配条件
            conditions = []
            for widget in self.conditions_scrollable_frame.winfo_children():
                if hasattr(widget, 'vars'):
                    vars = widget.vars
                    col = vars["col"].get().strip()
                    op = vars["op"].get()
                    value = vars["value"].get().strip()
                    range_value = vars["range_value"].get().strip()

                    if col and value:
                        col_num = int(col)
                        if op in ["==", "!=", ">", ">=", "<", "<="]:
                            # 数字比较
                            conditions.append(f"${col_num} {op} {value}")
                        elif op in ["包含", "不包含"]:
                            # 字符串包含
                            if op == "包含":
                                conditions.append(f"index(${col_num}, \"{value}\") > 0")
                            else:
                                conditions.append(f"index(${col_num}, \"{value}\") == 0")

            # 收集修改规则
            modifications = []
            for widget in self.modifications_scrollable_frame.winfo_children():
                if hasattr(widget, 'vars'):
                    vars = widget.vars
                    col = vars["col"].get().strip()
                    value = vars["value"].get().strip()

                    if col and value:
                        col_num = int(col)
                        modifications.append(f"${col_num} = {value}")

            # 构建AWK命令
            awk_cmd = "awk 'BEGIN {FS=OFS=\"\\t\"} "

            # 添加行数条件
            if header_rows > 0:
                awk_cmd += f"NR >= {header_rows + 1}"
                if conditions:
                    awk_cmd += " && "

            # 添加匹配条件
            if conditions:
                if header_rows == 0:
                    awk_cmd += "NR >= 1 && "
                awk_cmd += "(" + " || ".join(conditions) + ")"

            awk_cmd += " { "
            awk_cmd += "; ".join(modifications)
            awk_cmd += " } 1' "

            # 添加文件名和处理命令
            awk_cmd += f'{filename} > temp.txt && mv temp.txt {filename}'

            # 显示结果
            self.output_text.delete(1.0, tk.END)
            self.output_text.insert(1.0, awk_cmd)

        except Exception as e:
            messagebox.showerror("错误", f"生成命令时出错: {str(e)}")

    def copy_to_clipboard(self):
        command = self.output_text.get(1.0, tk.END).strip()
        if command:
            self.root.clipboard_clear()
            self.root.clipboard_append(command)
            messagebox.showinfo("成功", "命令已复制到剪贴板")

    def save_config(self):
        config_name = self.config_name_var.get().strip()
        if not config_name:
            messagebox.showerror("错误", "请输入配置名称")
            return

        # 收集当前设置
        config = {
            "filename": self.filename_var.get(),
            "header_rows": self.header_rows_var.get(),
            "conditions": [],
            "modifications": []
        }

        # 收集匹配条件
        for widget in self.conditions_scrollable_frame.winfo_children():
            if hasattr(widget, 'vars'):
                vars = widget.vars
                config["conditions"].append({
                    "col": vars["col"].get(),
                    "op": vars["op"].get(),
                    "value": vars["value"].get(),
                    "range_value": vars["range_value"].get()
                })

        # 收集修改规则
        for widget in self.modifications_scrollable_frame.winfo_children():
            if hasattr(widget, 'vars'):
                vars = widget.vars
                config["modifications"].append({
                    "col": vars["col"].get(),
                    "value": vars["value"].get()
                })

        # 保存到配置文件
        self.configs[config_name] = config

        try:
            with open("awk_configs.json", "w") as f:
                json.dump(self.configs, f, indent=2)

            messagebox.showinfo("成功", f"配置 '{config_name}' 已保存")
            self.load_configs_list()

        except Exception as e:
            messagebox.showerror("错误", f"保存配置失败: {str(e)}")

    def load_configs_list(self):
        # 加载配置文件
        try:
            if os.path.exists("awk_configs.json"):
                with open("awk_configs.json", "r") as f:
                    self.configs = json.load(f)
                self.config_combo["values"] = list(self.configs.keys())
        except:
            self.configs = {}

    def load_config(self, event=None):
        config_name = self.config_combo.get()
        if config_name:
            self.load_config_by_name(config_name)

    def load_config_by_name(self, config_name):
        if config_name in self.configs:
            config = self.configs[config_name]

            # 设置基本参数
            self.filename_var.set(config.get("filename", ""))
            self.header_rows_var.set(config.get("header_rows", "0"))

            # 清空现有条件
            self.clear_conditions()
            self.clear_modifications()

            # 加载匹配条件
            conditions = config.get("conditions", [])
            for widget in self.conditions_scrollable_frame.winfo_children():
                widget.destroy()
            for condition in conditions:
                self.add_condition_row(condition)

            # 加载修改规则
            modifications = config.get("modifications", [])
            for widget in self.modifications_scrollable_frame.winfo_children():
                widget.destroy()
            for modification in modifications:
                self.add_modification_row(modification)

            messagebox.showinfo("成功", f"配置 '{config_name}' 已加载")

    def delete_config(self):
        config_name = self.config_combo.get()
        if not config_name:
            messagebox.showerror("错误", "请选择要删除的配置")
            return

        if messagebox.askyesno("确认", f"确定要删除配置 '{config_name}' 吗？"):
            if config_name in self.configs:
                del self.configs[config_name]

                try:
                    with open("awk_configs.json", "w") as f:
                        json.dump(self.configs, f, indent=2)

                    messagebox.showinfo("成功", f"配置 '{config_name}' 已删除")
                    self.load_configs_list()
                    self.config_combo.set("")

                except Exception as e:
                    messagebox.showerror("错误", f"删除配置失败: {str(e)}")

    def reset_all(self):
        if messagebox.askyesno("确认", "确定要重置所有设置吗？"):
            self.filename_var.set("")
            self.header_rows_var.set("0")
            self.clear_conditions()
            self.clear_modifications()
            self.output_text.delete(1.0, tk.END)
            self.config_name_var.set("")
            self.config_combo.set("")

    def bind_mousewheel(self, widget):
        # Windows
        widget.bind("<MouseWheel>", lambda e: self._on_mousewheel(e, widget))
        # Linux
        widget.bind("<Button-4>", lambda e: self._on_mousewheel(e, widget))
        widget.bind("<Button-5>", lambda e: self._on_mousewheel(e, widget))

    def unbind_mousewheel(self, widget):
        # Windows
        widget.unbind("<MouseWheel>")
        # Linux
        widget.unbind("<Button-4>")
        widget.unbind("<Button-5>")

    def _on_mousewheel(self, event, widget):
        if event.num == 5 or event.delta == -120:
            widget.yview_scroll(1, "units")
        if event.num == 4 or event.delta == 120:
            widget.yview_scroll(-1, "units")


def main():
    root = tk.Tk()
    app = AWKCommandGenerator(root)
    root.mainloop()


if __name__ == "__main__":
    main()