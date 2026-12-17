import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox
import sys


# ================= 自定义参数 =================

BG_COLOR = "#C65D5D"       # 背景颜色，低饱和度红色
TEXT_COLOR = "#FFFFFF"     # 文字颜色
FONT_NAME = "Microsoft YaHei UI"
FONT_SIZE = 24             # 字体大小
PADDING_X = 15             # 左右留白
PADDING_Y = 6              # 上下留白
MIN_WIDTH = 180            # 编辑时最小宽度

# =============================================


class FloatingText:

    def __init__(self, root):

        self.root = root
        self.root.withdraw()

        # 无边框、始终置顶
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.configure(bg=BG_COLOR)

        # 隐藏任务栏图标
        if sys.platform == "win32":
            self.root.attributes("-toolwindow", True)

        # 获取屏幕尺寸
        self.screen_width = root.winfo_screenwidth()
        self.screen_height = root.winfo_screenheight()

        # 字体
        self.font = tkfont.Font(
            family=FONT_NAME,
            size=FONT_SIZE,
            weight="bold"
        )

        # 初始化变量
        self.text = ""
        self.editing = False

        self.var = tk.StringVar()

        # 显示文字的标签
        self.label = tk.Label(
            root,
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            font=self.font,
            borderwidth=0,
            highlightthickness=0,
            padx=PADDING_X,
            pady=PADDING_Y,
            cursor="fleur"
        )

        # 原地编辑输入框
        self.entry = tk.Entry(
            root,
            textvariable=self.var,
            font=self.font,
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            insertbackground=TEXT_COLOR,
            insertwidth=2,
            relief="flat",
            borderwidth=0,
            highlightthickness=0,
            selectbackground="#A34646",
            selectforeground=TEXT_COLOR,
            justify="center"
        )

        # 初始窗口位置
        self.x = (self.screen_width - MIN_WIDTH) // 2
        self.y = (self.screen_height -
                  self.font.metrics("linespace")) // 2

        # 监听文字变化，自动调整窗口大小
        self.var.trace_add("write", self.resize)

        # 绑定编辑事件
        self.entry.bind("<Return>", self.finish_edit)
        self.entry.bind("<Escape>", self.cancel_edit)
        self.entry.bind("<FocusOut>", self.finish_edit)

        # 双击编辑
        self.label.bind("<Double-Button-1>", self.start_edit)

        # 左键拖动
        self.label.bind("<ButtonPress-1>", self.start_move)
        self.label.bind("<B1-Motion>", self.move)

        # 右键菜单
        self.menu = tk.Menu(
            root,
            tearoff=False,
            font=(FONT_NAME, 11)
        )

        self.menu.add_command(
            label="关闭",
            command=self.confirm_close
        )

        self.label.bind("<Button-3>", self.show_menu)
        self.entry.bind("<Button-3>", self.show_menu)

        # 防止直接关闭
        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.confirm_close
        )

        # 启动后直接进入编辑状态
        self.start_edit()

    def resize(self, *args):
        """根据文字长度自动调整窗口大小"""

        text = self.var.get()

        text_width = self.font.measure(text)
        text_height = self.font.metrics("linespace")

        width = text_width + PADDING_X * 2 + 6
        height = text_height + PADDING_Y * 2 + 4

        if self.editing:
            width = max(MIN_WIDTH, width)

        width = min(width, self.screen_width)

        # 防止超出屏幕
        self.x = max(0, min(
            self.x,
            self.screen_width - width
        ))

        self.y = max(0, min(
            self.y,
            self.screen_height - height
        ))

        self.root.geometry(
            f"{width}x{height}+{self.x}+{self.y}"
        )

    def start_edit(self, event=None):
        """直接在原位置编辑"""

        if self.editing:
            return

        self.editing = True

        self.label.pack_forget()

        self.var.set(self.text)

        self.entry.pack(
            fill="both",
            expand=True,
            padx=PADDING_X,
            pady=PADDING_Y
        )

        self.resize()

        self.root.deiconify()
        self.root.lift()

        self.entry.focus_force()

        # 自动全选已有文字
        self.entry.selection_range(0, tk.END)
        self.entry.icursor(tk.END)

    def finish_edit(self, event=None):
        """结束编辑并显示文字"""

        if not self.editing:
            return

        new_text = self.var.get().strip()

        # 如果没有输入文字，则保留原来的内容
        if not new_text:
            if self.text:
                new_text = self.text
            else:
                return

        self.editing = False
        self.text = new_text

        self.entry.pack_forget()

        self.label.config(text=self.text)

        self.label.pack(
            fill="both",
            expand=True
        )

        self.var.set(self.text)
        self.resize()

    def cancel_edit(self, event=None):
        """按Esc取消本次修改"""

        if self.text:
            self.var.set(self.text)
            self.finish_edit()

    def start_move(self, event):
        """记录鼠标位置"""

        self.offset_x = event.x
        self.offset_y = event.y

    def move(self, event):
        """拖动悬浮框"""

        self.x = event.x_root - self.offset_x
        self.y = event.y_root - self.offset_y

        self.x = max(0, min(
            self.x,
            self.screen_width - self.root.winfo_width()
        ))

        self.y = max(0, min(
            self.y,
            self.screen_height - self.root.winfo_height()
        ))

        self.root.geometry(f"+{self.x}+{self.y}")

    def show_menu(self, event):
        """右键弹出菜单"""

        try:
            self.menu.tk_popup(
                event.x_root,
                event.y_root
            )
        finally:
            self.menu.grab_release()

        return "break"

    def confirm_close(self):
        """二次确认关闭"""

        result = messagebox.askyesno(
            "关闭确认",
            "确定要关闭该提醒吗？",
            parent=self.root,
            default="no"
        )

        if result:
            self.root.destroy()
        elif self.editing:
            self.entry.focus_force()


if __name__ == "__main__":

    root = tk.Tk()

    app = FloatingText(root)

    root.mainloop()